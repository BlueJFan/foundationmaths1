"""Export both A4 editions of a standalone FC1 lesson, entirely offline."""
import argparse
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def export(source: Path):
    lesson = json.loads(source.read_text(encoding="utf-8-sig"))
    slug = source.stem
    destination = ROOT / "exports" / slug
    destination.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory() as temp, sync_playwright() as playwright:
        bundle = Path(temp)
        subprocess.run(["node", "print.mjs", temp], cwd=ROOT / "app", check=True)
        browser = playwright.chromium.launch(headless=True)
        try:
            for edition, suffix in [("notes", "Guided_Notes"), ("workbook", "Practice_Workbook")]:
                page = browser.new_page()
                page.set_content('<!doctype html><html lang="en"><meta charset="utf-8"><div id="root"></div></html>')
                page.add_style_tag(path=bundle / "print.css")
                page.add_script_tag(path=bundle / "print.js")
                page.evaluate("args => window.renderLesson(...args)", [lesson, edition])
                page.emulate_media(media="print")
                page.evaluate("document.fonts.ready")
                if page.locator(".pages .katex-error").count():
                    raise ValueError("Invalid KaTeX in lesson")
                count = page.locator(".sheet").count()
                target = destination / f"{slug}_{suffix}.pdf"
                page.pdf(path=target, format="A4", print_background=True, prefer_css_page_size=True)
                print(f"{target} ({count} A4 pages)")
                page.close()
        finally:
            browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lesson", type=Path)
    export(parser.parse_args().lesson)
