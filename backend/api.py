"""FastAPI app — wraps merger.py / trimmer.py / transitions.py."""

import asyncio
import json
import os
import shutil
import sys
import tempfile
import threading
import uuid
from pathlib import Path
from typing import List, Optional

from fastapi import (
    BackgroundTasks,
    FastAPI,
    File,
    HTTPException,
    UploadFile,
    WebSocket,
    WebSocketDisconnect,
)
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

# Allow importing sibling packages (merger, trimmer, etc.) from parent dir
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from merger import merge_videos  # noqa: E402
from backend.schemas import JobStatus, MergeRequest, MergeResponse, UploadResponse  # noqa: E402
from backend.job_manager import job_manager  # noqa: E402

# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------

app = FastAPI(title="Video Merger API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = Path(tempfile.gettempdir()) / "merger_jobs"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# file_id → absolute path on disk
_file_store: dict[str, Path] = {}
_file_store_lock = threading.Lock()

# job_id → list of WebSocket queues
_ws_queues: dict[str, list[asyncio.Queue]] = {}
_ws_lock = threading.Lock()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _push_progress(job_id: str, phase: str, progress: int, done: bool = False,
                   download_url: Optional[str] = None, error: Optional[str] = None) -> None:
    """Push a progress message to all WebSocket listeners (thread-safe)."""
    msg: dict = {"phase": phase, "progress": progress, "done": done}
    if download_url:
        msg["download_url"] = download_url
    if error:
        msg["error"] = error
    with _ws_lock:
        queues = _ws_queues.get(job_id, [])
    for q in queues:
        # asyncio.Queue is not thread-safe from a non-async thread; use call_soon_threadsafe
        try:
            q.put_nowait(msg)
        except Exception:
            pass


def _run_merge(job_id: str, input_paths: List[str], output_path: str,
               trim_args: Optional[List[Optional[str]]], transition: str,
               transition_duration: float) -> None:
    """Background thread that runs the merge pipeline and emits progress."""
    try:
        job_manager.update_job(job_id, status="running", phase="Loading clips", progress=5)
        _push_progress(job_id, "Loading clips", 5)

        # Patch tqdm-based progress with callbacks by monkey-patching phases
        from moviepy import VideoFileClip, concatenate_videoclips
        from trimmer import parse_trim_arg, trim_clip
        from transitions import apply_transitions

        job_manager.update_job(job_id, phase="Loading clips", progress=10)
        _push_progress(job_id, "Loading clips", 10)

        clips = []
        total = len(input_paths)
        for i, path in enumerate(input_paths):
            clip = VideoFileClip(path)
            clips.append(clip)
            pct = 10 + int((i + 1) / total * 20)
            job_manager.update_job(job_id, phase="Loading clips", progress=pct)
            _push_progress(job_id, "Loading clips", pct)

        # Trim
        job_manager.update_job(job_id, phase="Trimming", progress=30)
        _push_progress(job_id, "Trimming", 30)
        if trim_args:
            trimmed = []
            for i, clip in enumerate(clips):
                if i < len(trim_args) and trim_args[i]:
                    start, end = parse_trim_arg(trim_args[i])
                    clip = trim_clip(clip, start, end)
                trimmed.append(clip)
                pct = 30 + int((i + 1) / total * 15)
                job_manager.update_job(job_id, phase="Trimming", progress=pct)
                _push_progress(job_id, "Trimming", pct)
            clips = trimmed

        # Transitions
        job_manager.update_job(job_id, phase="Applying transitions", progress=50)
        _push_progress(job_id, "Applying transitions", 50)
        clips = apply_transitions(clips, transition, transition_duration)

        # Encode
        job_manager.update_job(job_id, phase="Encoding output", progress=55)
        _push_progress(job_id, "Encoding output", 55)

        if len(clips) == 1:
            final = clips[0]
        else:
            final = concatenate_videoclips(clips, method="compose")

        # Custom progress logger for MoviePy v2 (uses proglog.ProgressBarLogger)
        import proglog

        total_frames = int(final.duration * (final.fps or 24))
        _last_pct = [55]

        class _ProgressLogger(proglog.ProgressBarLogger):
            def bars_callback(self, bar, attr, value, old_value=None):
                if bar == "t" and total_frames > 0 and attr == "index":
                    pct = 55 + int((value / total_frames) * 44)
                    pct = min(pct, 99)
                    if pct > _last_pct[0]:
                        _last_pct[0] = pct
                        job_manager.update_job(job_id, phase="Encoding output", progress=pct)
                        _push_progress(job_id, "Encoding output", pct)

        final.write_videofile(
            output_path,
            codec="libx264",
            audio_codec="aac",
            logger=_ProgressLogger(),
        )

        for clip in clips:
            try:
                clip.close()
            except Exception:
                pass

        download_url = f"/jobs/{job_id}/download"
        job_manager.update_job(job_id, status="done", phase="Done", progress=100,
                               download_url=download_url)
        _push_progress(job_id, "Done", 100, done=True, download_url=download_url)

    except Exception as exc:
        error_msg = str(exc)
        job_manager.update_job(job_id, status="error", phase="Error", error=error_msg)
        _push_progress(job_id, "Error", 0, done=True, error=error_msg)


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@app.post("/upload", response_model=UploadResponse)
async def upload_files(files: List[UploadFile] = File(...)):
    """Upload one or more video files; returns a list of file IDs."""
    file_ids = []
    for upload in files:
        file_id = str(uuid.uuid4())
        suffix = Path(upload.filename or "video.mp4").suffix or ".mp4"
        dest = UPLOAD_DIR / f"{file_id}{suffix}"
        with open(dest, "wb") as f:
            shutil.copyfileobj(upload.file, f)
        with _file_store_lock:
            _file_store[file_id] = dest
        file_ids.append(file_id)
    return UploadResponse(file_ids=file_ids)


@app.post("/merge", response_model=MergeResponse)
async def start_merge(req: MergeRequest, background_tasks: BackgroundTasks):
    """Start a merge job; returns a job_id."""
    with _file_store_lock:
        missing = [fid for fid in req.file_ids if fid not in _file_store]
    if missing:
        raise HTTPException(status_code=404, detail=f"Unknown file IDs: {missing}")

    input_paths = [str(_file_store[fid]) for fid in req.file_ids]
    filename = req.output_filename
    if not filename.endswith(".mp4"):
        filename += ".mp4"
    output_path = str(UPLOAD_DIR / filename)

    job_id = job_manager.create_job()
    # Store output path as extra attribute on the job object
    job = job_manager.get_job(job_id)
    job._output_path = output_path  # type: ignore[attr-defined]

    with _ws_lock:
        _ws_queues[job_id] = []

    background_tasks.add_task(
        _run_in_thread,
        job_id, input_paths, output_path,
        req.trim, req.transition, req.transition_duration,
    )
    return MergeResponse(job_id=job_id)


def _run_in_thread(job_id, input_paths, output_path, trim_args, transition, transition_duration):
    t = threading.Thread(
        target=_run_merge,
        args=(job_id, input_paths, output_path, trim_args, transition, transition_duration),
        daemon=True,
    )
    t.start()


@app.get("/jobs/{job_id}", response_model=JobStatus)
async def get_job(job_id: str):
    job = job_manager.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@app.get("/jobs/{job_id}/download")
async def download_job(job_id: str):
    job = job_manager.get_job(job_id)
    if job is None or job.status != "done":
        raise HTTPException(status_code=404, detail="Job not ready or not found")
    # Output file is stored in UPLOAD_DIR; find it by job_id reference via download_url
    # We stored output under a filename; reconstruct from job download_url not stored here,
    # so scan UPLOAD_DIR for files matching job_id prefix… We'll store output path in job.
    # Fallback: get from job extra attr we'll store below.
    output_path = getattr(job, "_output_path", None)
    if output_path is None or not os.path.isfile(output_path):
        raise HTTPException(status_code=404, detail="Output file not found on disk")
    return FileResponse(output_path, media_type="video/mp4",
                        filename=os.path.basename(output_path))


@app.delete("/jobs/{job_id}")
async def cancel_job(job_id: str):
    job = job_manager.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    job_manager.update_job(job_id, status="cancelled", phase="Cancelled")
    _push_progress(job_id, "Cancelled", 0, done=True)
    # Cleanup output if it exists
    output_path = getattr(job, "_output_path", None)
    if output_path and os.path.isfile(output_path):
        os.remove(output_path)
    job_manager.delete_job(job_id)
    with _ws_lock:
        _ws_queues.pop(job_id, None)
    return {"detail": "Job cancelled"}


@app.websocket("/ws/{job_id}")
async def websocket_progress(websocket: WebSocket, job_id: str):
    await websocket.accept()
    q: asyncio.Queue = asyncio.Queue()
    with _ws_lock:
        if job_id not in _ws_queues:
            _ws_queues[job_id] = []
        _ws_queues[job_id].append(q)

    # Send current state immediately
    job = job_manager.get_job(job_id)
    if job:
        await websocket.send_text(json.dumps({
            "phase": job.phase,
            "progress": job.progress,
            "done": job.status in ("done", "error", "cancelled"),
            "download_url": job.download_url,
            "error": job.error,
        }))

    try:
        while True:
            try:
                msg = await asyncio.wait_for(q.get(), timeout=30)
            except asyncio.TimeoutError:
                # Send heartbeat
                await websocket.send_text(json.dumps({"heartbeat": True}))
                continue
            await websocket.send_text(json.dumps(msg))
            if msg.get("done"):
                break
    except WebSocketDisconnect:
        pass
    finally:
        with _ws_lock:
            lst = _ws_queues.get(job_id, [])
            if q in lst:
                lst.remove(q)
