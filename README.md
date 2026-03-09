# Video Merger

A Python-based CLI tool to merge multiple video files into one, with support for per-clip trimming, transitions, and real-time progress output.

---

## Requirements

- Python 3.10+
- FFmpeg installed and available in `PATH`

```bash
# Ubuntu / Debian
sudo apt install ffmpeg
```

Install Python dependencies:

```bash
pip install -r requirements.txt
```

---

## Usage

### Basic merge

```bash
python main.py merge clip1.mp4 clip2.mp4 clip3.mp4 -o output.mp4
```

### Merge with trimming

Specify one `start,end` pair per input clip (timestamps can be `HH:MM:SS`, `MM:SS`, or plain seconds):

```bash
python main.py merge clip1.mp4 clip2.mp4 \
  --trim 0:10,1:30 0:00,2:00 \
  -o output.mp4
```

### Merge with a crossfade transition

```bash
python main.py merge clip1.mp4 clip2.mp4 clip3.mp4 \
  --transition crossfade \
  --transition-duration 1.0 \
  -o output.mp4
```

### Full example

```bash
python main.py merge clip1.mp4 clip2.mp4 clip3.mp4 \
  --trim 0:05,1:20 0:00,2:00 0:10,1:45 \
  --transition fade_to_black \
  --transition-duration 0.5 \
  -o final_output.mp4 \
  --verbose
```

---

## CLI Reference

| Argument                | Description                                                |
|-------------------------|------------------------------------------------------------|
| `inputs`                | One or more input video paths (`.mp4`, `.mkv`, `.avi`, `.mov`) |
| `-o / --output`         | Output file path (default: `output.mp4`)                   |
| `--trim START,END …`    | Per-clip trim ranges; one `start,end` pair per input file  |
| `--transition TYPE`     | `none` (default) \| `crossfade` \| `fade_to_black`        |
| `--transition-duration` | Transition length in seconds (default: `0.5`)              |
| `--verbose`             | Enable detailed debug logging                              |

---

## Project Structure

```
merger/
├── main.py          # Entry point / CLI (argparse)
├── merger.py        # Core pipeline: load → trim → transition → encode
├── trimmer.py       # Timestamp parsing and per-clip trim helpers
├── transitions.py   # Crossfade and fade-to-black effects
├── utils.py         # File validation and logging setup
├── requirements.txt
└── README.md
```

---

## Supported Formats

`.mp4`, `.mkv`, `.avi`, `.mov`

---

## License

MIT
