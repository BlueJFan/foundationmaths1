"""Production browser audit for the registered 4CCS1FC1 lesson bank.

Build first with ``npm.cmd --prefix app run build``. Supports ``--width`` and
``--height`` for desktop, tablet, and narrow production checks. Use ``--shots``
to capture the requested review screens; remove that directory after inspection.
"""
import argparse
import json
import math
import re
import sys
import threading
from collections import Counter
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(errors="backslashreplace")

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app"
MODULE = APP / "src/modules/4ccs1fc1"
RAW_MATH = re.compile(r"\$|\\(?:begin\{|end\{|hline|frac)")
DIFFICULTY = {"Warmup": 0, "Exam-Level": 1, "Tricky": 2}


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


def load_module():
    config = json.loads((MODULE / "module.json").read_text(encoding="utf-8"))
    lessons = {}
    for relative in config["lessons"]:
        path = (MODULE / relative).resolve()
        lesson = json.loads(path.read_text(encoding="utf-8"))
        lessons[lesson["id"]] = lesson
    return config, lessons


def parts_for(lesson, role=None):
    return [
        (activity, part)
        for activity in lesson["activities"]
        if role is None or activity["role"] == role
        for part in activity["parts"]
    ]


def study_totals(lesson):
    learn = sum(item["estimatedMinutes"] for item in lesson["concepts"])
    practice = 0
    for activity in lesson["activities"]:
        minutes = sum(part["estimatedMinutes"] for part in activity["parts"])
        if activity["role"] == "worked":
            learn += minutes
        elif activity["role"] == "practice":
            practice += minutes
    return learn, practice, learn + practice


def expected_mock_duration(total):
    if not total:
        return 0
    lower = math.ceil(total * 1.10 / 5) * 5
    upper = math.floor(total * 1.15 / 5) * 5
    target = math.floor(total * 1.12 + 0.5)
    if lower <= upper:
        nearest_five = math.floor(total * 1.12 / 5 + 0.5) * 5
        return min(upper, max(lower, nearest_five))
    return max(total + 1, target)


def audit_js():
    return r"""() => {
      const issues=[];
      const raw=/\$|\\(?:begin\{|end\{|hline|frac)/;
      const scratchpadButtons=[...document.querySelectorAll('button')].filter(button=>/scratchpad/i.test([button.innerText,button.getAttribute('aria-label'),button.title].join(' ')));
      if(scratchpadButtons.length)issues.push('removed Scratchpad button remains in DOM');
      if(document.querySelector('canvas'))issues.push('removed drawing canvas remains in DOM');
      if(/scratchpad/i.test(document.body.innerText||''))issues.push('removed Scratchpad text remains visible');
      if(document.documentElement.scrollWidth>window.innerWidth+1)issues.push('document horizontal overflow: '+(document.documentElement.scrollWidth-window.innerWidth)+'px');
      const topbar=document.querySelector('.topbar');
      if(topbar)for(const child of topbar.querySelectorAll('button,label,strong')){
        const r=child.getBoundingClientRect();
        if(r.width&&r.right>window.innerWidth+1)issues.push('topbar control outside viewport: '+child.className);
      }
      const sidebar=document.querySelector('.outline');
      if(sidebar){
        if(raw.test(sidebar.textContent||''))issues.push('math sidebar text: '+(sidebar.textContent||'').slice(0,110));
        const box=sidebar.getBoundingClientRect();
        for(const child of sidebar.querySelectorAll('*')){
          if(!child.getClientRects().length)continue;
          const r=child.getBoundingClientRect();
          if(r.width&&r.right>box.right+1)issues.push('sidebar child overflow: '+child.className+' '+Math.round(r.right-box.right)+'px');
        }
      }
      for(const card of document.querySelectorAll('.question')){
        const origins=card.querySelectorAll('.meta .origin').length;
        if(origins>1)issues.push('duplicate question origin badges: '+origins);
        const title=card.querySelector('.question-number');
        if(title&&raw.test(title.innerText))issues.push('raw math in question title');
      }
      for(const svg of document.querySelectorAll('svg.figure')){
        const box=svg.getBoundingClientRect();
        for(const label of svg.querySelectorAll('text,foreignObject')){
          const r=label.getBoundingClientRect();
          if(r.width&&r.height&&(r.left<box.left-2||r.right>box.right+2||r.top<box.top-2||r.bottom>box.bottom+2))
            issues.push('diagram label outside viewBox: '+label.textContent.trim());
        }
      }
      return issues;
    }"""


def attach_errors(page, errors, where):
    def add(message):
        errors[message.split()[0]] += 1
        print(where(), message, flush=True)

    page.on("pageerror", lambda error: add("pageerror " + str(error)))
    page.on("console", lambda message: add("console " + message.text)
            if message.type == "error" else None)
    page.on("response", lambda response: add(f"http {response.status} {response.url}")
            if response.status >= 400 else None)
    page.on("requestfailed", lambda request: add("network " + request.url))
    page.on("dialog", lambda dialog: dialog.accept())


def issue(errors, where, message):
    errors[message.split()[0]] += 1
    print(where, message, flush=True)


def layout_scan(page, errors, where):
    for message in page.evaluate(audit_js()):
        issue(errors, where, "layout " + message)


