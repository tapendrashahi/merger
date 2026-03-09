"""Shared utilities: file validation and logging setup."""

import os
import logging
from typing import List, Optional

SUPPORTED_FORMATS = {".mp4", ".mkv", ".avi", ".mov"}


def setup_logging(verbose: bool = False) -> logging.Logger:
    """Configure and return the root logger."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%H:%M:%S",
        level=level,
    )
    return logging.getLogger("merger")


def validate_input_files(paths: List[str]) -> None:
    """
    Validate that every input path exists and has a supported extension.

    Raises:
        FileNotFoundError: if a file does not exist.
        ValueError: if a file extension is not supported.
    """
    for path in paths:
        if not os.path.isfile(path):
            raise FileNotFoundError(f"Input file not found: {path!r}")
        ext = os.path.splitext(path)[1].lower()
        if ext not in SUPPORTED_FORMATS:
            raise ValueError(
                f"Unsupported file format {ext!r} for {path!r}. "
                f"Supported formats: {', '.join(sorted(SUPPORTED_FORMATS))}"
            )


def validate_output_path(path: str) -> None:
    """
    Ensure the output directory exists (creates it if necessary) and
    that the extension is supported.

    Raises:
        ValueError: if the output extension is not supported.
    """
    ext = os.path.splitext(path)[1].lower()
    if ext not in SUPPORTED_FORMATS:
        raise ValueError(
            f"Unsupported output format {ext!r}. "
            f"Supported formats: {', '.join(sorted(SUPPORTED_FORMATS))}"
        )
    out_dir = os.path.dirname(os.path.abspath(path))
    os.makedirs(out_dir, exist_ok=True)
