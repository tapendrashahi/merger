# Video Merger — Frontend Plan

## Overview

A React-based web UI for the video merger tool, communicating with a lightweight Python FastAPI backend that wraps the existing CLI pipeline. Users can drag-and-drop clips, set trim points, choose transitions, and monitor encoding progress in real time.

---

## Architecture

```
Browser (React)
      │  HTTP / WebSocket
      ▼
FastAPI Server (Python)          ← wraps merger.py / trimmer.py / transitions.py
      │
      ▼
FFmpeg / MoviePy pipeline
```

---

## Tech Stack

| Layer            | Tool / Library                          |
|------------------|-----------------------------------------|
| UI Framework     | React 18 + TypeScript                   |
| Build Tool       | Vite                                    |
| Styling          | Tailwind CSS                            |
| Drag & Drop      | `react-dropzone`                        |
| Video Preview    | HTML5 `<video>` + custom trim slider    |
| State Management | Zustand (lightweight)                   |
| HTTP Client      | Axios                                   |
| Real-time progress | WebSocket (`useWebSocket` hook)       |
| Icons            | Lucide React                            |
| API / Backend    | FastAPI + `python-multipart`            |
| File serving     | FastAPI `FileResponse`                  |

---

## Project Structure

```
merger/
├── backend/
│   ├── api.py              # FastAPI app + endpoints
│   ├── schemas.py          # Pydantic request / response models
│   ├── job_manager.py      # In-memory job tracking
│   └── requirements.txt    # fastapi, uvicorn, python-multipart, websockets
│
└── frontend/
    ├── index.html
    ├── vite.config.ts
    ├── tailwind.config.ts
    ├── src/
    │   ├── main.tsx
    │   ├── App.tsx
    │   ├── components/
    │   │   ├── DropZone.tsx          # Drag-and-drop upload area
    │   │   ├── ClipCard.tsx          # Per-clip card with trim controls
    │   │   ├── TrimSlider.tsx        # Dual-handle range slider
    │   │   ├── TransitionSelector.tsx# Transition type + duration picker
    │   │   ├── MergeButton.tsx       # Submit + loading state
    │   │   ├── ProgressBar.tsx       # Real-time encoding progress
    │   │   └── OutputPreview.tsx     # Preview & download merged video
    │   ├── store/
    │   │   └── useMergerStore.ts     # Zustand global state
    │   ├── hooks/
    │   │   ├── useUpload.ts          # File upload logic
    │   │   └── useJobProgress.ts     # WebSocket progress hook
    │   ├── api/
    │   │   └── client.ts             # Axios instance + API calls
    │   └── types/
    │       └── index.ts              # Shared TypeScript types
    └── package.json
```

---

## UI Screens & Flow

### Screen 1 — Upload
- Large drag-and-drop zone (`DropZone`)
- Accepts `.mp4`, `.mkv`, `.avi`, `.mov`
- Multiple files selected at once or added one by one
- File list shows: filename, size, duration (read client-side via `<video>`)
- Reorder clips via drag handles

### Screen 2 — Configure
- **ClipCard** per uploaded file:
  - Thumbnail (auto-generated from first frame)
  - `TrimSlider` — dual-handle slider over the clip timeline
  - Start / end timestamp inputs (typed or scrubbed)
  - Mini `<video>` preview scrubbable to verify trim points
- **TransitionSelector** (global, applies between all clips):
  - Radio buttons: None / Crossfade / Fade to Black
  - Duration input (0.1s – 5s, step 0.1)
- **Output filename** input field

### Screen 3 — Processing
- Animated `ProgressBar` fed by WebSocket messages
  - Phases: Uploading → Loading clips → Trimming → Transitions → Encoding
  - Percentage + current phase label
- Cancel button (sends DELETE to backend job)

### Screen 4 — Done
- `OutputPreview`: inline `<video>` player of merged result
- Download button → triggers `FileResponse` from backend
- "Start over" button to reset state

---

## Backend API

### Endpoints

| Method | Path                        | Description                                    |
|--------|-----------------------------|------------------------------------------------|
| POST   | `/upload`                   | Upload one or more video files; returns file IDs |
| POST   | `/merge`                    | Start a merge job; returns `job_id`            |
| GET    | `/jobs/{job_id}`            | Poll job status (fallback for no-WS clients)   |
| GET    | `/jobs/{job_id}/download`   | Download the finished output file              |
| DELETE | `/jobs/{job_id}`            | Cancel / cleanup a job                         |
| WS     | `/ws/{job_id}`              | Real-time progress stream                      |

### `/merge` Request Body

```json
{
  "file_ids": ["abc123", "def456", "ghi789"],
  "trim": ["0:05,1:20", "0:00,2:00", null],
  "transition": "crossfade",
  "transition_duration": 0.8,
  "output_filename": "my_merge.mp4"
}
```