def contrast_js():
    return r"""() => {
      const parse=value=>{
        const match=value.match(/rgba?\(([^)]+)\)/);
        if(!match)return null;
        const values=match[1].split(',').map(item=>parseFloat(item.trim()));
        return [values[0],values[1],values[2],values.length>3?values[3]:1];
      };
      const linear=value=>{value/=255;return value<=.04045?value/12.92:Math.pow((value+.055)/1.055,2.4)};
      const luminance=color=>.2126*linear(color[0])+.7152*linear(color[1])+.0722*linear(color[2]);
      const issues=[];
      const selector='.studio small,.studio .muted,.studio .prompt,.studio .meta,.studio .meta *, .studio .pill,.studio .badge,.studio .crumb,.studio .actions,.studio .ghost,.offline-indicator';
      for(const element of document.querySelectorAll(selector)){
        if(!element.getClientRects().length)continue;
        const ownText=[...element.childNodes].filter(node=>node.nodeType===Node.TEXT_NODE).map(node=>node.textContent).join(' ').trim();
        if(!ownText)continue;
        const style=getComputedStyle(element),foreground=parse(style.color);
        if(!foreground)continue;
        let background=[255,255,255];
        const chain=[];
        for(let node=element;node&&node!==document.documentElement;node=node.parentElement)chain.push(node);
        for(const node of chain.reverse()){
          const color=parse(getComputedStyle(node).backgroundColor);
          if(color&&color[3]>0)background=color.slice(0,3).map((channel,index)=>channel*color[3]+background[index]*(1-color[3]));
        }
        const fg=luminance(foreground),bg=luminance(background),ratio=(Math.max(fg,bg)+.05)/(Math.min(fg,bg)+.05);
        const size=parseFloat(style.fontSize),weight=parseInt(style.fontWeight,10)||400;
        const threshold=size>=24||(size>=18.67&&weight>=700)?3:4.5;
        if(ratio+1e-6<threshold)issues.push({selector:element.tagName.toLowerCase()+(element.className&&typeof element.className==='string'?'.'+element.className.trim().replace(/\s+/g,'.'):''),text:ownText.slice(0,50),ratio:Number(ratio.toFixed(2)),threshold,foreground:style.color,background:`rgb(${background.map(Math.round).join(', ')})`});
      }
      return issues;
    }"""


def test_contrast_modes(page, errors, where):
    original_dark = page.locator(".studio.dark").count() > 0
    toggle = page.get_by_role("button", name="Toggle dark mode")
    for dark in (False, True):
        active_dark = page.locator(".studio.dark").count() > 0
        if active_dark != dark:
            toggle.click()
            page.wait_for_function("Boolean(document.querySelector('.studio.dark')) === "+("true" if dark else "false"))
            page.wait_for_timeout(200)
        injected_status = page.evaluate("""() => {
          if (document.querySelector('.offline-indicator')) return false;
          const status = document.createElement('span');
          status.className = 'offline-indicator';
          status.textContent = 'Offline';
          status.style.position = 'fixed';
          status.style.top = '0';
          status.style.left = '0';
          status.dataset.contrastFixture = 'true';
          document.querySelector('.topbar').append(status);
          return true;
        }""")
        try:
            for finding in page.evaluate(contrast_js()):
                issue(errors, where, f"contrast {'dark' if dark else 'light'} {finding['ratio']}:1 < {finding['threshold']}:1 for {finding['selector']} text {finding['text']!r} on {finding['background']}")
        finally:
            if injected_status:
                page.locator('[data-contrast-fixture="true"]').evaluate('(element) => element.remove()')
    if (page.locator(".studio.dark").count() > 0) != original_dark:
        toggle.click()


def activate_row(page, index, errors, where):
    rows = page.locator(".outline-item")
    rows.nth(index).click()
    active = page.locator(".outline-item[aria-pressed=true]").count()
    if active != 1:
        issue(errors, where, f"active sidebar rows {active}, expected 1")
    if not rows.nth(index).get_attribute("aria-pressed") == "true":
        issue(errors, where, "selected sidebar row is not active")
    layout_scan(page, errors, where)


def activate_compact_item(page, index, errors, where):
    page.get_by_label("Item selector").select_option(str(index))
    active = page.locator(".outline-item[aria-pressed=true]").count()
    if active != 1:
        issue(errors, where, f"compact navigation leaves {active} active sidebar rows")
    layout_scan(page, errors, where)


def set_mode(page, name):
    page.locator('nav[aria-label="Study modes"] button').filter(has_text=name).first.click()


def select_week(page, week):
    page.get_by_label("Quick Week Switcher").select_option(week)
    page.wait_for_function("week => document.querySelector('main[data-active-week]')?.dataset.activeWeek === week", arg=week)


def test_m3_shell(page, errors, where):
    expected = "4CCS1FC1 Foundations of Computing 1 revision"
    if page.title() != expected:
        issue(errors, where, "document title does not use the 4CCS1FC1 revision brand")
    manifest = page.locator('link[rel="manifest"]')
    if manifest.count() != 1:
        issue(errors, where, "PWA manifest link is missing")
    help_button = page.get_by_role("button", name="Keyboard shortcuts")
    help_button.click()
    modal = page.get_by_role("dialog", name="Keyboard shortcuts")
    modal.wait_for(state="visible")
    if not modal.get_by_text("Toggle answer options A–F").count():
        issue(errors, where, "keyboard shortcuts modal is missing answer controls")
    page.keyboard.press("Escape")
    if modal.count():
        issue(errors, where, "Escape did not close the keyboard shortcuts modal")


