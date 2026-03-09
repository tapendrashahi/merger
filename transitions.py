"""Transition effects between consecutive video clips."""

import logging
from typing import List

logger = logging.getLogger("merger")

SUPPORTED_TRANSITIONS = {"none", "crossfade", "fade_to_black"}


def apply_transitions(clips: list, transition: str, duration: float) -> list:
    """
    Apply a transition effect between every consecutive pair of clips.

    Parameters
    ----------
    clips      : list of MoviePy VideoClip objects (already trimmed).
    transition : one of ``"none"``, ``"crossfade"``, ``"fade_to_black"``.
    duration   : transition duration in seconds.

    Returns
    -------
    List of clips ready to be concatenated (with CompositeVideoClip where
    needed, otherwise the same list unchanged).
    """
    if transition not in SUPPORTED_TRANSITIONS:
        raise ValueError(
            f"Unknown transition {transition!r}. "
            f"Choose from: {', '.join(sorted(SUPPORTED_TRANSITIONS))}"
        )

    if transition == "none" or len(clips) < 2:
        logger.debug("No transition applied.")
        return clips

    if transition == "crossfade":
        return _crossfade(clips, duration)
    if transition == "fade_to_black":
        return _fade_to_black(clips, duration)

    return clips  # unreachable, but keeps linters happy


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _crossfade(clips: list, duration: float) -> list:
    """
    Crossfade (dissolve) between each consecutive pair of clips.

    Each clip (except the first) is made to start ``duration`` seconds before
    the previous clip ends, and audio/video are cross-faded.
    """
    from moviepy import CompositeVideoClip

    logger.debug("Applying crossfade (%.2fs) to %d clips.", duration, len(clips))
    result = [clips[0].crossfadein(duration)]
    for clip in clips[1:]:
        result.append(clip.crossfadein(duration))

    # Build composite with offset start times
    positioned = [result[0]]
    t = result[0].duration - duration
    for clip in result[1:]:
        positioned.append(clip.set_start(t))
        t += clip.duration - duration

    total_duration = t + result[-1].duration
    composite = CompositeVideoClip(positioned).set_duration(total_duration)
    # Return as single-element list so merger can concatenate uniformly
    return [composite]


def _fade_to_black(clips: list, duration: float) -> list:
    """
    Fade each clip out to black, then the next clip fades in from black.
    """
    logger.debug("Applying fade_to_black (%.2fs) to %d clips.", duration, len(clips))
    result = []
    for i, clip in enumerate(clips):
        c = clip
        if i > 0:
            c = c.fadein(duration)
        if i < len(clips) - 1:
            c = c.fadeout(duration)
        result.append(c)
    return result
