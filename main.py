#!/usr/bin/env python3
"""Entry point / CLI for the Video Merger tool."""

import sys
import argparse

from utils import setup_logging, validate_input_files, validate_output_path
from merger import merge_videos


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="merger",
        description="Merge multiple video files into one, with optional trimming and transitions.",
    )
    sub = parser.add_subparsers(dest="command")

    # ------------------------------------------------------------------ merge
    merge_cmd = sub.add_parser("merge", help="Merge video files.")
    merge_cmd.add_argument(
        "inputs",
        nargs="+",
        metavar="INPUT",
        help="One or more input video file paths (.mp4, .mkv, .avi, .mov).",
    )
    merge_cmd.add_argument(
        "-o", "--output",
        default="output.mp4",
        metavar="OUTPUT",
        help="Output file path (default: output.mp4).",
    )
    merge_cmd.add_argument(
        "--trim",
        nargs="+",
        metavar="START,END",
        default=None,
        help=(
            "Per-clip trim ranges as 'start,end' pairs (one per input file). "
            "Timestamps can be HH:MM:SS, MM:SS, or plain seconds. "
            "Example: --trim 0:05,1:20 0:00,2:00"
        ),
    )
    merge_cmd.add_argument(
        "--transition",
        choices=["none", "crossfade", "fade_to_black"],
        default="none",
        help="Transition type between clips (default: none).",
    )
    merge_cmd.add_argument(
        "--transition-duration",
        type=float,
        default=0.5,
        metavar="SECONDS",
        help="Duration of the transition in seconds (default: 0.5).",
    )
    merge_cmd.add_argument(
        "--verbose",
        action="store_true",
        help="Enable detailed debug logging.",
    )

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(0)

    # Setup logging first so every subsequent message is formatted properly
    logger = setup_logging(verbose=args.verbose)

    try:
        if args.command == "merge":
            logger.debug("Arguments: %s", vars(args))

            # Validate inputs
            validate_input_files(args.inputs)
            validate_output_path(args.output)

            if args.trim and len(args.trim) > len(args.inputs):
                parser.error(
                    f"Too many --trim values ({len(args.trim)}) "
                    f"for {len(args.inputs)} input file(s)."
                )

            merge_videos(
                input_paths=args.inputs,
                output_path=args.output,
                trim_args=args.trim,
                transition=args.transition,
                transition_duration=args.transition_duration,
            )

    except (FileNotFoundError, ValueError) as exc:
        logger.error("%s", exc)
        sys.exit(1)
    except KeyboardInterrupt:
        logger.warning("Interrupted by user.")
        sys.exit(130)
    except Exception as exc:  # noqa: BLE001
        logger.exception("Unexpected error: %s", exc)
        sys.exit(1)


if __name__ == "__main__":
    main()
