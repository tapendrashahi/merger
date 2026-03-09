"""Per-clip trim / cut helpers."""

import logging
from typing import Optional, Tuple

logger = logging.getLogger("merger")


def parse_timestamp(value: str) -> float:
    """
    Convert a timestamp string to seconds (float).

    Accepted formats:
      - Plain seconds: ``"90"`` → ``90.0``
      - ``MM:SS`` → minutes and seconds
      - ``HH:MM:SS`` → hours, minutes and seconds
    """
    parts = value.strip().split(":")
    try:
        if len(parts) == 1:
            return float(parts[0])
        elif len(parts) == 2:
            return int(parts[0]) * 60 + float(parts[1])
        elif len(parts) == 3:
            return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
        else:
            raise ValueError
    except (ValueError, IndexError):
        raise ValueError(
            f"Invalid timestamp format: {value!r}. "
            "Expected seconds (float) or HH:MM:SS / MM:SS."
        )


def parse_trim_arg(trim_str: str) -> Tuple[str, str]:
    """
    Parse a ``start,end`` trim argument string into a (start, end) tuple.

    Example: ``"0:05,1:20"`` → ``("0:05", "1:20")``
    """
    parts = trim_str.split(",")
    if len(parts) != 2:
        raise ValueError(
            f"Invalid trim format: {trim_str!r}. Expected 'start,end'."
        )
    return parts[0].strip(), parts[1].strip()


def trim_clip(clip, start: Optional[str], end: Optional[str]):
    """
    Trim a MoviePy VideoFileClip to [start, end].

    Parameters
    ----------
    clip : moviepy.video.VideoClip.VideoClip
    start : timestamp string or None
    end   : timestamp string or None

    Returns
    -------
    Trimmed clip (subclip).
    """
    t_start = parse_timestamp(start) if start else 0
    t_end = parse_timestamp(end) if end else clip.duration

    if t_start < 0:
        raise ValueError(f"Trim start ({t_start}s) cannot be negative.")
    if t_end > clip.duration:
        logger.warning(
            "Trim end %.2fs exceeds clip duration %.2fs — clamping.",
            t_end,
            clip.duration,
        )
        t_end = clip.duration
    if t_start >= t_end:
        raise ValueError(
            f"Trim start ({t_start}s) must be less than end ({t_end}s)."
        )

    logger.debug("Trimming clip to [%.2f, %.2f]", t_start, t_end)
    return clip.subclip(t_start, t_end)
