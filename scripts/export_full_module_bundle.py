"""Build the 4CCS1FC1 all-weeks offline ZIP from published weekly packs and papers."""
from hashlib import sha256
from pathlib import Path
from shutil import copyfile
from zipfile import ZIP_DEFLATED, ZipFile
import json


ROOT = Path(__file__).resolve().parents[1]
MODULE = "4ccs1fc1"
BUNDLE = "4CCS1FC1_All_Weeks_Offline_Bundle.zip"
CONFIG = ROOT / "app/src/modules" / MODULE / "module.json"
EXPORTS = ROOT / "exports" / MODULE
PUBLIC = ROOT / "app/public/downloads" / MODULE


def digest(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def main() -> None:
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    weeks = [Path(path).stem for path in config["lessons"]]
    expected_weeks = [f"week_{n:02d}" for n in range(1, 12)]
    if weeks != expected_weeks:
        raise SystemExit(f"Expected registered weeks 1-11, found {weeks}")

    contents: list[tuple[Path, str]] = []
    for week in weeks:
        name = f"{week}_Offline_Pack.zip"
        exported = EXPORTS / week / name
        published = PUBLIC / week / name
        if not exported.is_file() or not published.is_file() or digest(exported) != digest(published):
            raise SystemExit(f"Missing or mismatched offline pack: {week}")
        expected_pdfs = {
            f"{week}_Guided_Notes.pdf",
            f"{week}_Practice_Workbook.pdf",
            f"{week}_Mock_Exam.pdf",
        }
        with ZipFile(exported) as pack:
            if set(pack.namelist()) != expected_pdfs or len(pack.namelist()) != 3:
                raise SystemExit(f"Unexpected files inside {name}: {pack.namelist()}")
        contents.append((exported, name))

    for paper in ("mock_exam_1", "mock_exam_2"):
        name = f"{paper}_Mock_Exam.pdf"
        exported = EXPORTS / "mocks" / name
        published = PUBLIC / "mocks" / name
        if not exported.is_file() or not published.is_file() or digest(exported) != digest(published):
            raise SystemExit(f"Missing or mismatched full-module mock: {paper}")
        contents.append((exported, name))

    target_dir = EXPORTS / "mocks"
    target_dir.mkdir(parents=True, exist_ok=True)
    bundle = target_dir / BUNDLE
    with ZipFile(bundle, "w", compression=ZIP_DEFLATED) as archive:
        for source, arcname in contents:
            archive.write(source, arcname)

    expected_names = [name for _, name in contents]
    with ZipFile(bundle) as archive:
        if archive.namelist() != expected_names:
            raise SystemExit(f"Bundle contents differ: {archive.namelist()}")
    public_bundle = PUBLIC / "mocks" / BUNDLE
    public_bundle.parent.mkdir(parents=True, exist_ok=True)
    copyfile(bundle, public_bundle)
    if digest(bundle) != digest(public_bundle):
        raise SystemExit("Published bundle does not match the export")
    print(f"Built {bundle} with {len(expected_names)} root files; published {public_bundle}")


if __name__ == "__main__":
    main()