### WebSocket Message Format

```json
{ "phase": "Encoding output", "progress": 42, "done": false }
{ "phase": "Done", "progress": 100, "done": true, "download_url": "/jobs/abc/download" }
```

---

## State Shape (Zustand)

```typescript
interface MergerStore {
  // Clips
  clips: Clip[];                    // ordered list
  addClip: (file: File) => void;
  removeClip: (id: string) => void;
  reorderClips: (from: number, to: number) => void;
  setTrim: (id: string, start: number, end: number) => void;

  // Settings
  transition: TransitionType;       // 'none' | 'crossfade' | 'fade_to_black'
  transitionDuration: number;
  outputFilename: string;
  setTransition: (t: TransitionType) => void;
  setTransitionDuration: (d: number) => void;
  setOutputFilename: (name: string) => void;

  // Job
  jobId: string | null;
  phase: string;
  progress: number;                 // 0–100
  status: 'idle' | 'uploading' | 'processing' | 'done' | 'error';
  downloadUrl: string | null;
  error: string | null;
  startMerge: () => Promise<void>;
  cancelJob: () => Promise<void>;
  reset: () => void;
}
```

---

## TypeScript Types

```typescript
interface Clip {
  id: string;
  file: File;
  fileId?: string;          // assigned after upload
  name: string;
  size: number;
  duration: number;         // seconds, read client-side
  thumbnailUrl: string;     // object URL from canvas capture
  trim: { start: number; end: number } | null;
}

type TransitionType = 'none' | 'crossfade' | 'fade_to_black';

interface JobStatus {
  job_id: string;
  status: 'queued' | 'running' | 'done' | 'error' | 'cancelled';
  phase: string;
  progress: number;
  download_url?: string;
  error?: string;
}
```

---

## Implementation Phases

### Phase 1 — Backend API
- [ ] Set up FastAPI app in `backend/api.py`
- [ ] Implement `/upload` endpoint (save to temp dir, return file IDs)
- [ ] Implement `/merge` endpoint (spawn merge job in background thread)
- [ ] Implement WebSocket `/ws/{job_id}` for progress
- [ ] Implement `/jobs/{job_id}/download` file response
- [ ] Implement DELETE `/jobs/{job_id}` for cleanup
- [ ] Write `job_manager.py` for thread-safe job tracking

### Phase 2 — Frontend Scaffold
- [ ] Scaffold Vite + React + TypeScript project
- [ ] Configure Tailwind CSS
- [ ] Set up Zustand store (`useMergerStore.ts`)
- [ ] Set up Axios client with base URL

### Phase 3 — Upload & Clip Management
- [ ] Build `DropZone` component with `react-dropzone`
- [ ] Show uploaded clips as `ClipCard` list
- [ ] Extract video duration + first-frame thumbnail client-side
- [ ] Implement drag-to-reorder on clip list

### Phase 4 — Trim Controls
- [ ] Build dual-handle `TrimSlider`
- [ ] Sync slider values with typed timestamp inputs
- [ ] Mini video preview scrubbing at trim handles

### Phase 5 — Transition & Settings
- [ ] `TransitionSelector` with radio buttons + duration input
- [ ] Output filename input with `.mp4` auto-append

### Phase 6 — Merge & Progress
- [ ] Upload files on merge start → collect fileIds
- [ ] POST to `/merge`, receive `job_id`
- [ ] `useJobProgress` hook opens WebSocket, updates store
- [ ] Animated `ProgressBar` with phase labels

### Phase 7 — Output & Download
- [ ] `OutputPreview` with inline `<video>` player
- [ ] Download button → fetch `/jobs/{id}/download`
- [ ] "Start over" resets store and navigates back to upload

### Phase 8 — Polish
- [ ] Responsive layout (mobile-friendly)
- [ ] Error toasts for failed uploads, codec errors
- [ ] Loading skeletons on clip cards
- [ ] Keyboard accessibility (tab navigation, Enter to merge)

---

## Running the Full Stack

```bash
# Backend (from merger/)
pip install fastapi uvicorn python-multipart websockets
uvicorn backend.api:app --reload --port 8000

# Frontend (from merger/frontend/)
npm install
npm run dev
# → http://localhost:5173  (proxied to :8000 via vite.config.ts)
```

---

## Notes & Constraints

- File uploads are stored in a system temp directory (`/tmp/merger_jobs/`) and cleaned up after download or job cancellation.
- Only one concurrent job per browser session (enforced client-side; backend supports multiple).
- Maximum upload size: **2 GB** per file (configurable in FastAPI settings).
- Supported output codec: H.264 + AAC (same as the CLI).
- The backend reuses `merger.py`, `trimmer.py`, `transitions.py` directly — no duplication.
