"""Convert a folder of team-owned / licensed images into dataset/cover/*.png.

Example (PowerShell):
    python scripts/prepare_dataset.py --source "C:\\Users\\me\\Pictures\\my_photos" ^
        --source-note "Photos taken by team members" --limit 1000
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import config  # noqa: E402
from ai.dataset import prepare_cover_images  # noqa: E402
from ai.errors import AIModuleError  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--source", required=True, help="folder containing your images")
    parser.add_argument("--source-note", required=True, help="where the images come from / their licence")
    parser.add_argument("--limit", type=int, default=1000, help="maximum number of covers to add")
    parser.add_argument("--max-side", type=int, default=config.DEFAULT_MAX_COVER_SIDE)
    parser.add_argument("--min-side", type=int, default=config.MIN_COVER_SIDE)
    args = parser.parse_args()
    config.ensure_directories()
    try:
        result = prepare_cover_images(
            Path(args.source), source_note=args.source_note, limit=args.limit,
            max_side=args.max_side, min_side=args.min_side,
            progress=lambda i, n, msg: print(f"[{i}/{n}] {msg}") if i % 50 == 0 else None,
        )
    except AIModuleError as exc:
        print(f"ERROR: {exc}")
        return 1
    print(f"Added {result['added']} cover images. Total covers: {result['total_covers']}.")
    for name, reason in result["skipped"][:20]:
        print(f"  skipped {name}: {reason}")
    if len(result["skipped"]) > 20:
        print(f"  ... and {len(result['skipped']) - 20} more skipped")
    print("Next: python scripts/generate_stego_dataset.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
