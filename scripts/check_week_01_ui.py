"""After building the app, exercise Week 1 in an isolated offline Chromium context."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import json, mimetypes
root=Path(__file__).resolve().parents[1] / 'app/dist'
with sync_playwright() as pw:
    b=pw.chromium.launch()
    p=b.new_page()
    p.set_default_timeout(6000)
    errors=[]
    p.on('pageerror',lambda err:errors.append(str(err)))
    p.on('dialog',lambda d:d.accept())
    def serve(route):
        file=root/(route.request.url.split('studio.test/')[1] or 'index.html')
        route.fulfill(path=file,content_type='application/javascript' if file.suffix=='.js' else mimetypes.guess_type(file)[0])
    p.route('http://studio.test/**',serve)
    p.goto('http://studio.test/')
    def click(label):
        p.get_by_role('button',name=label,exact=True).first.click()
    def nav(name):
        p.locator('nav').get_by_text(name,exact=True).click()
    def body():
        return p.locator('body').inner_text()
    assert p.locator('select option').count()==1 and 'Demo' not in body()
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
    for _ in range(2):click('Reveal step')
    assert 'Worked solution' in body()
    click('Exam Only')
    p.locator('aside button').last.click()
    p.locator('.choice input[type=checkbox]').first.check()
    click('Backup and restore')
    with p.expect_download() as dl:click('Export Backup JSON')
    data=dl.value.path().read_bytes()
    assert json.loads(data)['keywords']['week_01/listing']
    p.locator('input[type=file]').set_input_files(dict(name='backup.json',mimeType='application/json',buffer=data))
    p.get_by_text('Backup restored.').wait_for()
    nav('Practice')
    p.locator('.choice input[type=checkbox]').first.check()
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
    click('Start timed mock')
    assert p.locator('.examnav button').count()==11
    click('10')
    p.reload()
    assert 'Q10 of 10' in body()
    p.locator('.examnav button').last.click()
    assert 'Complete every question' in body()
    for i in range(1,11):
        click(str(i))
        assert not p.locator('.hintBtn,.refs,.solution,.hint').count()
        if p.locator('.choice input[type=checkbox]').count():
            for inp in p.locator('.choice input[type=checkbox]').all():inp.check()
        else:p.locator('fieldset input').fill('wrong')
    p.locator('.examnav button').last.click()
    assert 'Weak topics' in body() and p.locator('.result').count()==10
    p.locator('summary').filter(has_text='Q1 ·').first.click()
    assert 'step-by-step why' in body().lower() and p.locator('.result .refs').count()==10
    click('New mock exam')
    click('Start timed mock')
    p.evaluate("Date.now = ((t)=>()=>t+7201000)(Date.now())")
    p.get_by_text('Time’s up',exact=False).wait_for()
    assert p.locator('.score').inner_text().startswith('0 /')
    assert not errors,errors
    print('mock, reload, compulsory responses, submission, references and timeout passed')
    b.close()