def test_pwa_offline_switch(page, errors, where, lessons):
    try:
        page.evaluate("async () => { await navigator.serviceWorker.ready; return true }")
        cached = page.evaluate("async () => { const keys=await caches.keys(); const rows=await Promise.all(keys.map(async key=>(await caches.open(key)).keys())); const urls=rows.flat().map(request=>request.url); return {chunks:urls.filter(url=>/week_\\d+.*\\.js/.test(url)),downloads:urls.filter(url=>url.includes('/downloads/'))} }")
        if len(set(cached["chunks"])) < 11:
            issue(errors, where, f"PWA precache has {len(set(cached['chunks']))} weekly lesson chunks, expected 11")
        if cached["downloads"]:
            issue(errors, where, "PWA forced a download into the initial precache")
        page.context.set_offline(True)
        page.locator(".offline-indicator").wait_for(state="visible")
        select_week(page, "week_02")
        lesson = lessons["week_02"]
        set_mode(page, "Practice")
        page.wait_for_function("title => document.querySelector('.heading h1')?.textContent === title", arg=lesson["title"])
        if page.locator(".question").count() != 1:
            issue(errors, where, "offline switching failed to load a cached weekly lesson")
    except Exception as exc:
        issue(errors, where, "production service worker offline smoke failed: " + str(exc))
    finally:
        page.context.set_offline(False)


def check_links(page, seen, errors, where):
    for anchor in page.locator("a[download]").all():
        href = anchor.get_attribute("href")
        if not href:
            issue(errors, where, "download link has no href")
            continue
        url = anchor.evaluate("element => element.href")
        if url in seen:
            continue
        seen.add(url)
        try:
            response = page.request.get(url, timeout=15000)
            body = response.body()
            if response.status != 200:
                issue(errors, where, f"download HTTP {response.status} {url}")
            elif not body.startswith((b"%PDF", b"PK")):
                issue(errors, where, f"download has unexpected bytes {url}")
        except Exception as error:  # report every missing offline artifact
            issue(errors, where, f"download request failed {url}: {error}")


def check_copy(page, button, where, errors):
    page.evaluate("navigator.clipboard.writeText('')")
    button.click()
    try:
        page.wait_for_function("async()=> (await navigator.clipboard.readText()).length>100", timeout=5000)
    except PlaywrightTimeoutError:
        issue(errors, where, "AI prompt copy button did not populate the clipboard")


def screenshot(page, folder, name):
    if not folder:
        return
    folder.mkdir(parents=True, exist_ok=True)
    page.evaluate("window.scrollTo(0,0)")
    page.screenshot(path=folder / name, full_page=False, animations="disabled")


def walk_controls(page, errors, where):
    if not page.locator(".player").count():
        return
    step = page.locator(".player span").inner_text()
    page.get_by_role("button", name="Step forward").click()
    if page.locator(".player span").inner_text() == step:
        issue(errors, where, "walkthrough did not step forward")
    page.get_by_role("button", name="Step back").click()
    if page.locator(".player span").inner_text() != step:
        issue(errors, where, "walkthrough did not step back")
    page.get_by_role("button", name="Play").click()
    if not page.get_by_role("button", name="Pause").count():
        issue(errors, where, "walkthrough Play did not start")
    page.get_by_role("button", name="Pause").click()
    page.get_by_role("button", name="Reset").click()
    if page.locator(".player span").inner_text().split()[1] != "1":
        issue(errors, where, "walkthrough Reset did not return to step one")


def read_question(page, part, answer_ids=None):
    inputs = page.locator(".question fieldset input")
    choices = part["response"]["choices"]
    if inputs.count() != len(choices):
        raise AssertionError(f"UI has {inputs.count()} options for {part['id']} with {len(choices)} in source")
    wanted = set(answer_ids if answer_ids is not None else part["response"]["accepted"])
    for index, choice in enumerate(choices):
        if choice["id"] in wanted:
            inputs.nth(index).check()


def click_check(page):
    page.get_by_role("button", name=re.compile(r"^Check answer$")).click()
    page.locator(".feedback").wait_for(state="visible")


def test_m1_practice_tools(page, errors, where, compact=False):
    rows = page.locator(".outline-item")
    if not rows.count():
        issue(errors, where, "No Practice question available for tool checks")
        return
    if compact:
        page.get_by_label("Item selector").select_option("0")
        page.get_by_role("button", name="Topics / Questions", exact=True).click()
        page.get_by_role("complementary", name="Practice questions").get_by_role(
            "button", name="Close topics drawer", exact=True
        ).click()
    else:
        rows.first.click()
    question = page.locator(".question")
    flag = question.locator(".flag-toggle")
    flag.click()
    if flag.get_attribute("aria-pressed") != "true":
        issue(errors, where, "Practice Flag button did not persist its pressed state")
    if compact:
        page.get_by_role("button", name="Topics / Questions", exact=True).click()
    page.locator(".filter-chips button").filter(has_text="Flagged").click()
    if page.locator(".outline-item").count() != 1:
        issue(errors, where, "Flagged filter did not find the flagged Practice item")
    page.locator(".filter-chips button").filter(has_text="All").click()
    if compact:
        page.get_by_role("complementary", name="Practice questions").get_by_role(
            "button", name="Close topics drawer", exact=True
        ).click()
    question = page.locator(".question")
    inputs = question.locator(".answer-option-row input")
    cross = question.locator(".crossout").first
    inputs.first.check()
    cross.click()
    if cross.get_attribute("aria-pressed") != "true" or inputs.first.is_checked():
        issue(errors, where, "Cross-out did not dim an option and remove its selection")
    cross.click()
    if cross.get_attribute("aria-pressed") != "false":
        issue(errors, where, "Crossed-out option could not be restored")
    question.get_by_role("button", name="Guessed", exact=True).click()
    if question.get_by_role("button", name="Guessed", exact=True).get_attribute("aria-pressed") != "true":
        issue(errors, where, "Confidence selection did not become active")


