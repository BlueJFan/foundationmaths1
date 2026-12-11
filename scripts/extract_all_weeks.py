import json
import re
from pathlib import Path
import pymupdf

SOURCE_DIR = Path(r"C:\Users\webit\Downloads\4CCS1FC1 Foundations of Computing 1(26~27 SEM1 000001)")
OUT_DIR = Path("extracted")
DPI = 180

def detect_week(rel_path: Path) -> str:
    rel_str = rel_path.as_posix()

    m = re.search(r"week[\s._-]*0*(\d{1,2})\b", rel_str, re.IGNORECASE)
    if m and 1 <= int(m.group(1)) <= 12:
        return f"week_{int(m.group(1)):02d}"

    m = re.search(r"[\s._-]0*(\d{1,2})$", rel_path.stem)
    if m and 1 <= int(m.group(1)) <= 12:
        return f"week_{int(m.group(1)):02d}"

    if len(rel_path.parts) > 1:
        folder = re.sub(r"[^A-Za-z0-9]+", "_", rel_path.parts[0]).strip("_").lower()
        return folder or "other"
    return "other"

def sanitize(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9_-]+", "_", name).strip("_")

def process_pdf(pdf_path: Path, week_out: Path, used_slugs: set) -> dict:
    doc = pymupdf.open(pdf_path)
    base_slug = sanitize(pdf_path.stem)
    slug = base_slug
    counter = 2
    while slug in used_slugs:
        slug = f"{base_slug}_{counter}"
        counter += 1
    used_slugs.add(slug)

    pages_dir = week_out / "pages" / slug
    pages_dir.mkdir(parents=True, exist_ok=True)

    text_chunks = []
    visual_pages = []

    for i, page in enumerate(doc, start=1):
        text = page.get_text("text").strip()
        text_chunks.append(f"--- PAGE {i} ---\n{text}\n")

        has_images = len(page.get_images(full=True)) > 0
        has_vector_diagrams = len(page.get_drawings()) > 12

        if has_images or has_vector_diagrams:
            img_path = pages_dir / f"page_{i:02d}.png"
            page.get_pixmap(dpi=DPI).save(img_path)
            visual_pages.append(str(img_path.as_posix()))

    text_file = week_out / f"{slug}.md"
    text_file.write_text("\n".join(text_chunks), encoding="utf-8")
    doc.close()

    return {
        "file": pdf_path.name,
        "source_path": str(pdf_path),
        "pages": len(text_chunks),
        "text_path": str(text_file.as_posix()),
        "visual_pages": visual_pages,
        "is_keywords": "keyword" in pdf_path.name.lower(),
    }

def main():
    if not SOURCE_DIR.exists():
        raise FileNotFoundError(f"Folder not found: {SOURCE_DIR}")

    OUT_DIR.mkdir(exist_ok=True)
    grouped = {}

    for pdf in sorted(SOURCE_DIR.rglob("*.pdf")):
        rel = pdf.relative_to(SOURCE_DIR)
        group = detect_week(rel)
        grouped.setdefault(group, []).append(pdf)

    non_pdfs = [
        p.relative_to(SOURCE_DIR).as_posix()
        for p in sorted(SOURCE_DIR.rglob("*"))
        if p.is_file() and p.suffix.lower() in {".pptx", ".ppt", ".docx", ".doc"}
    ]

    manifest = {"source_dir": str(SOURCE_DIR), "weeks": {}, "non_pdf_files": non_pdfs}

    for group in sorted(grouped.keys()):
        week_out = OUT_DIR / group
        week_out.mkdir(parents=True, exist_ok=True)
        used_slugs = set()

        entries = []
        for pdf in grouped[group]:
            try:
                entries.append(process_pdf(pdf, week_out, used_slugs))
            except Exception as e:
                print(f"  [SKIPPED] {pdf.name}: {e}")

        manifest["weeks"][group] = entries
        diagrams = sum(len(e["visual_pages"]) for e in entries)
        print(f"{group}: {len(entries)} PDFs -> {diagrams} diagram pages rendered")

    if non_pdfs:
        print(f"\nNon-PDF files found ({len(non_pdfs)}):")
        for f in non_pdfs:
            print(f"  - {f}")

    manifest_path = OUT_DIR / "course_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"\nDone! Manifest saved to {manifest_path}")

if __name__ == "__main__":
    main()