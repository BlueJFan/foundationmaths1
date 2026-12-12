"""Export both A4 editions of a standalone FC1 lesson, entirely offline."""
import argparse
import json
from shutil import copyfile
from zipfile import ZipFile, ZIP_DEFLATED
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


EDITIONS = {"notes": "Guided_Notes", "workbook": "Practice_Workbook", "mock": "Mock_Exam"}


def publish(folder, slug):
    files = [folder / f"{slug}_{suffix}.pdf" for suffix in EDITIONS.values()]
    archive = folder / f"{slug}_Offline_Pack.zip"
    with ZipFile(archive, "w", compression=ZIP_DEFLATED) as pack:
        for pdf in files:
            pack.write(pdf, pdf.name)
    public = ROOT / "app/public/downloads" / slug
    public.mkdir(parents=True, exist_ok=True)
    for path in [*files, archive]:
        copyfile(path, public / path.name)
    print(f"Published {archive.name} and three PDFs in {folder} and {public}")


def render(sources, slug, editions):
    lessons = [json.loads(path.read_text(encoding="utf-8-sig")) for path in sources]
    if len({lesson["id"] for lesson in lessons}) != len(lessons):
        raise ValueError("Duplicate lesson ID")
    destination = ROOT / "exports" / slug
    destination.mkdir(exist_ok=True, parents=True)
    weekly = len(lessons) == 1 and slug == lessons[0]["week"]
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
                page.evaluate("args => window.renderLesson(...args)", [lessons, edition])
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
                print(f"{target} ({count} A4 pages)")
                page.close()
        finally:
            browser.close()
    if weekly:
        publish(destination, slug)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lesson", type=Path)
    source = parser.parse_args().lesson
    render([source], source.stem, [("notes", "Guided_Notes"), ("workbook", "Practice_Workbook")])
