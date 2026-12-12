"""After building the app, exercise Week 1 in an isolated offline Chromium context."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import json, sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from functools import partial
from zipfile import ZipFile
root=Path(__file__).resolve().parents[1] / 'app/dist'
with sync_playwright() as pw:
    b=pw.chromium.launch()
    p=b.new_page(permissions=['clipboard-read','clipboard-write'])
    p.set_default_timeout(6000)
    errors=[]
    p.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None)
    p.on('pageerror',lambda err:errors.append(str(err)))
    p.on('dialog',lambda d:d.accept())
    if len(sys.argv)>1:
        url=sys.argv[1]
    else:
        server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=root))
        Thread(target=server.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{server.server_port}'
    p.goto(url)
    p.locator('.downloads').wait_for()
    def click(label):
        p.get_by_role('button',name=label,exact=True).first.click()
    def nav(name):
        p.locator('nav').get_by_text(name,exact=True).click()
    def body():
        return p.locator('body').inner_text()
    assert 'Demo' not in body()
    p.locator('select[aria-label="Select lesson"]').select_option('week_01')
    def downloads():
        links=p.locator('.downloads a')
        assert links.count()==4
        files={}
        for link in links.all():
            with p.expect_download() as event:
                link.click()
            dl=event.value
            file=dl.suggested_filename
            data=dl.path().read_bytes()
            assert data==(root.parents[1]/'exports/week_01'/file).read_bytes()
            assert data==(root.parent/'public/downloads/4ccs1fc1/week_01'/file).read_bytes()
            if file.endswith('.pdf'):
                assert data.startswith(b'%PDF')
                files[file]=data
            else:
                with ZipFile(dl.path()) as z:
                    assert len(files)==3 and set(files)==set(z.namelist())
                    assert all(z.read(n)==v for n,v in files.items())
    downloads()
    print('Verified all four downloads')
    assert '4CCS1FC1' in body()
    def copied(label):
        click(label)
        p.get_by_text('Copied!',exact=True).first.wait_for()
        return p.evaluate('navigator.clipboard.readText()').replace('\r\n','\n')
    prompt=copied('Copy Question-Generator Prompt')
    assert all(term in prompt for term in ['4CCS1FC1','Sets','Russell','[Not Exam Material]','Select ALL','Why'])
    p.locator('.generator summary').click()
    assert p.locator('.generator pre').text_content()==prompt
    p.locator('.generator summary').click()
    click('Open Quick Learn')
    assert 'Russell' not in body()
    click('Play')
    p.get_by_text('Step 2 / 3',exact=True).wait_for()
    click('Pause')
    click('Reset')
    click('Full Week')
    assert 'Russell' in body()
    for i in range(11):
        p.locator('aside button').nth(i).click()
        explanation=copied("Copy 'Explain Clearly' AI Prompt")
        assert 'Lecture_slides_week_1.pdf' in explanation and 'Slides ' in explanation
        if i>=9:
            assert p.locator('fieldset input').count()>=5
            p.locator('fieldset input').first.check()
            p.locator('.question footer .primary').click()
            assert p.locator('.option-key p').count()>=5
        first=p.locator('.walk p').inner_text()
        click('Play')
        click('Pause')
        click('Step forward')
        assert p.locator('.walk p').inner_text()!=first
        click('Step back')
        assert p.locator('.walk p').inner_text()==first
        while p.get_by_role('button',name='Step forward').is_enabled(): click('Step forward')
        click('Reset')
        assert p.locator('.walk p').inner_text()==first
    click('Exam Only')
    p.locator('aside button').last.click()
    p.locator('.choice input[type=checkbox]').first.check()
    assert p.locator('.backup svg').bounding_box()['width']>=28
    click('Backup Progress')
    with p.expect_download() as dl:click('Download Backup (.json)')
    assert dl.value.suggested_filename.startswith('revision-studio-backup-20')
    assert 'Last backed up' in body()
    data=dl.value.path().read_bytes()
    assert json.loads(data)['keywords']['week_01/listing']
    p.locator('input[type=file]').set_input_files(dict(name='backup.json',mimeType='application/json',buffer=data))
    p.get_by_text('Backup restored.',exact=False).wait_for()
    assert json.loads(data)['module']=='4CCS1FC1'
    click('Backup Progress')
    p.locator('.drop').evaluate('''(el, text) => {
      const dataTransfer=new DataTransfer()
      dataTransfer.items.add(new File([text],'progress.json',{type:'application/json'}))
      el.dispatchEvent(new DragEvent('drop',{dataTransfer,bubbles:true}))
    }''',data.decode())
    p.locator('dialog').wait_for(state='hidden')
    assert 'Backup restored.' in body()
    nav('Practice')
    p.locator('aside button').filter(has_text='T1.8 ·').click()
    assert 'Tutorial Exercise · Tutorial 1 · Q1.8' in body()
    assert copied('Copy Question-Generator Prompt')==prompt
    assert 'Select ALL that apply' in body()
    boxes=p.locator('fieldset input[type=checkbox]')
    assert boxes.count()==6
    for index in (0,1,3):boxes.nth(index).check()
    p.locator('.question footer .primary').click()
    assert '1 / 3 marks' in body() and 'Missed correct options · c' in body() and 'Wrongly selected · d' in body()
    p.locator('aside button').first.click()
    radios=p.locator('fieldset input[type=radio]')
    assert radios.count()==5 and 'Single Answer' in body()
    radios.first.check()
    radios.nth(2).check()
    assert not radios.first.is_checked()
    p.locator('.question footer .primary').click()
    assert p.locator('.ratings button').count()==4
    assert [s.split('·')[-1].strip() for s in p.locator('.ratings button').all_inner_texts()]==['10m','1d','3d','7d']
    p.locator('.ratings button').first.click()
    nav('Dashboard')
    assert 'Today' in body()
    p.evaluate("Date.now = ((t)=>()=>t+610000)(Date.now())")
    nav('Review')
    p.locator('.question').wait_for()
    assert 'T1.1a' in body()
    print('navigation, 11 walkthroughs, scope, keyword, backup, ratings, queue passed')
    nav('Mock Exam')
    assert '120 minutes' in body()
    downloads()
    for n in (1,2):
        click(f'Full-Module Mock Exam {n}')
        with p.expect_download() as event:p.locator('.papers a').click()
        assert event.value.path().read_bytes()==(root.parent/'public/downloads/4ccs1fc1/mocks'/f'mock_exam_{n}_Mock_Exam.pdf').read_bytes()
    click('Start timed mock')
    assert p.locator('.examnav button').count()==11
    click('10')
    p.reload()
    p.get_by_role('timer').wait_for()
    assert 'Q10 of 10' in body()
    p.locator('.examnav button').last.click()
    assert 'Complete every question' in body()
    for i in range(1,11):
        click(str(i))
        assert not p.locator('.hintBtn,.refs,.solution,.hint,.downloads,textarea,fieldset input[type=text]').count()
        if p.locator('.choice input[type=checkbox]').count():
            for inp in p.locator('.choice input[type=checkbox]').all():inp.check()
        else:p.locator('fieldset input[type=radio]').first.check()
        assert p.locator('fieldset input').count()>=5
    p.locator('.examnav button').last.click()
    assert 'Weak topics' in body() and p.locator('.result').count()==10
    p.locator('summary').filter(has_text='Q1 ·').first.click()
    assert 'step-by-step why' in body().lower() and p.locator('.result .refs').count()==10
    click('New mock exam')
    click('Start timed mock')
    p.evaluate("Date.now = ((t)=>()=>t+7201000)(Date.now())")
    p.get_by_text('Time’s up',exact=False).wait_for()
    assert p.locator('.score').inner_text().startswith('0 /')
    p.locator('.callout button').filter(has_text='Quick Learn').first.click()
    p.locator('.concept').wait_for()
    assert not errors,errors
    print('mock, reload, compulsory responses, submission, references and timeout passed')
    b.close()
