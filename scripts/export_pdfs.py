"""Export the A4 editions of a registered module lesson, entirely offline."""
import argparse
import re
import json
from shutil import copyfile
from zipfile import ZipFile, ZIP_DEFLATED
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


EDITIONS = {"notes": "Guided_Notes", "workbook": "Practice_Workbook", "mock": "Mock_Exam"}


def publish(folder, slug, module):
    files = [folder / f"{slug}_{suffix}.pdf" for suffix in EDITIONS.values()]
    archive = folder / f"{slug}_Offline_Pack.zip"
    with ZipFile(archive, "w", compression=ZIP_DEFLATED) as pack:
        for pdf in files:
            pack.write(pdf, pdf.name)
    public = ROOT / "app/public/downloads" / module / slug
    public.mkdir(parents=True, exist_ok=True)
    for path in [*files, archive]:
        copyfile(path, public / path.name)
        # Preserve existing Week 1 bookmarks.
        old = ROOT / "app/public/downloads" / slug
        if module == "4ccs1fc1" and old.is_dir():
            copyfile(path, old / path.name)
    print(f"Published {archive.name} and three PDFs in {folder} and {public}")


def render(sources, slug, editions, module="4ccs1fc1", seed=101, exclude=(), named=False):
    if not all(re.fullmatch(r"[a-zA-Z0-9_-]+", s) for s in (module, slug)):
        raise ValueError("Invalid module or paper name")
    base = ROOT / "app/src/modules" / module
    config = json.loads((base / "module.json").read_text(encoding="utf8"))
    full_selection = not sources
    sources = sources or [base / path for path in config["lessons"]]
    manifests = base / "papers"
    manifests.mkdir(exist_ok=True)
    blocked = list(exclude)
    if named:
        for path in manifests.glob("*.json"):
            if path.stem != slug:
                blocked.extend(json.loads(path.read_text(encoding="utf8"))["ids"])
    title = ("Full-Module " + slug.replace("_", " ").title() if named
             else slug.replace("_", " ").title() + " Mock Exam")
    lessons = [json.loads(path.read_text(encoding="utf-8-sig")) for path in sources]
    if len({lesson["id"] for lesson in lessons}) != len(lessons):
        raise ValueError("Duplicate lesson ID")
    destination = ROOT / "exports" / module / ("mocks" if named else slug)
    destination.mkdir(exist_ok=True, parents=True)
    weekly = not named and len(lessons) == 1 and slug == lessons[0]["week"]
    reserved = []
    if module=="4ccs1fc1" and any(name=="mock" for name,_ in editions):
        from synthesis import PAPERS
        if weekly:
            # Keep the long-form papers fresh for a first sitting.
            blocked.extend(pid for group in PAPERS.values() for pid in group)
        if full_selection and (slug,seed) in (("mock_exam_1",101),("mock_exam_2",202)) and not exclude:
            reserved=PAPERS[seed]
            if set(blocked).intersection(reserved):
                raise ValueError("Reissue weekly packs before publishing the reserved papers")
    if weekly:
        # Either entry point can bootstrap the entire pack from a clean checkout.
        requested = dict(editions)
        for name, suffix in EDITIONS.items():
            pdf = destination / f"{slug}_{suffix}.pdf"
            if not pdf.exists() or pdf.stat().st_mtime_ns < sources[0].stat().st_mtime_ns:
                requested[name] = suffix
        editions = requested.items()
    with TemporaryDirectory() as temp, sync_playwright() as playwright:
        bundle = Path(temp)
        subprocess.run(["node", "print.mjs", temp], cwd=ROOT / "app", check=True)
        browser = playwright.chromium.launch(headless=True)
        try:
            for edition, suffix in editions:
                page = browser.new_page()
                page.set_content('<!doctype html><html lang="en"><meta charset="utf-8"><div id="root"></div></html>')
                page.add_style_tag(path=bundle / "print.css")
                page.add_script_tag(path=bundle / "print.js")
                page.evaluate("args => window.renderLesson(...args)", [lessons, edition, config["code"], title, seed, blocked, reserved])
                ids = page.evaluate("window.paperIds")
                if reserved and ids != reserved:
                    raise ValueError("Named paper order differs from the calibrated selection")
                if named and len(ids) != 10:
                    raise ValueError("Need ten unused eligible questions for a named paper")
                page.emulate_media(media="print")
                page.evaluate("document.fonts.ready")
                if page.locator(".pages .katex-error").count():
                    raise ValueError("Invalid KaTeX in lesson")
                # An unbreakable formula can overflow its grid cell even when
                # the containing page still fits. Check each option separately.
                if page.locator(".pages .options > div").evaluate_all(
                    "cells => cells.some(c => c.scrollWidth > c.clientWidth + 1)"
                ):
                    raise ValueError("Option overflow. Shorten or split the affected formula.")
                count = page.locator(".sheet").count()
                target = destination / f"{slug}_{suffix}.pdf"
                page.pdf(path=target, format="A4", print_background=True, prefer_css_page_size=True)
                if edition == "mock":
                    manifest = manifests / f"{slug}.json"
                    manifest.write_text(json.dumps(dict(title=title, ids=ids, seed=seed), indent=2)+"\n", encoding="utf8")
                    if named:
                        public = ROOT / "app/public/downloads" / module / "mocks"
                        public.mkdir(parents=True, exist_ok=True)
                        copyfile(target, public / target.name)
                print(f"{target} ({count} A4 pages)")
                page.close()
        finally:
            browser.close()
    if weekly:
        publish(destination, slug, module)
        if module == "4ccs1fc1":
            legacy = ROOT / "exports" / slug
            legacy.mkdir(exist_ok=True)
            for file in destination.glob(f"{slug}_*"):
                copyfile(file, legacy / file.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lesson", type=Path)
    parser.add_argument("--module", default="4ccs1fc1")
    args = parser.parse_args()
    source = args.lesson
    render([source], source.stem, EDITIONS.items(), args.module)
