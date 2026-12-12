"""Export a mixed FC1 paper from selected JSONs, or every registered lesson."""
import argparse
from pathlib import Path

from export_pdfs import EDITIONS, render


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lessons", nargs="*", type=Path)
    parser.add_argument("--name", help="Output folder and filename prefix")
    parser.add_argument("--module", default="4ccs1fc1")
    parser.add_argument("--seed", type=int, default=101)
    parser.add_argument("--exclude-ids", nargs="*", default=[])
    args = parser.parse_args()
    name = args.name or (args.lessons[0].stem if len(args.lessons) == 1 else "mixed")
    if name in {".", ".."} or Path(name).name != name:
        parser.error("Provide a file stem for --name")
    excluded = [key for group in args.exclude_ids for key in group.split(",")]
    render(args.lessons, name, [("mock", EDITIONS["mock"])], args.module, args.seed,
           excluded, bool(args.name or len(args.lessons) != 1))


if __name__ == "__main__":
    main()
