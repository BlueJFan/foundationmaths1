"""Build app first. Run with --shots DIR to retain representative screenshots."""
import argparse
import json
import threading
from collections import Counter
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright

APP = Path(__file__).resolve().parents[1] / "app"
MODULE = APP / "src/modules/4ccs1fc1"
SCAN = r"""async ({item,learn})=>{
 const all=s=>Array.from(document.querySelectorAll(s)), one=s=>document.querySelector(s)
 const issues=new Set(), fail=(type,msg)=>issues.add(type+' '+msg)
 const rows=all('.outline button'), row=rows[item]
 const click=async el=>{el.click();await Promise.resolve()}
 const raw=/\$|\\(?:begin\{|end\{|hline|frac|subseteq|in\b)/
 function scan(root=document){
   for(const e of root.querySelectorAll('*')){
     if(e.closest('.katex,svg:not(.figure)')||!e.getClientRects().length)continue
     const r=e.getBoundingClientRect(), p=e.parentElement
     const name=e.localName+'.'+e.getAttribute('class')+' '+e.textContent.trim().slice(0,45)
     if(e.matches('.katex-error')||raw.test(e.title||'')||[...e.childNodes].some(n=>n.nodeType===3&&raw.test(n.data)))fail('math',name)
     if(e instanceof HTMLElement && e.clientWidth && e.scrollWidth>e.clientWidth+2 &&
        !(e.matches('.math-scroll')&&getComputedStyle(e).overflowX==='auto'))fail('overflow',name+' '+e.scrollWidth+'/'+e.clientWidth)
     if(p&&p.getClientRects().length&&r.width&&r.right>p.getBoundingClientRect().right+2&&
        getComputedStyle(p).display!=='inline' && getComputedStyle(e).position!=='fixed')fail('spill',name+' in '+p.className)
     if(e.matches('.outline button')){
       const label=e.querySelector('.item-title')||e
       if(r.height>66||label!==e&&label.scrollHeight>2*parseFloat(getComputedStyle(label).lineHeight)+2||
          /^\w+\d+$/.test(label.innerText.trim())||raw.test(label.innerText))fail('label',name)
     }
     if(e.matches('.drawing,.walk,.figure,.question,.choice,.concept')&&(!r.height||!r.width||!e.childElementCount))fail('empty',name)
     if(e.matches('svg.figure'))for(const t of e.querySelectorAll('text,foreignObject>div')){
       const b=t.getBoundingClientRect()
       if(b.left<r.left-2||b.right>r.right+2||b.top<r.top-2||b.bottom>r.bottom+2)fail('svg',t.textContent)
     }
   }
 }
 if(row){
   if(item===0)one('.generator details')?.removeAttribute('open')
   await click(row)
   if(all('.outline [aria-pressed=true]').length!==1||!row.matches('[aria-pressed=true]'))fail('active',row.innerText)
   const highlighted=rows.filter(b=>getComputedStyle(b).backgroundColor===getComputedStyle(row).backgroundColor)
   if(highlighted.length!==1)fail('active','visual highlight count '+highlighted.length)
   if(item===0){
     const titles=all('.outline .item-title').map(e=>e.innerText)
     if(new Set(titles).size!==titles.length)fail('label','duplicate')
   }
   if(item<rows.length-1){
     if(!one('.concept,.question'))fail('empty','missing card')
     if(learn&&!one('.walk .figure'))fail('walk','missing')
     if(one('.player')){
       const step=()=>one('.player span').innerText
       const start=step()
       for(const index of [0,0,2,1,2,3]){
         const before=one('.player button').innerText
         await click(all('.player button')[index])
         if(index===2&&step()===start||index===0&&one('.player button').innerText===before)fail('walk','controls')
         if(index===2)scan(one('.walk'))
         if(index===1&&step()!==start)fail('walk','back')
         if(index===3){
           while(!all('.player button')[2].disabled){
             const prev=step()
             await click(all('.player button')[2])
             scan(one('.walk'))
             if(step()===prev){fail('walk','stuck');break}
           }
           await click(all('.player button')[3])
         }
       }
       if(step()!==start)fail('walk','reset')
     }
     if(one('.question')){
       for(let i=0;i<3;i++)await click(one('.hintBtn'))
       if(all('.hint p').length!==3)fail('state','hints')
       const inputs=all('fieldset input')
       await click(inputs[0]);await click(inputs[1])
       if(inputs[0].checked!==(inputs[0].type==='checkbox')||!inputs[1].checked)fail('state','choices')
       scan(one('.question'))
       await click(one('footer .primary'))
       if(!one('.feedback .solution'))fail('state','check')
     }
   }else if(!one('.layout h2')?.innerText.includes('Checklist'))fail('state','keywords')
 }
 for(const d of all('.refs details'))d.open=true
 if(!row&&one('.generator details'))one('.generator details').open=true
 scan()
 return [...issues]
}"""


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def run(page, shots):
    errors = Counter()
    where = "load"
    def error(message):
        errors[message.split()[0]] += 1
        print(where, message, flush=True)

    page.on("pageerror", lambda e: error(f"exception {e}"))
    page.on("console", lambda m: error("console "+m.text) if m.type == "error" or
            (m.type == "warning" and "key" in m.text.lower()) else None)
    page.on("response", lambda r: error(f"http {r.status} {r.url}") if r.status >= 400 else None)
    page.on("requestfailed", lambda r: error("network "+r.url))
    page.on("dialog", lambda d: d.accept())
    loc = page.locator
    def scan(item=None, learn=False):
        for issue in page.evaluate(SCAN, dict(item=item, learn=learn)):
            error(issue)

    def copy():
        page.evaluate("navigator.clipboard.writeText('')")
        loc(".copy button").first.click()
        page.wait_for_function("async()=> (await navigator.clipboard.readText()).length>100")
        if week not in page.evaluate("navigator.clipboard.readText()"):
            error("clipboard wrong week")

    links = set()
    def downloads():
        anchors = loc("a[download]")
        if anchors.count()<4:
            error("downloads missing")
        for a in anchors.all():
            url = a.evaluate("a=>a.href")
            if url in links:
                continue
            links.add(url)
            response = page.request.get(url)
            if response.status != 200 or not response.body().startswith((b"%PDF", b"PK")):
                error("downloads "+url)

    def nav(i):
        loc("nav button").nth(i).click()

    page.add_style_tag(content=".outline button{transition:none!important}")
    weeks = json.loads((MODULE/"module.json").read_text())["lessons"]
    for path in weeks:
        week = Path(path).stem
        where = week
        nav(0)
        loc('[aria-label="Select lesson"]').select_option(week)
        page.get_by_text("Full Week", exact=True).click()
        scan()
        downloads()
        copy()
        loc(".backup").click()
        scan()
        loc('[aria-label="Close backup"]').click()
        for mode in [1,2]:
            nav(mode)
            if mode==1:
                copy()
            rows = loc(".outline button")
            rows.first.hover()
            labels = rows.all_inner_texts()
            lesson = json.loads((MODULE/path).read_text(encoding="utf8"))
            expected = sum(len(a["parts"]) for a in lesson["activities"]
                           if a["role"]==("worked" if mode==1 else "practice"))
            if len(labels)!=expected+1+(len(lesson["concepts"]) if mode==1 else 0):
                error("coverage missing sidebar rows")
            print(week, mode, len(labels), flush=True)
            for i, label in enumerate(labels):
                where = f"{week}/{mode}/{i+1}"
                scan(i, mode==1)
                if shots and args.width==1280 and ((week=="week_07" and ("T7.4-M3" in label or "W2 " in label))
                              or (i==0 and mode==1 and week in ("week_01","week_08"))):
                    if loc("footer .ghost").count():
                        loc("footer .ghost").click()
                    rows.nth(i).evaluate("e=>e.scrollIntoView({block:'center'})")
                    loc(".refs details").evaluate_all("ds=>ds.forEach(d=>d.open=false)")
                    page.evaluate("window.scrollTo(0,document.querySelector('.layout').offsetTop-70)")
                    page.screenshot(path=shots/f"{week}-{mode}-{i}.png")
        where = week+"/review"
        nav(3)
        scan()
        if loc(".question").count():
            loc(".layout > div > button").last.click()
        scan()
        where = week+"/exam"
        nav(4)
        scan()
        downloads()
        page.get_by_text("Start timed mock").click()
        if loc("a[download],.hintBtn,.solution").count():
            error("state live exam leak")
        if loc(".examnav [aria-pressed]").count()!=10:
            error("state mock length")
        for b in loc(".examnav [aria-pressed]").all():
            b.click()
            scan()
            loc("fieldset input").first.check()
        loc(".examnav button").last.click()
        page.wait_for_selector(".score")
        loc(".result,.result details").evaluate_all("ds=>ds.forEach(d=>d.open=true)")
        scan()
        page.get_by_text("New mock exam").click()
        if week==Path(weeks[-1]).stem:
            for b in loc(".papers button").all():
                b.click()
                downloads()
                scan()
    print("Downloads", len(links), "Errors", {k: errors[k] for k in
          sorted(set(errors) | {"overflow","spill","active","math","label","walk","svg","console","downloads","http"})})
    return int(bool(errors))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--width",type=int,default=1280)
    parser.add_argument("--shots", type=Path)
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1",0),partial(Handler,directory=str(APP/"dist"))) as server, sync_playwright() as pw:
        threading.Thread(target=server.serve_forever,daemon=True).start()
        browser = pw.chromium.launch()
        page = browser.new_page(permissions=["clipboard-read","clipboard-write"],viewport={"width":args.width,"height":900})
        page.goto(f"http://127.0.0.1:{server.server_port}")
        page.wait_for_selector("nav")
        status = run(page,args.shots)
        browser.close()
        server.shutdown()
        raise SystemExit(status)