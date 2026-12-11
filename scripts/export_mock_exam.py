"""Export a mixed FC1 paper from selected JSONs, or every registered lesson."""
import argparse
from pathlib import Path

from export_pdfs import render


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lessons", nargs="*", type=Path)
    parser.add_argument("--name", help="Output folder and filename prefix")
    args = parser.parse_args()
    name = args.name or (args.lessons[0].stem if len(args.lessons) == 1 else "mixed")
    if name in {".", ".."} or Path(name).name != name:
        parser.error("Provide a file stem for --name")
    render(args.lessons, name, [("mock", "Mock_Exam")])


if __name__ == "__main__":
    main()