def test_dashboard_week_navigation(page, errors, where, lessons):
    """Dashboard Week 4 selection must enter that lesson without the week grid."""
    if page.locator(".week-card").count() != 11:
        issue(errors, where, "Week selector regression did not start on the All Weeks dashboard")
        return
    learn_minutes, practice_minutes, total_minutes = study_totals(lessons["week_04"])
    expected_breakdown = f"Learn ~{learn_minutes} min · Practice ~{practice_minutes} min"
    week_four_card = page.locator(".week-card").filter(has=page.get_by_text("Week 4", exact=True))
    if week_four_card.count() != 1 or expected_breakdown not in week_four_card.inner_text() or f"~{total_minutes} min total" not in week_four_card.inner_text():
        issue(errors, where, "Week 4 dashboard timing rollup does not match its per-item estimates")
    page.evaluate("window.scrollTo({top: 520, behavior: 'instant'})")
    page.get_by_label("Quick Week Switcher").select_option("week_04")
    page.wait_for_function("document.querySelector('main[data-active-week=\\\"week_04\\\"]') !== null")
    page.wait_for_function("window.scrollY <= 4", timeout=5000)
    if page.locator(".week-grid").count():
        issue(errors, where, "Week 4 dropdown left the user on the All Weeks grid")
    if page.locator("main h1").inner_text() != lessons["week_04"]["title"]:
        issue(errors, where, "Week 4 dropdown did not open the selected lesson view")
    if page.locator(".week-time-summary").inner_text() != f"Learn ~{learn_minutes} min · Practice ~{practice_minutes} min · Total ~{total_minutes} min":
        issue(errors, where, "Week 4 header timing rollup does not match its per-item estimates")
    learn = page.locator('nav[aria-label="Study modes"] button[aria-current="page"]')
    if not learn.filter(has_text="Quick Learn").count():
        issue(errors, where, "Dashboard Week selection did not open Quick Learn")
    prohibited = re.compile(r"Loading sprint questions|Custom Sprint|Mistake Bank", re.I)
    if prohibited.search(page.locator("body").inner_text()):
        issue(errors, where, "removed study-tool text remains in the rendered page")
    if page.locator('[class*="sprint" i], [class*="mistake-bank" i]').count():
        issue(errors, where, "removed study-tool UI remains in the DOM")

    page.locator('nav[aria-label="Study modes"] button').filter(has_text="Practice").click()
    practice_count = sum(len(activity["parts"]) for activity in lessons["week_04"]["activities"]
                         if activity["role"] == "practice")
    badge = page.locator('nav[aria-label="Study modes"] button').filter(has_text="Practice").locator("b")
    if badge.count() != 1 or badge.inner_text().split("/")[-1] != str(practice_count):
        issue(errors, where, f"Week 4 Practice badge is not scoped to its {practice_count} questions")
    page.locator(".all-weeks").click()
    practice_badge = page.locator('nav[aria-label="Study modes"] button').filter(has_text="Practice").locator("b")
    if practice_badge.count():
        issue(errors, where, "Dashboard shows a stale active-week Practice badge")
    if page.locator(".week-card").count() != 11:
        issue(errors, where, "Dashboard did not return after the Week 4 badge check")


def test_m2_discovery(page, errors, where, lessons, shots=None):
    readiness = page.get_by_role("region", name="Revision readiness analytics")
    if readiness.count() != 1:
        issue(errors, where, "Dashboard readiness analytics strip is missing")
    elif shots:
        readiness.scroll_into_view_if_needed()
        page.screenshot(path=shots / "readiness-1440x900.png", full_page=False, animations="disabled")
    page.keyboard.press("Control+k")
    palette = page.get_by_role("dialog", name="Search all weeks")
    palette.wait_for(state="visible")
    search = palette.get_by_role("textbox", name="Search all weeks")
    search.fill("T7.4")
    if shots:
        page.screenshot(path=shots / "search-palette-1440x900.png", full_page=False, animations="disabled")
    if page.locator(".search-result-list button").count() < 2:
        issue(errors, where, "Ctrl+K search did not index Week 7 question IDs")
    search.press("ArrowDown")
    search.press("Enter")
    page.wait_for_function("document.querySelector('[aria-label=\"Quick Week Switcher\"]')?.value === 'week_07'")
    if "week_07" not in page.get_by_label("Quick Week Switcher").input_value():
        issue(errors, where, "search result did not navigate to Week 7")
    page.keyboard.press("Control+k")
    palette = page.get_by_role("dialog", name="Search all weeks")
    search = palette.get_by_role("textbox", name="Search all weeks")
    search.fill("T7.4-M3")
    result = page.locator(".search-result-list button").filter(has_text="T7.4-M3").first
    if not result.count():
        issue(errors, where, "search palette cannot find T7.4-M3")
        palette.get_by_role("button", name="Close search").click()
        return
    result.click()
    question_number = page.locator(".question .question-number")
    page.wait_for_function("document.querySelector('.question .question-number')?.textContent.includes('T7.4-M3')")
    if "T7.4-M3" not in question_number.inner_text():
        issue(errors, where, "question search did not open the exact matching card")
    page.keyboard.press("Control+k")
    page.get_by_role("dialog", name="Search all weeks").get_by_role("textbox", name="Search all weeks").press("Escape")
    if page.get_by_role("dialog", name="Search all weeks").count():
        issue(errors, where, "Escape did not close the search palette")

    page.locator(".all-weeks").click()
    if page.locator(".week-card").count() != 11:
        issue(errors, where, "Dashboard navigation did not return from search")

    if page.locator(".readiness .reference-link").count() != 1:
        issue(errors, where, "All-Weeks Cheat Sheet route is missing")
    page.locator(".readiness .reference-link").click()
    page.locator(".reference-page h1").wait_for()
    page.get_by_role("button", name="Week 7", exact=True).click()
    if not page.locator(".reference-card").count():
        issue(errors, where, "Cheat Sheet week filter shows no Week 7 concepts")
    if page.locator(".scope-not-exam").count():
        issue(errors, where, "Cheat Sheet default filter left not-exam concepts visible")
    page.get_by_role("button", name="Week 3", exact=True).click()
    page.get_by_label("Hide [Not Exam Material]").uncheck()
    if not page.locator(".scope-not-exam").count():
        issue(errors, where, "Cheat Sheet cannot reveal not-exam callouts")
    if shots:
        page.screenshot(path=shots / "cheat-sheet-1440x900.png", full_page=False, animations="disabled")
    page.locator(".reference-heading button").click()

