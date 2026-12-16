"""Create one Stego image for every Cover image and write dataset/metadata.csv."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import config  # noqa: E402
from ai.dataset import generate_stego_dataset, validate_dataset  # noqa: E402
from ai.errors import AIModuleError  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=config.RANDOM_SEED)
    parser.add_argument("--ratios", type=float, nargs="+", default=list(config.PAYLOAD_RATIOS),
                        help="payload ratios (fraction of LSB capacity), e.g. 0.1 0.25 0.5 0.75")
    args = parser.parse_args()
    config.ensure_directories()
    try:
        df = generate_stego_dataset(ratios=tuple(args.ratios), seed=args.seed,
                                    progress=lambda i, n, m: print(f"[{i}/{n}] {m}") if i % 50 == 0 else None)
        report = validate_dataset(df)
    except AIModuleError as exc:
        print(f"ERROR: {exc}")
        return 1
    print(f"Created {report['stegos']} stego images for {report['covers']} covers.")
    for warning in report["warnings"]:
        print(f"WARNING: {warning}")
    for error in report["errors"]:
        print(f"ERROR: {error}")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
