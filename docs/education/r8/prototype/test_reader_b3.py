from pathlib import Path
import functools, http.server, json, subprocess, sys, threading, tempfile
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent
data=json.loads((root/'integrated-v7-headings.json').read_text())
old=json.loads((root/'integrated-v7.json').read_text())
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
            assert p.stdout==e['stdout'],(e,p.stdout,p.stderr)
            assert (p.returncode!=0 and e['error'] in p.stderr.splitlines()[-1]) if e.get('error') else p.returncode==0,(e,p.stderr)
            fresh+=1
print('Python changed/new',fresh,'exact frozen tuples reused',reused,flush=True)
# Exact changed assessment snippets and optional reference claims.
for code,stdin,out,error in [
('print(68)\nprint("68")','','68\n68\n',None),
('print("A") + print("B")','','A\nB\n','TypeError'),
('print(2 ** 2 ** 3)\nprint((2 ** 2) ** 3)','','256\n64\n',None),
('print("2 + 3")\nprint(2 + 3)','','2 + 3\n5\n',None),
('amount = 6 + 2 # 足し算\nprint("#") # 記号を表示','','#\n',None),
('n = int(input())\nprint(60 / n)','xyz\n','','ValueError'),
('n = int(input())\nprint(60 / n)','0\n','','ZeroDivisionError'),
('n = int(input())\nprint(60 / n)','-3\n','-20.0\n',None),
('print(17 % -5)\nprint(17.0 // 5)\nprint(-2 ** 2)\nprint((-2) ** 2)\nprint(2 ** -2)','','-3\n3.0\n-4\n4\n0.25\n',None),
('x = 5\ndel x\nprint(x)','','','NameError')]:
    p=subprocess.run([sys.executable,'-I','-c',code],input=stdin,capture_output=True,text=True,timeout=10)
    assert p.stdout==out,(code,p.stdout,p.stderr)
    assert (p.returncode!=0 and error in p.stderr.splitlines()[-1]) if error else p.returncode==0,(code,p.stderr)
