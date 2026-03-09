# Video Merger — Project Plan

## Overview

A Python-based CLI tool to merge multiple video files into one, with support for trimming, transitions, and real-time progress output. Built on top of **MoviePy** and **FFmpeg**.

---

## Tech Stack

| Layer         | Tool / Library         |
|---------------|------------------------|
| Language      | Python 3.10+           |
| Video engine  | MoviePy + FFmpeg       |
| CLI interface | `argparse`             |
| Progress bar  | `tqdm`                 |
| Config (opt.) | `json` / `yaml`        |

---

## Project Structure

```
merger/
├── main.py               # Entry point / CLI
├── merger.py             # Core merge logic
├── trimmer.py            # Trim / cut helpers
├── transitions.py        # Transition effects
├── utils.py              # Shared utilities (validation, logging)
├── requirements.txt
└── README.md
```

---

## Features

### 1. Merge Multiple Videos
- Accept a list of video file paths as input
- Concatenate them in the given order
- Support common formats: `.mp4`, `.mkv`, `.avi`, `.mov`
- Output a single merged video file

### 2. Trim / Cut Videos Before Merging
- Specify start and end timestamps per clip
- Format: `HH:MM:SS` or seconds (float)
- Clips are trimmed before being concatenated

### 3. Transitions Between Clips
- Crossfade (dissolve) between consecutive clips
- Configurable transition duration (default: 0.5s)
- Planned transition types:
  - `crossfade` — smooth dissolve
  - `fade_to_black` — fade out then in
  - `none` — hard cut (default)

### 4. Progress Bar / Status Output
- Per-step progress using `tqdm`
- Steps shown: loading clips → trimming → applying transitions → encoding output
- Verbose mode flag (`--verbose`) for detailed logs

---

## CLI Design

```bash
# Basic merge
python main.py merge clip1.mp4 clip2.mp4 clip3.mp4 -o output.mp4

# Merge with trim (start:end per clip)
python main.py merge clip1.mp4 clip2.mp4 \
  --trim 0:10,1:30 0:00,2:00 \
  -o output.mp4

# Merge with crossfade transition
python main.py merge clip1.mp4 clip2.mp4 clip3.mp4 \
  --transition crossfade \
  --transition-duration 1.0 \
  -o output.mp4

# Full example
python main.py merge clip1.mp4 clip2.mp4 clip3.mp4 \
  --trim 0:05,1:20 0:00,2:00 0:10,1:45 \
  --transition fade_to_black \
  --transition-duration 0.5 \
  -o final_output.mp4 \
  --verbose
```

### CLI Arguments

| Argument               | Description                                 |
|------------------------|---------------------------------------------|
| `inputs`               | One or more input video file paths          |
| `-o / --output`        | Output file path (default: `output.mp4`)    |
| `--trim`               | Per-clip trim ranges as `start,end` pairs   |
| `--transition`         | Transition type: `none`, `crossfade`, `fade_to_black` |
| `--transition-duration`| Duration of transition in seconds (default: `0.5`) |
| `--verbose`            | Enable detailed logging                     |

---

## Implementation Phases

### Phase 1 — Setup & Basic Merge
- [ ] Initialize project structure
- [ ] Set up `requirements.txt`
- [ ] Implement basic video concatenation in `merger.py`
- [ ] Wire up `argparse` CLI in `main.py`
- [ ] Add input file validation in `utils.py`

### Phase 2 — Trimming
- [ ] Implement per-clip trim logic in `trimmer.py`
- [ ] Parse `start,end` timestamp arguments
- [ ] Integrate trimming into the merge pipeline

### Phase 3 — Transitions
- [ ] Implement `crossfade` effect in `transitions.py`
- [ ] Implement `fade_to_black` effect
- [ ] Apply transitions between each consecutive clip pair

### Phase 4 — Progress & Polish
- [ ] Integrate `tqdm` progress bar for each pipeline step
- [ ] Add `--verbose` logging
- [ ] Handle errors gracefully (missing files, invalid timestamps, codec issues)
- [ ] Write `README.md` with usage examples

---

## Dependencies

```
moviepy>=1.0.3
tqdm>=4.65.0
ffmpeg-python>=0.2.0
```

> **Note:** FFmpeg must be installed on the system and available in `PATH`.
> Install on Ubuntu/Debian: `sudo apt install ffmpeg`

---

## Future Enhancements (Out of Scope for v1)

- GUI with drag-and-drop (Tkinter or web-based)
- Add background music / audio track
- Resize and normalize resolution across clips
- Subtitle / watermark overlay
- Batch processing via config file (JSON/YAML)
- Export presets (1080p, 720p, GIF)