def test_review_practice_persistence(page, lesson, errors, where, shots, mobile=False):
    practice = parts_for(lesson, "practice")
    _first_activity, first_part = sorted(practice, key=lambda pair: DIFFICULTY[pair[1]["difficulty"]])[0]
    rows = page.locator(".outline-item")
    row = rows.filter(has_text=re.compile(re.escape(first_part["id"]) + r"(?:\s|$)"))
    if not row.count():
        issue(errors, where, "could not locate practice persistence card " + first_part["id"])
        return
    if mobile:
        page.get_by_label("Item selector").select_option("0")
    else:
        row.first.click()
    wrong_ids = [choice["id"] for choice in first_part["response"]["choices"]
                 if choice["id"] not in first_part["response"]["accepted"]]
    page.get_by_role("button", name=re.compile("Show hint")).click()
    if page.locator(".hint p").count() != 1:
        issue(errors, where, "H hint shortcut button did not reveal the first hint")
    read_question(page, first_part, wrong_ids[:1])
    page.locator(".question .prompt").click()
    page.keyboard.press("Enter")
    page.locator(".feedback").wait_for(state="visible")
    saved_feedback = page.locator(".feedback").inner_text()
    next_id = sorted(practice, key=lambda pair: DIFFICULTY[pair[1]["difficulty"]])[1][1]["id"]
    page.locator(".question .prompt").click()
    page.keyboard.press("ArrowRight")
    if next_id not in page.locator(".question .meta").inner_text():
        issue(errors, where, "ArrowRight did not advance to the next Practice item")
    page.keyboard.press("ArrowLeft")
    if first_part["id"] not in page.locator(".question .meta").inner_text():
        issue(errors, where, "ArrowLeft did not return to the prior Practice item")
    set_mode(page, "Review")
    if page.locator(".question").count() != 1:
        issue(errors, where, "Review did not open its due card")
        return
    if first_part["id"] not in page.locator(".question .meta").inner_text():
        issue(errors, where, "Review opened a different card than the Practice attempt")
        return
    read_question(page, first_part)
    click_check(page)
    set_mode(page, "Practice")
    row = page.locator(".outline-item").filter(has_text=re.compile(re.escape(first_part["id"]) + r"(?:\s|$)"))
    if mobile:
        page.get_by_label("Item selector").select_option("0")
    else:
        row.first.click()
    if not page.locator(".feedback").count():
        issue(errors, where, "Practice feedback disappeared after a Review answer")
        return
    restored_feedback = page.locator(".feedback").inner_text()
    if restored_feedback != saved_feedback:
        issue(errors, where, "Practice answer or submitted feedback changed after Review")
    if shots:
        page.locator(".feedback").scroll_into_view_if_needed()
        page.screenshot(path=shots / f"feedback-{where.split('/')[0]}-{page.viewport_size['width']}x{page.viewport_size['height']}.png",
                        full_page=False, animations="disabled")


def test_week_mock(page, lessons, week, errors, where, seen):
    set_mode(page, "Mock Exams")
    page.get_by_role("button", name="Start timed mock").click()
    if page.locator("a[download],.hintBtn,.solution").count():
        issue(errors, where, "offline links, hints, or solutions visible during a closed-book attempt")
    paper = json.loads((MODULE / "papers" / f"{week}.json").read_text(encoding="utf-8"))
    task_by_id = {f"{lesson_id}/{part['id']}": part
                  for lesson_id, lesson in lessons.items()
                  for _activity, part in parts_for(lesson)}
    nav = page.locator(".examnav button[aria-pressed]")
    if nav.count() != 10:
        issue(errors, where, f"mock navigator has {nav.count()} buttons, expected 10")
    for index, part_id in enumerate(paper["ids"]):
        part = task_by_id.get(part_id)
        if not part:
            issue(errors, where, "paper ID does not resolve: " + part_id)
            continue
        nav.nth(index).click()
        if index==0:
            question=page.locator(".question")
            flag=question.locator(".flag-toggle")
            flag.click()
            if flag.get_attribute("aria-pressed")!="true":
                issue(errors,where,"Mock Flag button did not become active")
            options=question.locator(".answer-option-row input")
            cross=question.locator(".crossout").first
            options.first.check();cross.click()
            if options.first.is_checked():issue(errors,where,"Mock cross-out did not unselect the option")
            cross.click()
            question.get_by_role("button",name="Unsure",exact=True).click()
        read_question(page, part)
        layout_scan(page, errors, f"{where}/Q{index+1}")
    page.locator(".examnav").get_by_role("button", name="Submit exam", exact=True).click()
    page.locator(".exam-results").wait_for(state="visible")
    if page.locator(".exam-results").get_attribute("data-paper-week") != week:
        issue(errors, where, "completed result is not bound to its paper's week")
    if page.locator(f'[data-download-week="{week}"]').count() != 1:
        issue(errors, where, f"completed {week} paper has no matching week downloads")
    links = [a.evaluate("element => element.href") for a in page.locator("a[download]").all()]
    if not links or any(f"/{week}/" not in url for url in links):
        issue(errors, where, "mock results show downloads outside " + week)
    check_links(page, seen, errors, where)


