"""Core merge logic: load → trim → transition → concatenate → encode."""

import logging
from typing import List, Optional, Tuple

from tqdm import tqdm

from trimmer import parse_trim_arg, trim_clip
from transitions import apply_transitions

logger = logging.getLogger("merger")


def merge_videos(
    input_paths: List[str],
    output_path: str,
    trim_args: Optional[List[str]] = None,
    transition: str = "none",
    transition_duration: float = 0.5,
) -> None:
    """
    Full pipeline: load clips → trim → apply transitions → concatenate → write.

    Parameters
    ----------
    input_paths          : ordered list of input video file paths.
    output_path          : destination file path.
    trim_args            : list of ``"start,end"`` strings (one per clip).
                           Pass ``None`` or an empty list to skip trimming.
                           Missing entries default to the full clip duration.
    transition           : ``"none"`` | ``"crossfade"`` | ``"fade_to_black"``
    transition_duration  : duration in seconds for the chosen transition.
    """
    from moviepy import VideoFileClip, concatenate_videoclips

    # ------------------------------------------------------------------
    # Step 1 — Load clips
    # ------------------------------------------------------------------
    clips = []
    logger.info("Loading %d clip(s)…", len(input_paths))
    for path in tqdm(input_paths, desc="Loading clips", unit="file"):
        logger.debug("  Loading: %s", path)
        clip = VideoFileClip(path)
        clips.append(clip)

    # ------------------------------------------------------------------
    # Step 2 — Trim
    # ------------------------------------------------------------------
    if trim_args:
        logger.info("Trimming clips…")
        trimmed = []
        for i, clip in enumerate(tqdm(clips, desc="Trimming", unit="clip")):
            if i < len(trim_args) and trim_args[i]:
                start, end = parse_trim_arg(trim_args[i])
                clip = trim_clip(clip, start, end)
            trimmed.append(clip)
        clips = trimmed
    else:
        logger.info("No trimming requested.")

    # ------------------------------------------------------------------
    # Step 3 — Transitions
    # ------------------------------------------------------------------
    logger.info("Applying transition: %s (%.2fs)…", transition, transition_duration)
    clips = apply_transitions(clips, transition, transition_duration)

    # ------------------------------------------------------------------
    # Step 4 — Concatenate & encode
    # ------------------------------------------------------------------
    logger.info("Concatenating and encoding → %s", output_path)
    if len(clips) == 1:
        # crossfade returns a single CompositeVideoClip
        final = clips[0]
    else:
        final = concatenate_videoclips(clips, method="compose")

    with tqdm(total=100, desc="Encoding output", unit="%") as pbar:
        def progress_callback(progress: float) -> None:  # noqa: E306
            increment = int(progress * 100) - pbar.n
            if increment > 0:
                pbar.update(increment)

        final.write_videofile(
            output_path,
            codec="libx264",
            audio_codec="aac",
            logger=None,  # suppress MoviePy's own logger
        )

    logger.info("Done! Output saved to: %s", output_path)

    # Release resources
    for clip in clips:
        try:
            clip.close()
        except Exception:
            pass
