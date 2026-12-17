from pathlib import Path
import functools, http.server, json, subprocess, sys, threading, tempfile
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parent
data = json.loads((root / 'integrated-v5.json').read_text(encoding='utf-8'))
html = root / 'integrated-v5.html'
key = 'python-yomu-r8-integrated-v5'
cases = 0
with tempfile.TemporaryDirectory() as td:
    for page in data['sections']:
        for e in page['examples']:
            p = subprocess.run([sys.executable, '-I', '-c', e['code']], cwd=td, capture_output=True, text=True, timeout=10)
            assert p.stdout == e['stdout'], (page['id'], p.stdout, e)
            if e.get('error'):
                assert p.returncode != 0 and e['error'] in p.stderr.splitlines()[-1], (page['id'], p.stderr)
            else:
                assert p.returncode == 0, (page['id'], p.stderr)
            cases += 1
print('Canonical Python examples passed:', cases, flush=True)

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args): pass
server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(root)))
thread = threading.Thread(target=server.serve_forever, daemon=True)
thread.start()
url = f'http://127.0.0.1:{server.server_port}/integrated-v5.html'
try:
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        print('Chromium:', browser.version, flush=True)
        for width in (360, 393, 768, 1280):
            context = browser.new_context(viewport={'width': width, 'height': 850})
            page = context.new_page()
            errors = []
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.goto(url)
            assert page.evaluate('data.sections.length') == len(data['sections'])
            assert page.evaluate('JSON.stringify(data)') == json.dumps(data, ensure_ascii=False, separators=(',', ':'))
            def go(id):
                if width <= 720 and page.locator('#toc').is_hidden():
                    page.locator('#menu').click()
                page.locator('#search').fill('')
                b = page.locator(f'[data-page="{id}"]')
                for d in b.locator('xpath=ancestor::details').all():
                    if not d.evaluate('(e)=>e.open'):
                        d.locator('summary').first.click()
                b.click()
                assert page.locator('#page h1').is_visible()
            # traverse all canonical examples and ensure visible exactly once
            for lesson in data['sections']:
                go(lesson['id'])
                assert page.locator('.example').count() == len(lesson['examples']), lesson['id']
                for i, e in enumerate(lesson['examples']):
                    x = page.locator(f'.example[data-example="{i}"]')
                    assert x.is_visible() and x.locator('pre').first.text_content() == e['code'], lesson['id']
                    if e.get('error'):
                        assert e['error'] in x.inner_text()
            go('a2')
            for _ in range(3): page.get_by_role('button', name='次の段階', exact=True).click()
            assert '代入前' in page.locator('figure').inner_text() and '右辺の結果: 8' in page.locator('figure').inner_text()
            detail = page.locator('#page details').first
            detail.locator('summary').click()
            before = page.locator('figure').inner_text()
            term = page.locator('#page .term').first
            term.click()
            assert page.locator('#ref-search').input_value() != ''
            page.locator('#ref-search').fill('不存在xyz')
            assert '一致する項目はありません' in page.locator('#aux').inner_text()
            page.locator('#back').click()
            assert detail.evaluate('(e)=>e.open') and before == page.locator('figure').inner_text()
            assert term.evaluate('(e)=>document.activeElement===e')
            for _ in range(3): page.get_by_role('button', name='次の段階', exact=True).click()
            assert '3\n8' in page.locator('figure pre').inner_text()
            go('b1')
            page.get_by_role('button', name='commit', exact=True).click()
            assert '記録する変更はありません' in page.locator('figure').inner_text()
            for name in ('120円に編集','add','150円に編集','commit'):
                page.get_by_role('button', name=name, exact=True).click()
            assert page.locator('figure td').all_inner_texts() == ['150','120','120']
            assert 'staged: 差分なし' in page.locator('figure').inner_text()
            go('A03-end')
            q = page.locator('[data-question="a-q1@v2"]')
            q.locator('button').nth(1).click()
            q.locator('button').nth(0).click()
            q2 = page.locator('[data-question="a-q2@v2"]')
            q2.get_by_role('button', name='解説だけを見る').click()
            q2.locator('button').nth(2).click()
            assert '初回自力 0/' in page.locator('#status').inner_text()
            assert '最新正答 2' in page.locator('#status').inner_text()
            r = page.evaluate('(k)=>JSON.parse(localStorage.getItem(k))', key)['records']
            assert r['a-q1@v2']['firstAttempt']['choice'] == 1
            assert r['a-q2@v2']['revealBeforeFirst'] and r['a-q2@v2']['firstAttempt']['choice'] == 2
            old = {'py-r6-candidate-v1-records':'{"answers":{"old":{"status":"correct"}}}', 'py-v8-records':'malformed old'}
            page.evaluate('(rows)=>Object.entries(rows).forEach(([k,v])=>localStorage.setItem(k,v))', old)
            page.locator('#history').click()
            for _ in range(2): page.get_by_role('button', name='このオリジンの旧記録を取り込む').click()
            assert '新規 0件' in page.locator('#aux').inner_text()
            assert page.evaluate('(ks)=>Object.fromEntries(ks.map(k=>[k,localStorage.getItem(k)]))', list(old)) == old
            assert len(page.evaluate('(k)=>JSON.parse(localStorage.getItem(k)).archive', key)) == 2
            page.locator('#back').click()
            page.reload()
            assert page.locator('[data-question="a-q1@v2"] button').first.get_attribute('aria-pressed') == 'true'
            assert '最新正答 2' in page.locator('#status').inner_text()
            if width <= 720:
                page.locator('#menu').click()
                assert page.locator('#main').evaluate('(e)=>e.inert')
                page.keyboard.press('Escape')
                assert page.locator('#toc').is_hidden()
            # independent part/chapter toggles persist on actual origin
            if width <= 720: page.locator('#menu').click()
            part = page.locator('details[data-node="II"]')
            if part.evaluate('(e)=>e.open'): part.locator('summary').first.click()
            page.wait_for_timeout(80)
            page.reload()
            assert not page.locator('details[data-node="II"]').evaluate('(e)=>e.open')
            if width <= 720: page.locator('#menu').click()
            page.locator('#search').fill('要求と応答')
            assert page.locator('[data-page="http"]').is_visible()
            page.locator('#search').fill('xyz不存在')
            assert '一致するページはありません' in page.locator('#tree').inner_text()
            if width <= 720: page.keyboard.press('Escape')
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            page.set_viewport_size({'width': 1000 if width <= 720 else 393, 'height':850})
            page.wait_for_timeout(80)
            assert not page.locator('#main').evaluate('(e)=>e.inert')
            # Simulated quota failure on an actual served origin: preserve last stored bytes.
            go_current = page.evaluate('current')
            oldbytes = page.evaluate('(k)=>localStorage.getItem(k)', key)
            page.evaluate("()=>{Storage.prototype.setItem=function(){throw new DOMException('quota','QuotaExceededError')}}")
            page.evaluate('save()')
            assert '保存不可' in page.locator('#status').inner_text()
            assert page.evaluate('(k)=>localStorage.getItem(k)', key) == oldbytes
            page.reload()
            page.evaluate('(k)=>localStorage.setItem(k,"{bad")', key)
            page.reload()
            assert '保存不可' in page.locator('#status').inner_text()
            assert page.evaluate('(k)=>localStorage.getItem(k)', key) == '{bad'
            assert not errors, errors
            print('PASS served browser, real localStorage, width', width, flush=True)
            context.close()
        browser.close()
finally:
    server.shutdown()
    server.server_close()
    thread.join()