def test_week_mock_timer(page, lessons, week, errors, where):
    paper = json.loads((MODULE / "papers" / f"{week}.json").read_text(encoding="utf-8"))
    parts = {f"{week}/{part['id']}": part for _activity, part in parts_for(lessons)}
    total = sum(parts[item]["estimatedMinutes"] for item in paper["ids"] if item in parts)
    expected = expected_mock_duration(total)
    set_mode(page, "Mock Exams")
    page.wait_for_function("expected => document.querySelector('.intro h2')?.textContent === expected",
                           arg=f"{len(paper['ids'])} compulsory questions · {expected} minutes")
    set_mode(page, "Practice")


def test_named_mock_attempts(page, errors, where):
    for paper_id in ("mock_exam_1", "mock_exam_2"):
        paper = json.loads((MODULE / "papers" / f"{paper_id}.json").read_text(encoding="utf-8"))
        page.locator(".papers button").filter(has_text=paper["title"]).click()
        start = page.get_by_role("button", name="Start timed mock")
        start.wait_for(state="visible")
        page.wait_for_function("() => document.querySelector('.intro h2')?.textContent.includes('120 minutes')")
        if not re.search(r"\b10 compulsory questions · 120 minutes\b", page.locator(".intro h2").inner_text()):
            issue(errors, where, f"{paper_id} timer is not fixed at 120 minutes")
        if page.locator(f'[data-download-paper="{paper_id}"] a[download]').count() != 1:
            issue(errors, where, f"{paper_id} does not expose its paper-scoped offline file")
        start.click()
        nav = page.locator(".examnav button[aria-pressed]")
        if nav.count() != 10:
            issue(errors, where, f"{paper_id} has {nav.count()} navigator controls, expected 10")
        if page.locator("a[download],.hintBtn,.solution").count():
            issue(errors, where, f"{paper_id} attempt exposed a download, hint, or solution")
        question = page.locator(".question")
        question.locator(".prompt").click()
        page.keyboard.press("1")
        if not question.locator(".answer-option-row input").first.is_checked():
            issue(errors, where, f"{paper_id} did not respond to the 1 option shortcut")
        page.keyboard.press("ArrowRight")
        if "Q2 of 10" not in page.locator(".question .question-number").inner_text():
            issue(errors, where, f"{paper_id} ArrowRight did not advance to question 2")
        page.keyboard.press("ArrowLeft")
        if "Q1 of 10" not in page.locator(".question .question-number").inner_text():
            issue(errors, where, f"{paper_id} ArrowLeft did not return to question 1")
        nav.nth(9).click()
        if "Q10 of 10" not in page.locator(".question .question-number").inner_text():
            issue(errors, where, f"{paper_id} navigator did not open question 10")
        page.get_by_role("button", name="Discard attempt").click()
        page.get_by_role("button", name="Start timed mock").wait_for(state="visible")


