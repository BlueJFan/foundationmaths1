"""Run after build. Test an isolated development server and the built package."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread
from functools import partial
from zipfile import ZipFile
import subprocess,sys,json,re,atexit
root=Path('app')
w=sys.argv[1]
mod=root/'src/modules/4ccs1fc1'
read=lambda path: json.loads(path.read_text(encoding='utf8'))
lessons={l['id']:l for path in read(mod/'module.json')['lessons'] for l in [read(mod/path)]}
l=lessons[w]
parts={name+'/'+p['id']:p for name,lesson in lessons.items() for a in lesson['activities'] for p in a['parts']}
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=root/'dist'))
Thread(target=server.serve_forever,daemon=True).start()
dev=subprocess.Popen(['node','--input-type=module','-e',"""import {createServer} from 'vite'
let s=await createServer({server:{host:'127.0.0.1',port:0},logLevel:'error'})
await s.listen()
console.log(s.resolvedUrls.local[0])
process.stdin.on('end',async()=>{await s.close();process.exit()}).resume()"""],cwd=root,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
atexit.register(dev.stdin.close)
def test(b,url):
    print(url,flush=True)
    p=b.new_page(permissions=['clipboard-read','clipboard-write'])
    p.set_default_timeout(6500)
    errors=[];confirms=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.on('console',lambda e:errors.append(e.text) if e.type=='error' else None)
    p.on('dialog',lambda d:(confirms.append(d.message),d.accept()))
    def click(label):p.get_by_role('button',name=label,exact=True).first.click()
    def nav(name):p.locator('nav').get_by_text(name,exact=True).click()
    def body():return p.locator('body').inner_text()
    def download(locator):
        with p.expect_download() as ev:locator.click()
        d=ev.value
        return d.suggested_filename,d.path()
    def downloads():
        links=p.locator('.downloads a')
        assert links.count()==4
        for link in links.all():
            name,path=download(link)
            assert path.read_bytes()==Path('exports/4ccs1fc1',w,name).read_bytes()
            if name.endswith('zip'):
                with ZipFile(path) as z:
                    assert len(z.namelist())==3 and all(n.endswith('.pdf') and z.read(n)==Path('exports',w,n).read_bytes() for n in z.namelist())
    def copy(label):
        click(label);p.get_by_text('Copied!',exact=True).first.wait_for()
        return p.evaluate('navigator.clipboard.readText()').replace('\r\n','\n')
    p.goto(url)
    p.locator('select[aria-label="Select lesson"]').select_option(w)
    downloads()
    prompt=copy('Copy Question-Generator Prompt')
    p.locator('.generator summary').click()
    assert p.locator('.generator pre').text_content()==prompt and all(x in prompt for x in [w,l['title'],*l['keywords'],'Select ALL','Why'])
    click('Open Quick Learn')
    assert '[Not Exam Material]' not in body()
    click('Full Week')
    learn=l['concepts']+[a for a in l['activities'] if a['role']=='worked']
    assert p.locator('aside button').count()==len(learn)+1
    for i,c in enumerate(learn):
        p.locator('aside button').nth(i).click()
        if i==0:assert 'Slides ' in copy("Copy 'Explain Clearly' AI Prompt")
        if 'parts' in c:
            assert not p.locator('.walk').count()
            p.locator('fieldset input').first.check()
            p.locator('.question footer .primary').click()
            assert p.locator('.option-key p').count()>=5
        first=p.locator('.walk p').inner_text()
        click('Play')
        if not i:p.get_by_text('Step 2 / 3',exact=True).wait_for()
        click('Pause');click('Reset');click('Step forward')
        assert p.locator('.walk p').inner_text()!=first
        click('Step back')
        assert p.locator('.walk p').inner_text()==first
        while p.get_by_role('button',name='Step forward').is_enabled():click('Step forward')
        click('Reset')
        assert p.locator('.walk p').inner_text()==first
    click('Exam Only')
    p.locator('aside button').last.click()
    p.locator('.choice input').first.check()
    click('Backup Progress')
    name,path=download(p.get_by_role('button',name='Download Backup (.json)'))
    assert name.startswith('revision-studio-backup-20') and read(path)['module']=='4CCS1FC1' and read(path)['keywords'][w+'/'+learn[0]['id']]
    p.locator('input[type=file]').set_input_files(dict(name='backup.json',mimeType='application/json',buffer=path.read_bytes()))
    p.get_by_text('Backup restored.',exact=False).wait_for()
    assert confirms
    nav('Practice')
    assert '[Not Exam Material]' not in body()
    click('Full Week')
    for a in l['activities']:
        if a['role']=='worked':continue
        part=a['parts'][0]
        p.locator('aside button').filter(has_text=re.compile('^\\d*'+re.escape(part['id'])+'(?= ?|\\d+m$)')).first.evaluate("b=>b.click()")
        badge=p.locator('.question .origin').inner_text()
        assert part['originLabel'] in badge and ('[Not Exam Material]' in p.locator('.question').inner_text())==(part['scope']=='not-exam')
        if part['origin']=='official':assert 'Q'+part['sourceRefs'][0]['question'] in badge
        assert p.locator('fieldset input').count()==len(part['response']['choices']) and not p.locator('.katex-error').count()
    click('Exam Only')
    p.locator('aside button').first.click()
    ref=p.locator('.question .meta').inner_text()
    p.locator('fieldset input').first.check()
    p.locator('.question footer .primary').click()
    assert [s.split('·')[-1].strip() for s in p.locator('.ratings button').all_inner_texts()]==['10m','1d','3d','7d']
    p.locator('.ratings button').first.click()
    nav('Dashboard')
    assert 'Today' in body()
    p.evaluate("Date.now = ((t)=>()=>t+610000)(Date.now())")
    nav('Review');p.locator('.question').wait_for()
    nav('Mock Exam');downloads()
    for name in ['mock_exam_1','mock_exam_2',w]:
        info=read(mod/'papers'/(name+'.json'))
        click(info['title'])
        coverage=p.locator('.papers p').inner_text()
        assert all(lessons[x.split('/')[0]]['title'] in coverage for x in info['ids'])
        file,path=download(p.locator('.papers a'))
        assert path.read_bytes()==(root/'public/downloads/4ccs1fc1'/('mocks' if name!=w else w)/file).read_bytes()
    click('Start timed mock')
    assert p.locator('.examnav button').count()==11
    click('10');p.reload();p.get_by_role('timer').wait_for()
    assert 'Q10 of 10' in body()
    p.locator('.examnav button').last.click()
    assert 'Complete every question' in body()
    for i,id in enumerate(info['ids'],1):
        click(str(i))
        assert not p.locator('.hintBtn,.refs,.solution,.hint,.downloads,textarea').count()
        part=parts[id]
        if '$' not in part['prompt']:assert p.locator('.prompt').text_content()==part['prompt']
        choices=part['response']['choices']
        p.locator('fieldset input').nth(next(j for j,x in enumerate(choices) if x['marks']<0)).check()
    p.locator('.examnav button').last.click()
    assert 'Weak topics' in body() and p.locator('.result').count()==10 and p.locator('.score').inner_text().startswith('0 /')
    p.locator('.result summary').first.click()
    assert 'step-by-step why' in body().lower() and p.locator('.result .refs').count()==10
    click('New mock exam');click('Start timed mock')
    p.evaluate("Date.now = ((t)=>()=>t+7201000)(Date.now())")
    p.get_by_text('Time’s up',exact=False).wait_for()
    assert p.locator('.score').inner_text().startswith('0 /')
    p.locator('.callout button').filter(has_text='Quick Learn').first.click()
    p.locator('.concept').wait_for()
    assert not errors,errors[:2]
    p.close();print('pass',w,flush=True)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    test(b,dev.stdout.readline().strip())
    test(b,'http://127.0.0.1:'+str(server.server_port))
    b.close()
dev.stdin.close()
dev.wait(timeout=6)
