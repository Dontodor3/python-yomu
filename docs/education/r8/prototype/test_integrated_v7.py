from pathlib import Path
import functools, http.server, json, subprocess, sys, threading, tempfile
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent
data=json.loads((root/'integrated-v7.json').read_text(encoding='utf-8'))
old=json.loads((root/'integrated-v6.json').read_text(encoding='utf-8'))
def identity(e): return (e['code'],e['stdout'],e.get('error'),e.get('stdin'))
prior={identity(e) for s in old['sections'] for e in s['examples']}
fresh=reused=0
with tempfile.TemporaryDirectory() as td:
    for s in data['sections']:
        for e in s['examples']:
            if identity(e) in prior:
                reused+=1
                continue
            p=subprocess.run([sys.executable,'-I','-c',e['code']],cwd=td,input=e.get('stdin',''),capture_output=True,text=True,timeout=10)
            assert p.stdout==e['stdout'],(s['id'],e,p.stdout,p.stderr)
            assert (p.returncode!=0 and e['error'] in p.stderr.splitlines()[-1]) if e.get('error') else p.returncode==0,(s['id'],e,p.stderr)
            fresh+=1
print('Python changed/new',fresh,'unchanged evidence reused',reused,flush=True)
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)))
t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
url=f'http://127.0.0.1:{server.server_port}/integrated-v7.html'
key='python-yomu-r8-integrated-v7'
try:
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        print('Chromium',browser.version,flush=True)
        for width in (360,393,768,1280):
            ctx=browser.new_context(viewport={'width':width,'height':850})
            page=ctx.new_page();errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url)
            assert page.evaluate('JSON.stringify(data)')==json.dumps(data,ensure_ascii=False,separators=(',',':'))
            def go(id):
                page.evaluate('(id)=>go(id)',id)
                assert page.locator('#page h1').is_visible()
            for s in data['sections']:
                go(s['id'])
                blocks=page.locator('#page [data-block]')
                assert blocks.count()==len(s['examples'])+len(s['records']),s['id']
                assert len(set(blocks.evaluate_all('(es)=>es.map(e=>e.dataset.block)')))==blocks.count()
                assert page.locator('#page pre:not(.example-code):not(.example-input):not(.example-stdout):not(.example-error):not(.record-text):not(figure pre)').count()==0,s['id']
                for e in s['examples']:
                    x=page.locator(f'[data-block="{e["id"]}"]')
                    assert x.locator('.example-code').text_content()==e['code']
                    assert x.locator('.example-stdout').text_content()==(e['stdout'] or '（出力なし）')
                    if e.get('error'): assert x.locator('.example-error').text_content()==e['error']
                    if 'stdin' in e: assert x.locator('.example-input').text_content()==e['stdin']
                    else: assert x.locator('.example-input').count()==0
                for e in s['records']:
                    x=page.locator(f'[data-block="{e["id"]}"]')
                    assert x.locator('.record-text').text_content()==e['text'] and x.get_attribute('data-kind')==e['kind']
                found=page.locator('#page [data-concept]')
                assert set(found.evaluate_all('(es)=>es.map(e=>e.dataset.concept)'))==set(s['inlineTermIds'])
                assert page.locator('#page h1 [data-concept],#page h2 [data-concept],#page h3 [data-concept]').count()==0
                for x in found.all():
                    id=x.get_attribute('data-concept')
                    assert x.text_content()==data['concepts'][id]['label']
            # New chapter pages and ordered examples.
            for id in ('a3','mini','input-convert'):
                go(id)
                expected=[e['id'] for e in next(s for s in data['sections'] if s['id']==id)['examples']]
                assert page.locator('#page .example[data-example]').evaluate_all('(es)=>es.map(e=>e.dataset.block)')==expected
            go('functions')
            assert page.locator('figure').is_visible()
            go('A04-end')
            assert page.locator('[data-question="fn-input@v4"]').is_visible()
            assert '任意・飛ばしてよい' in page.locator('#page').inner_text()
            go('a1')
            term=page.locator('#page .term').filter(has_text='文').all()
            exact=[x for x in term if x.text_content()=='文'][0]
            assert 'は文法に' in exact.evaluate('(e)=>e.nextSibling.textContent')
            go('b2')
            assert page.locator('#page [data-concept]').filter(has_text='GitHub').count()==1
            go('http')
            assert page.locator('#page [data-concept]').filter(has_text='HTTP').count()==1
            go('a2')
            for _ in range(3):page.get_by_role('button',name='次の段階',exact=True).click()
            assert '代入前' in page.locator('figure').inner_text()
            detail=page.locator('#page details').first;detail.locator('summary').click()
            prev=page.locator('figure').inner_text();term=page.locator('#page .term').first
            term.click();page.locator('#back').click()
            assert detail.evaluate('(e)=>e.open') and prev==page.locator('figure').inner_text() and term.evaluate('(e)=>document.activeElement===e')
            go('conditions')
            assert page.locator('figure svg').is_visible()
            page.get_by_role('button',name='在庫0 / 5を切替').click()
            assert '省略' in page.locator('figure').inner_text() and '5を表示' in page.locator('figure').inner_text()
            go('arith-box');page.get_by_role('button',name='23個',exact=True).click()
            assert '満杯 4箱、余り 3個' in page.locator('figure').inner_text()
            go('A03-end')
            q=page.locator('[data-question="a-q1@v4"]')
            q.locator('button').nth(1).click();q.locator('button').nth(0).click()
            q2=page.locator('[data-question="a-q2@v4"]');q2.get_by_role('button',name='解説だけを見る').click();q2.locator('button').nth(2).click()
            q.get_by_role('button',name='解説だけを見る').click()
            store=page.evaluate('(k)=>JSON.parse(localStorage.getItem(k))',key)
            assert store['schema']=='r8-record-v4'
            assert store['records']['a-q1@v4']['firstAttempt']['choice']==1 and not store['records']['a-q1@v4']['revealBeforeFirst']
            assert store['records']['a-q2@v4']['revealBeforeFirst']
            assert '解説のみ操作 2' in page.locator('#status').inner_text()
            before=page.locator('#status').inner_text()
            page.reload();assert page.locator('#status').inner_text()==before
            # New sibling toggles and actual keyboard activation of chapter navigation
            if width<=720:page.locator('#menu').click()
            a=page.locator('details[data-node="A01"]');b=page.locator('details[data-node="A02"]')
            if not b.evaluate('(e)=>e.open'):b.locator('summary').first.click()
            if a.evaluate('(e)=>e.open'):a.locator('summary').first.click()
            page.wait_for_timeout(100);page.reload()
            assert not a.evaluate('(e)=>e.open') and b.evaluate('(e)=>e.open')
            if width<=720:page.locator('#menu').click()
            target=page.locator('[data-page="value-type"]');target.focus();page.keyboard.press('Enter')
            assert page.locator('#page h1').inner_text()=='値と型を区別する'
            assert page.locator('#page h1').evaluate('(e)=>document.activeElement===e')
            # New record schema rejects falsy and contradictory states.
            assert page.evaluate("""()=>{const k='a-q1@v4',r={version:4,firstAction:'answer',firstAttempt:{choice:0},latestAttempt:{choice:0},revealed:false,revealBeforeFirst:false};return validRecord(k,r)&&![false,0,'',undefined].some(x=>validRecord(k,{...r,firstAttempt:x}))&&!validRecord(k,{...r,revealBeforeFirst:true})&&!validRecord(k,{...r,version:3})}""")
            oldkey='python-yomu-r8-integrated-v6'
            page.evaluate('(k)=>localStorage.setItem(k,"old bytes")',oldkey)
            page.locator('#history').click()
            page.get_by_role('button',name='このオリジンの旧記録を取り込む').click()
            page.get_by_role('button',name='このオリジンの旧記録を取り込む').click()
            assert '新規 0件' in page.locator('#aux').inner_text()
            assert page.evaluate('(k)=>JSON.parse(localStorage.getItem(k)).archive.some(a=>a.key==="python-yomu-r8-integrated-v6"&&a.raw==="old bytes")',key)
            priorbytes=page.evaluate('(k)=>localStorage.getItem(k)',key)
            page.evaluate("()=>{Storage.prototype.setItem=function(){throw new DOMException('quota','QuotaExceededError')}}")
            page.locator('textarea').fill(json.dumps([{'key':oldkey,'raw':'new bytes'}]))
            page.get_by_role('button',name='JSONから取り込む').click()
            assert '保存できません' in page.locator('#aux').inner_text()
            assert page.evaluate('(k)=>localStorage.getItem(k)',key)==priorbytes
            assert page.evaluate('(k)=>localStorage.getItem(k)',oldkey)=='old bytes'
            assert not errors,errors
            print('PASS served v7 chapter regression width',width,flush=True)
            ctx.close()
        browser.close()
finally:
    server.shutdown();server.server_close();t.join()