def run_week(browser, base_url, week, lesson, lessons, args, seen):
    page = browser.new_page(viewport={"width": args.width, "height": args.height},
                            permissions=["clipboard-read", "clipboard-write"])
    where = f"{week}/{args.width}x{args.height}"
    errors = Counter()
    attach_errors(page, errors, lambda: where)
    page.goto(base_url, wait_until="networkidle")
    page.get_by_text("4CCS1FC1 Foundations of Computing 1 revision", exact=True).wait_for()
    page.get_by_role("heading", name="Dashboard", exact=True).wait_for()
    if page.locator(".week-card").count() != len(lessons):
        issue(errors, where, "Dashboard does not show every registered week")
    layout_scan(page, errors, where)
    if args.shots and week == "week_01":
        screenshot(page, args.shots, f"dashboard-{args.width}x{args.height}.png")
    check_links(page, seen, errors, where)
    if week == "week_01":
        prompt_banner = page.locator(".prompt-banner")
        if prompt_banner.count() != 1 or prompt_banner.get_attribute("open") is not None:
            issue(errors, where, "Dashboard AI prompt banner is not collapsed by default")
        else:
            prompt_banner.locator("summary").first.click()
        check_copy(page, page.locator(".generator .copy button"), where, errors)
        if prompt_banner.count() and prompt_banner.get_attribute("open") is not None:
            prompt_banner.locator("summary").first.click()
        test_dashboard_week_navigation(page, errors, where, lessons)
        test_m2_discovery(page, errors, where, lessons, args.shots if args.shots and args.width == 1440 else None)
        test_m3_shell(page, errors, where)
        if args.width == 1440:
            test_pwa_offline_switch(page, errors, where, lessons)

    select_week(page, week)
    if page.get_by_label("Quick Week Switcher").input_value() != week:
        issue(errors, where, "Quick Week Switcher did not select " + week)

    page.locator('nav[aria-label="Study modes"] button').filter(has_text="Quick Learn").click()
    page.get_by_role("button", name="Full Week", exact=True).click()
    learn_rows = page.locator(".outline-item")
    expected_worked = sum(len(activity["parts"]) for activity in lesson["activities"] if activity["role"] == "worked")
    if learn_rows.count() != len(lesson["concepts"]) + expected_worked:
        issue(errors, where, f"Quick Learn rows {learn_rows.count()} != concepts + worked examples")
    layout_scan(page, errors, where)
    if args.width <= 960 and learn_rows.count():
        page.get_by_role("button", name="Topics / Questions", exact=True).click()
        if not page.locator(".outline.drawer-open").is_visible():
            issue(errors, where, "tablet Quick Learn drawer did not open")
        layout_scan(page, errors, f"{where}/learn/drawer")
    for index in range(learn_rows.count()):
        if args.width <= 960 and index == 0:
            activate_row(page, index, errors, f"{where}/learn/{index+1}")
        elif args.width <= 960:
            activate_compact_item(page, index, errors, f"{where}/learn/{index+1}")
        else:
            activate_row(page, index, errors, f"{where}/learn/{index+1}")
        if index == 0:
            walk_controls(page, errors, f"{where}/learn/walkthrough")
            check_copy(page, page.locator(".concept .copy button").first, where, errors)
            if args.shots and args.width == 1440 and week in {"week_02", "week_06", "week_07", "week_08"}:
                screenshot(page, args.shots, f"{week}-concept-diagram-1440x900.png")
    if week == "week_07":
        w2 = page.locator(".outline-item").filter(has_text=re.compile(r"W2.*Find meteorology"))
        if w2.count():
            if args.width <= 960:
                worked_ids = [part["id"] for _activity, part in parts_for(lesson, "worked")]
                activate_compact_item(page, len(lesson["concepts"]) + worked_ids.index("W2"), errors, f"{where}/learn/W2")
            else:
                w2.first.click()
            if args.width == 1440 and args.shots:
                screenshot(page, args.shots, "week_07-quick-learn-W2-1440x900.png")
            walk_controls(page, errors, f"{where}/learn/W2/walkthrough")
            if args.width == 1440 and args.shots:
                page.locator(".walk .player").scroll_into_view_if_needed()
                page.screenshot(path=args.shots / "week_07-quick-learn-W2-walkthrough-1440x900.png",
                                full_page=False, animations="disabled")
            layout_scan(page, errors, f"{where}/learn/W2")
        else:
            issue(errors, where, "Week 7 W2 worked example has no concise sidebar title")

    page.locator('nav[aria-label="Study modes"] button').filter(has_text="Practice").click()
    page.get_by_role("button", name="Full Week", exact=True).click()
    if week == "week_01":
        test_contrast_modes(page, errors, where)
    practice = parts_for(lesson, "practice")
    rows = page.locator(".outline-item")
    if rows.count() != len(practice):
        issue(errors, where, f"Practice rows {rows.count()} != source parts {len(practice)}")
    if page.locator(".filter-chips button").count() != 6:
        issue(errors, where, "Practice filter chip set is incomplete")
    if args.width <= 960:
        page.get_by_role("button", name="Topics / Questions", exact=True).click()
        if not page.locator(".outline.drawer-open").is_visible():
            issue(errors, where, "tablet Practice drawer did not open")
        layout_scan(page, errors, f"{where}/practice/drawer")
    for filter_name, expected in [
        ("All", len(practice)),
        ("Official", sum(part["origin"] == "official" for _activity, part in practice)),
        ("AI Extra", sum(part["origin"] == "generated" for _activity, part in practice)),
        ("Unanswered", len(practice)),
        ("Needs Retry", 0),
        ("Flagged", 0),
    ]:
        page.get_by_role("button", name=filter_name, exact=True).click()
        count = page.locator(".outline-item").count()
        if count != expected:
            issue(errors, where, f"Practice filter {filter_name} shows {count}; expected {expected}")
        if page.locator(f'.filter-chips button[aria-pressed="true"]').inner_text() != filter_name:
            issue(errors, where, f"Practice filter {filter_name} did not become active")
    page.get_by_role("button", name="All", exact=True).click()
    rows = page.locator(".outline-item")
    for index in range(rows.count()):
        if args.width <= 960 and index == 0:
            activate_row(page, index, errors, f"{where}/practice/{index+1}")
        elif args.width <= 960:
            activate_compact_item(page, index, errors, f"{where}/practice/{index+1}")
        else:
            activate_row(page, index, errors, f"{where}/practice/{index+1}")
    if week == "week_07":
        m3 = page.locator(".outline-item").filter(has_text=re.compile(r"T7\.4-M3.*Adjacency matrix M3"))
        if m3.count() != 1:
            issue(errors, where, "T7.4-M3 title is missing, cryptic, or duplicated")
        else:
            if args.width <= 960:
                ordered_practice = sorted(parts_for(lesson, "practice"), key=lambda pair: DIFFICULTY[pair[1]["difficulty"]])
                m3_index = next(i for i, (_activity, part) in enumerate(ordered_practice) if part["id"] == "T7.4-M3")
                activate_compact_item(page, m3_index, errors, f"{where}/practice/T7.4-M3")
            else:
                m3.first.click()
            if args.shots:
                screenshot(page, args.shots, f"week_07-practice-T7.4-M3-{args.width}x{args.height}.png")
            layout_scan(page, errors, f"{where}/practice/T7.4-M3")
            question = page.locator(".question")
            question.locator(".prompt").click()
            option = question.locator(".answer-option-row input").first
            page.keyboard.press("1")
            if not option.is_checked():
                issue(errors, where, "1 shortcut did not select answer option A")
            page.keyboard.press("1")
            page.keyboard.press("f")
            if question.locator(".flag-toggle").get_attribute("aria-pressed") != "true":
                issue(errors, where, "F shortcut did not flag the active question")
            page.keyboard.press("f")
            page.keyboard.press("h")
            if page.locator(".hint p").count() != 1:
                issue(errors, where, "H shortcut did not reveal the first hint")
            page.locator(".focus-toggle").click()
            if not page.locator(".studio.zen").count() or page.locator(".topbar").is_visible():
                issue(errors, where, "Focus Mode did not hide the top chrome")
            page.keyboard.press("?")
            page.get_by_role("dialog", name="Keyboard shortcuts").wait_for(state="visible")
            page.keyboard.press("Escape")
            page.keyboard.press("Escape")
            if page.locator(".studio.zen").count():
                issue(errors, where, "Escape did not exit Focus Mode")
    test_m1_practice_tools(page, errors, where, args.width<=960)
    test_week_mock_timer(page, lesson, week, errors, where)
    check_links(page, seen, errors, where)

    if args.width <= 960:
        page.get_by_role("button", name="Topics / Questions", exact=True).click()
        if not page.locator(".outline.drawer-open").is_visible():
            issue(errors, where, "tablet topics drawer did not open")
        if page.locator(".compact-nav").count() != 1:
            issue(errors, where, "tablet item navigation bar is missing")
        page.locator(".outline-item").first.click()
        if page.locator(".outline.drawer-open").is_visible():
            issue(errors, where, "tablet topics drawer stayed open after choosing an item")

    # Switching lessons from an active study mode keeps the current mode and card navigation.
    other_week = "week_02" if week != "week_02" else "week_03"
    select_week(page, other_week)
    if page.get_by_label("Quick Week Switcher").input_value() != other_week:
        issue(errors, where, "Quick Week Switcher failed while inside Practice")
    active_mode = page.locator('nav[aria-label="Study modes"] button[aria-current="page"]')
    if not active_mode.filter(has_text="Practice").count() or page.locator(".week-grid").count():
        issue(errors, where, "Week dropdown did not preserve the active Practice view")
    other_count = sum(len(activity["parts"]) for activity in lessons[other_week]["activities"]
                      if activity["role"] == "practice")
    other_badge = page.locator('nav[aria-label="Study modes"] button').filter(has_text="Practice").locator("b")
    if other_badge.count() != 1 or other_badge.inner_text().split("/")[-1] != str(other_count):
        issue(errors, where, f"{other_week} Practice badge does not match its question count")
    select_week(page, week)
    if week == "week_01":
        page.locator(".all-weeks").click()
        if page.locator(".week-card").count() != len(lessons):
            issue(errors, where, "Dashboard / All Weeks button did not return to the week cards")
        select_week(page, week)
        set_mode(page, "Practice")
        page.get_by_role("button", name="Full Week", exact=True).click()
        test_review_practice_persistence(page, lesson, errors, where, args.shots if args.width == 1440 else None,
                                         mobile=args.width <= 960)
    if week == "week_07":
        # Re-open the Week 7 practice mode after the direct lesson switch.
        set_mode(page, "Practice")
        test_week_mock(page, lessons, week, errors, where, seen)
        page.get_by_role("button", name="New mock exam").click()
        for paper_id in ("mock_exam_1", "mock_exam_2"):
            paper = json.loads((MODULE / "papers" / f"{paper_id}.json").read_text(encoding="utf-8"))
            page.locator(".papers button").filter(has_text=paper["title"]).click()
            selector = page.locator(f'[data-download-paper="{paper_id}"] a[download]')
            if selector.count() != 1 or not selector.get_attribute("href").endswith(f"/mocks/{paper_id}_Mock_Exam.pdf"):
                issue(errors, where, f"{paper_id} does not show its matching full-module PDF")
            check_links(page, seen, errors, where)
        test_named_mock_attempts(page, errors, where)

    for key_name, count in errors.items():
        if count:
            print(f"{where}: {key_name}={count}", flush=True)
    page.close()
    return errors


def week_label(week):
    return "Week " + str(int(week.split("_")[1]))


def label_text(text):
    return text.split("›")[-1].strip().split(" ")[0] if "›" in text else text.split()[-1]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--width", type=int, default=1440)
    parser.add_argument("--height", type=int, default=900)
    parser.add_argument("--shots", type=Path)
    args = parser.parse_args()
    config, lesson_list = load_module()
    weeks = [Path(relative).stem for relative in config["lessons"]]
    expected_weeks = [f"week_{number:02d}" for number in range(1, 9)]
    if weeks[:8] != expected_weeks:
        raise SystemExit(f"FC1 registered weeks differ from Weeks 1–8: {weeks}")
    errors = Counter()
    checked_links = set()
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=str(APP / "dist")))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    browser = None
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            base_url = f"http://127.0.0.1:{server.server_port}"
            for week in weeks:
                result = run_week(browser, base_url, week, lesson_list[week], lesson_list, args, checked_links)
                errors.update(result)
            print("Offline links checked:", len(checked_links))
    finally:
        if browser:
            try:
                browser.close()
            except Exception:
                pass
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
    print("Audit errors:", dict(sorted(errors.items())))
    raise SystemExit(1 if errors else 0)