print('PASS changed assessment and optional reference cases 10',flush=True)

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)))
t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
url=f'http://127.0.0.1:{server.server_port}/integrated-v7-headings.html'
key='python-yomu-r8-integrated-v7-reader-b3'
oldkeys=['python-yomu-r8-integrated-v7','python-yomu-r8-integrated-v7-reader-b2']
sections={s['id']:s for s in data['sections']}
chapters={c['id']:c for c in data['chapters']}
allq={q[0]:q for c in data['chapters'] for q in c['questions']}
assert set(allq)==set(data['reviewLinks'])
assert all(v and all(p in sections for p in v) for v in data['reviewLinks'].values())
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
            for id in ('I','II'):
                go('part-'+id)
                assert page.locator('#page h1').inner_text().startswith('第')
            for s in data['sections']:
                go(s['id'])
                assert page.locator('#page h1').inner_text()==s['displayTitle']
                blocks=page.locator('#page [data-block]')
                assert blocks.count()==len(s['examples'])+len(s['records']),s['id']
                for e in s['examples']:
                    x=page.locator(f'[data-block="{e["id"]}"]')
                    assert x.locator('.example-code').text_content()==e['code']
                    assert x.locator('.example-stdout').text_content()==(e['stdout'] or '（出力なし）')
                    if 'stdin' in e: assert x.locator('.example-input').text_content()==e['stdin']
                    if e.get('error'): assert x.locator('.example-error').text_content()==e['error']
                assert set(page.locator('#page [data-concept]').evaluate_all('(es)=>es.map(e=>e.dataset.concept)'))==set(s['inlineTermIds'])
            # Validate every recovery link and explanation in the actual DOM on one viewport.
            if width==393:
                count=0
                for c in data['chapters']:
                    go(c['id']+'-end')
                    for q in c['questions']:
                        card=page.locator(f'[data-question="{q[0]}@v{data.get('questionVersions',{}).get(q[0],6)}"]')
                        ans=card.locator('.answer')
                        assert not ans.is_visible()
                        card.get_by_role('button',name='解説だけを見る').click()
                        assert ans.is_visible() and q[4][q[5]] in ans.inner_text() and q[6] in ans.inner_text()
                        links=ans.get_by_role('button')
                        assert links.count()==len(data['reviewLinks'][q[0]])
                        for i,sid in enumerate(data['reviewLinks'][q[0]]):
                            assert sections[sid]['displayTitle'] in links.nth(i).inner_text()
                        count+=links.count()
                assert count==sum(map(len,data['reviewLinks'].values()))
                print('All question recovery links and revealed explanations',len(allq),count,flush=True)
                # Clear test-only new state so actual attempt checks below are independent.
                page.evaluate('(k)=>localStorage.removeItem(k)',key)
                page.reload()
            # Check all incorrect-choice explanations on a fresh test context at 393px.
            if width==393:
                for c in data['chapters']:
                    go(c['id']+'-end')
                    for q in c['questions']:
                        card=page.locator(f'[data-question="{q[0]}@v{data.get('questionVersions',{}).get(q[0],6)}"]')
                        for i in range(len(q[4])):
                            if i==q[5]: continue
                            card.locator('button').nth(i).click()
                            assert data['optionFeedback'][q[0]][i] in card.locator('.answer').inner_text(), (q[0],i)
                print('All incorrect choices display targeted feedback',sum(len(q[4])-1 for q in allq.values()),flush=True)
                page.evaluate('(k)=>localStorage.removeItem(k)',key)
                page.reload()
            go('A03-end')
            card=page.locator('[data-question="a-q8@v6"]')
            assert not card.locator('.answer').is_visible()
            card.locator('button').nth(1).click()
            before=page.evaluate('(k)=>JSON.parse(localStorage.getItem(k)).records',key)
            card.locator('.answer button').first.click()
            assert page.locator('#page h1').inner_text()==sections['a2']['displayTitle']
            page.get_by_role('button',name='章末問題に戻る',exact=True).click()
            assert card.locator('.answer').is_visible()
            assert page.evaluate('(k)=>JSON.parse(localStorage.getItem(k)).records',key)==before
            assert card.locator('button').first.evaluate('(e)=>document.activeElement===e')
            page.reload()
            assert card.locator('.answer').is_visible()
            assert page.evaluate('(k)=>JSON.parse(localStorage.getItem(k)).records',key)==before
            assert page.evaluate('(k)=>JSON.parse(localStorage.getItem(k)).schema',key)=='r8-record-v6'
            assert before['a-q8@v6']['version']==6
            # Old changed-question records remain intact but never count for the new item.
            legacy={'version':6,'firstAction':'answer','firstAttempt':{'choice':1},'latestAttempt':{'choice':1},'revealed':False,'revealBeforeFirst':False}
            page.evaluate('([k,r])=>{let x=JSON.parse(localStorage.getItem(k));x.records["val-id@v6"]=r;x.records["entry-output@v6"]=r;localStorage.setItem(k,JSON.stringify(x))}',[key,legacy])
            page.reload()
            go('A02-end')
            changed=page.locator('[data-question="val-id@v7"]')
            assert not changed.locator('.answer').is_visible()
            assert '初回自力 0/' in page.locator('#status').inner_text()
            changed.locator('button').nth(1).click()
            go('A01-end')
            assert page.locator('[data-question="entry-output@v6"] .answer').is_visible()
            before=page.evaluate('(k)=>JSON.parse(localStorage.getItem(k)).records',key)
            assert before['val-id@v6']==legacy and before['entry-output@v6']==legacy
            assert before['val-id@v7']['version']==7
            page.reload()
            assert page.evaluate('(k)=>JSON.parse(localStorage.getItem(k)).records',key)==before
            go('precedence')
            assert '表' in page.locator('figure figcaption').inner_text()
            assert '枝' not in page.locator('figure figcaption').inner_text()
            for oldkey in oldkeys:
                page.evaluate('k=>localStorage.setItem(k,"old bytes "+k)',oldkey)
            page.locator('#history').click()
            page.get_by_role('button',name='このオリジンの旧記録を取り込む').click()
            page.get_by_role('button',name='このオリジンの旧記録を取り込む').click()
            assert '新規 0件' in page.locator('#aux').inner_text()
            saved=page.evaluate('(k)=>JSON.parse(localStorage.getItem(k))',key)
            for oldkey in oldkeys:
                assert any(a['key']==oldkey and a['raw']=='old bytes '+oldkey for a in saved['archive'])
                assert page.evaluate('k=>localStorage.getItem(k)',oldkey)=='old bytes '+oldkey
            assert saved['records']==before
            priorbytes=page.evaluate('(k)=>localStorage.getItem(k)',key)
            page.evaluate("()=>{Storage.prototype.setItem=function(){throw new DOMException('quota','QuotaExceededError')}}")
            page.locator('textarea').fill(json.dumps([{'key':oldkeys[0],'raw':'new bytes'}]))
            page.get_by_role('button',name='JSONから取り込む').click()
            assert '保存できません' in page.locator('#aux').inner_text()
            assert page.evaluate('(k)=>localStorage.getItem(k)',key)==priorbytes
            assert not errors,errors
            print('PASS reader recovery/record regression width',width,flush=True)
            ctx.close()
        browser.close()
finally:
    server.shutdown();server.server_close();t.join()
