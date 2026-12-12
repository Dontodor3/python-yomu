"""Run the real application and Pyodide; no simulated Python results."""
import argparse
import functools
import http.server
import json
import os
import subprocess
import sys
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--url')
args = parser.parse_args()
server = None
if not args.url:
    subprocess.run([sys.executable,str(ROOT/'scripts/build.py')],check=True)
    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args): pass
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(QuietHandler, directory=str(ROOT/'site')))
    threading.Thread(target=server.serve_forever, daemon=True).start()
url = args.url or f'http://127.0.0.1:{server.server_port}/'
baseline = json.loads((ROOT/'baseline.json').read_text(encoding='utf-8'))
expected_examples = json.loads((ROOT/'tests/expected_examples.json').read_text(encoding='utf-8'))
results = {'url': url, 'widths': {}, 'examples': [], 'errors': []}
out = ROOT/'test-results'
out.mkdir(exist_ok=True)
try:
    with sync_playwright() as p:
        browser = p.chromium.launch(**({'channel': 'chrome'} if os.name == 'nt' else {}))
        context = browser.new_context(accept_downloads=True)
        page = context.new_page()
        page.on('pageerror', lambda e: results['errors'].append(str(e)))
        page.goto(url)
        expect(page.locator('#lesson h1')).to_be_visible()
        ds = page.evaluate('''() => ({lessons:JSON.parse(document.querySelector('#data').textContent), terms:JSON.parse(document.querySelector('#term-data').textContent), examples:JSON.parse(document.querySelector('#runner-data').textContent)})''')
        lessons, terms, examples = ds['lessons'], ds['terms'], ds['examples']
        catalog = json.loads((ROOT/'src/catalog.json').read_text(encoding='utf-8'))
        assert [l['id'] for l in lessons] == catalog['lessons']
        assert [l['id'] for l in lessons if l['id'] in baseline['lesson_ids']] == baseline['lesson_ids']
        assert len([l for l in lessons if l['id'].startswith('4.')])==10
        assert len(lessons) == 113 and sum(l['track']=='python' for l in lessons)==96
        assert len([l for l in lessons if l['id'].startswith('8.')])==12
        assert len([l for l in lessons if l['id'].startswith('6.')])==11
        assert len([l for l in lessons if l['id'].startswith('7.')])==10
        assert len([l for l in lessons if l['id'].startswith('5.')])==9
        assert sum(l['track']=='math' for l in lessons)==17
        assert set(terms) >= set(baseline['term_ids']) and len(terms)==263 and set(terms)==set(catalog['terms'])
        assert sum(map(len,examples.values()))==299
        assert set(expected_examples)==set(examples)
        assert all(len(expected_examples[k])==len(v) for k,v in examples.items())
        # Guard the specific regression in the explanation of input and output.
        input_lesson = next(l for l in lessons if l['id']=='1.2')
        assert '入力と出力は数の性質ではなく' not in input_lesson['body']
        assert '家計簿アプリ' not in input_lesson['body']
        assert '1.2-transcription' in input_lesson['body']
        assert '会議の発言を文章として記録する' in input_lesson['body']
        assert '音声ファイル' in input_lesson['body']
        assert '（input）' in input_lesson['body'] and '（output）' in input_lesson['body']
        assert page.locator('meta[name="robots"]').get_attribute('content').startswith('noindex')
        assert context.request.get(url.rstrip('/')+'/robots.txt').ok
        version_response = context.request.get(url.rstrip('/')+'/version.json')
        assert version_response.ok
        assert version_response.json() == json.loads((ROOT/'site/version.json').read_text(encoding='utf-8'))
        results['published_version'] = version_response.json()
        results['counts'] = {'lessons':113,'python':96,'math':17,'terms':263,'examples':299}
        # Repeated terms, longest match, protection of source and answer state.
        page.evaluate("go(1)")
        page.evaluate('''() => {
            const fixture=document.createElement('div');fixture.id='term-fixture';
            fixture.innerHTML='<p>入力と出力。入力したデータを処理する。入力と出力。</p><p>文章、文字、型変換、型、式文、式。</p><p><code>print</code></p><pre><code>print("入力")</code></pre>';
            document.querySelector('#lesson').append(fixture);
        }''')
        expect(page.locator('#term-fixture button[data-term="input"]')).to_have_count(3)
        expect(page.locator('#term-fixture button[data-term="output"]')).to_have_count(2)
        expect(page.locator('#term-fixture button[data-term="conversion"]')).to_have_count(1)
        expect(page.locator('#term-fixture button[data-term="expression_statement"]')).to_have_count(1)
        assert page.locator('#term-fixture pre').text_content()=='print("入力")'
        assert page.locator('#term-fixture pre button').count()==0
        assert page.locator('#term-fixture button[data-term="statement"]').count()==0
        page.locator('#term-fixture button[data-term="input"]').last.click()
        expect(page.locator('#dict-body h2')).to_have_text(terms['input']['name'])
        page.locator('#dict-close').click()
        # Candidate generation and context-specific filtering are independent.
        page.evaluate("""() => {
            const f=document.createElement('div');f.id='context-fixture';
            f.innerHTML='<p id="ordinary">手入力、未入力、入力欄、名前入力欄、例外の名前、コードを入力。</p><p id="technical">入力と出力。入力したデータを処理する。名前に整数を束縛する。</p><p id="override">入力と<span data-no-term>入力</span>。手<button type="button" class="term" data-term="input">入力</button>。</p><p id="split">手<code>入力</code>。</p>';
            document.querySelector('#lesson').append(f);
        }""")
        expect(page.locator('#technical button[data-term="input"]')).to_have_count(2)
        expect(page.locator('#technical button[data-term="output"]')).to_have_count(1)
        expect(page.locator('#technical button[data-term="name"]')).to_have_count(1)
        assert page.locator('#ordinary button[data-term="input"],#ordinary button[data-term="name"]').count()==0
        expect(page.locator('#override button[data-term="input"]')).to_have_count(2)
        assert page.locator('#override [data-no-term] button').count()==0
        assert page.locator('#split button[data-term="input"]').count()==0
        assert page.locator('#ordinary').text_content()=='手入力、未入力、入力欄、名前入力欄、例外の名前、コードを入力。'
        assert page.evaluate("""() => termMatches('手入力、入力','python','lesson:1.2',true).filter(x=>x.id==='input').length""")==2
        assert page.evaluate("""() => termMatches('手入力、入力','python','lesson:1.2').filter(x=>x.id==='input').length""")==1
        assert page.evaluate("""() => termMatches('機能の名前','python','lesson:1.5').some(x=>x.id==='name')""")==False
        assert page.evaluate("""() => termMatches('機能の名前','python','lesson:4.1.1').some(x=>x.id==='name')""")==True
        # Ambiguous vocabulary must resolve according to the technical meaning.
        assert page.evaluate("""() => termMatches('条件式','python','lesson:2.4.4')[0].id""")=='condition'
        assert page.evaluate("""() => termMatches('条件式','python','lesson:7.8')[0].id""")=='conditional_expression'
        assert page.evaluate("""() => termMatches('input','python','lesson:6.10')[0].id""")=='input_builtin'
        assert page.evaluate("""() => termMatches('input','python','lesson:1.2')[0].id""")=='input'
        assert page.evaluate("""() => termMatches('if、elif、else','python','lesson:7.4').map(m=>m.id)""")==['if_statement','elif_clause','else_clause']
        assert not page.evaluate("""() => termMatches('対話入力','python','lesson:6.10').some(m=>m.id==='input')""")
        # Distinguish mathematical sets/elements from their Python counterparts.
        assert page.evaluate("""() => termMatches('要素、set','python','lesson:8.10').map(m=>m.id)""")==['collection_element','set_type']
        assert page.evaluate("""() => termMatches('要素、set','math','lesson:M12').map(m=>m.id)""")==['element','set']
        assert page.evaluate("""() => termMatches('辞書のキー','python','lesson:8.7').some(m=>m.id==='dict_key')""")
        assert not page.evaluate("""() => termMatches('キーを押す','python','lesson:1.2').some(m=>m.id==='dict_key')""")
        assert not page.evaluate("""() => termMatches('用語辞書','python','lesson:1.2').some(m=>m.id==='dict_type')""")
        # Actual prose: the name field in 5.6 is not a Python name or input concept.
        page.evaluate("(i)=>go(i)", next(i for i,l in enumerate(lessons) if l['id']=='5.6'))
        p=page.locator('#lesson p').filter(has_text='名前入力欄が空のときだけ').first
        expect(p).to_be_visible()
        assert p.locator('button[data-term="input"],button[data-term="name"]').count()==0
        page.evaluate("go(1)")
        # Answer labels have independent dictionary buttons, never nested buttons.
        page.evaluate("go(1)")
        option_term=page.locator('#lesson .answer-text button[data-term]').first
        expect(option_term).to_be_visible()
        chosen_before=page.locator('#lesson .answer-option[aria-pressed="true"]').count()
        option_term.click()
        expect(page.locator('#dictionary')).to_be_visible()
        page.locator('#dict-close').click()
        assert page.locator('#lesson .answer-option[aria-pressed="true"]').count()==chosen_before
        page.locator('#lesson .answer-option').first.click()
        expect(page.locator('#lesson .answer-option').first).to_have_attribute('aria-pressed','true')
        expect(page.locator('#feedback')).not_to_be_empty()
        # A summary's dictionary links and its disclosure affordance must work independently.
        page.evaluate("(i)=>go(i)", next(i for i,l in enumerate(lessons) if l['id']=='3.2.1'))
        page.evaluate("""() => {
            const d=document.createElement('details');d.id='summary-fixture';
            d.innerHTML='<summary>入力と出力</summary><p>開閉確認</p>';
            document.querySelector('#lesson').append(d);
        }""")
        detail=page.locator('#summary-fixture')
        expect(detail.locator('summary > .detail-toggle')).to_be_visible()
        detail.locator('summary button[data-term]').first.click()
        expect(page.locator('#dictionary')).to_be_visible()
        assert detail.get_attribute('open') is None
        page.locator('#dict-close').click()
        detail.locator('summary > .detail-toggle').click()
        assert detail.get_attribute('open') is not None
        detail.locator('summary > .detail-toggle').click()
        assert detail.get_attribute('open') is None
        results['recurring_terms']='repeat occurrences, longest match, context exclusions, explicit overrides, protected code, independent answer controls'
        # Exercise each actual renderer at every requested width.
        for width in [320,360,393,430,768,1280]:
            page.set_viewport_size({'width':width,'height':900})
            for i,l in enumerate(lessons):
                page.evaluate('(i)=>go(i)',i)
                expect(page.locator('#lesson h1')).to_have_text(l['title'])
                assert page.locator('#lesson button button').count()==0
                assert page.locator('#lesson pre button.auto-term').count()==0
                assert page.evaluate('''() => [...document.querySelectorAll("#lesson [data-term]")].every(el=>!!terms[el.dataset.term])''')
                assert page.locator('#lesson .exercise').count() == 1+len(l.get('extra_questions',[]))
                if l.get('demo'):
                    assert page.locator('#demo').inner_html().strip(), l['id']
                styles = page.locator('#lesson pre code, #lesson .concept-lined code, #lesson .indent-code code').evaluate_all('''els => els.map(el => ({white:getComputedStyle(el).whiteSpace,wrap:getComputedStyle(el).overflowWrap}))''')
                assert all(x['white'] in ['pre','pre nowrap'] and x['wrap']=='normal' for x in styles), (width,l['id'],styles)
                # Verify actual token geometry, not only CSS declarations or viewport width.
                if l['track']=='python':
                    rows = page.locator('#lesson .concept-tokens, #lesson .concept-chars, #lesson .token-cards').evaluate_all('''els => els.filter(el=>el.offsetWidth && el.children.length>1).map(el=>({tops:[...el.children].map(c=>c.getBoundingClientRect().top),wrap:getComputedStyle(el).flexWrap}))''')
                    assert all(x['wrap']=='nowrap' and max(x['tops'])-min(x['tops'])<2 for x in rows), ('token row wrapped',width,l['id'],rows)
                # The number and format of illustrations are educational decisions, not quotas.
                if l['track']=='python':
                    assert page.locator('#lesson figure.concept-figure').count() == 0
                    assert page.locator('#lesson figure.edu-visual:not(:has(figcaption))').count() == 0
                    custom = page.locator('#lesson .edu-code-group code, #lesson .edu-logical-lines code, #lesson .edu-indent-demo code').evaluate_all('''els => els.map(el=>({white:getComputedStyle(el).whiteSpace,wrap:getComputedStyle(el).overflowWrap}))''')
                    assert all(x['white'] in ['pre','pre nowrap'] and x['wrap']=='normal' for x in custom), (width,l['id'],custom)
                if l['id'].startswith(('3.','4.','5.','6.','7.','8.')):
                    for detail in page.locator('#lesson details.chapter3-layer').all():
                        detail.locator('summary > .detail-toggle').click()
                        assert detail.get_attribute('open') is not None
                        assert not page.evaluate('document.documentElement.scrollWidth > innerWidth + 1')
                        detail.locator('summary > .detail-toggle').click()
                    if l.get('demo'):
                        for case_index in range(page.locator('#demo select option').count()):
                            page.locator('#demo select').select_option(index=case_index)
                            expect(page.locator('#c3-visual')).not_to_be_empty()
                            assert not page.evaluate('document.documentElement.scrollWidth > innerWidth + 1'), ('demo overflow',width,l['id'],case_index)
                            clipped_case=page.locator('#demo .edu-canvas svg').evaluate_all('''svgs => svgs.flatMap(svg=>{const v=svg.viewBox.baseVal;return [...svg.querySelectorAll('text')].filter(t=>{const b=t.getBBox();return b.x < v.x-2 || b.y < v.y-2 || b.x+b.width>v.x+v.width+2 || b.y+b.height>v.y+v.height+2}).map(t=>t.textContent)})''')
                            assert not clipped_case, ('demo SVG text clipped',width,l['id'],case_index,clipped_case)
                if l['id']=='2.5.1':
                    row = page.locator('#lesson figure.edu-visual svg').first
                    tokens = row.locator('text.edu-mono').all_text_contents()
                    assert tokens == ['total','=','120','*','3'], tokens
                    assert len(set(row.locator('text.edu-mono').evaluate_all('els=>els.map(e=>e.getAttribute("y"))')))==1
                if l['id']=='6.5':
                    page.locator('#demo select').select_option(index=4)
                    assert 'IndexError' in page.locator('#demo output').text_content()
                    assert page.locator('#demo svg rect.edu-accent').count()==0
                    page.locator('#demo select').select_option(index=2)
                    assert page.locator('#demo svg rect.edu-accent').count()==1
                if l['id']=='7.3':
                    page.locator('#demo select').select_option(index=1)
                    assert '正常側' in page.locator('#demo output').text_content()
                    page.locator('#demo select').select_option(index=2)
                    assert '警告側' in page.locator('#demo output').text_content()
                if l['id']=='7.4':
                    page.locator('#demo select').select_option(index=0)
                    assert '未評価' in page.locator('#c3-visual').text_content()
                    page.locator('#demo select').select_option(index=5)
                    assert 'Bです' in page.locator('#demo output').text_content()
                if l['id']=='8.2':
                    page.locator('#demo select').select_option(index=3)
                    assert 'IndexError' in page.locator('#demo output').text_content()
                    assert page.locator('#demo svg rect.edu-accent').count()==0
                if l['id']=='8.5':
                    page.locator('#demo select').select_option(index=0)
                    assert '[[9, 2]]' in page.locator('#demo .edu-terminal').text_content()
                    assert page.locator('#demo svg text').filter(has_text='内側D').count()==0
                    page.locator('#demo select').select_option(index=1)
                    assert '[[1, 2]]' in page.locator('#demo .edu-terminal').text_content()
                    assert page.locator('#demo svg text').filter(has_text='内側D').count()==1
                if l['id']=='8.7':
                    page.locator('#demo select').select_option(index=3)
                    assert 'KeyError' in page.locator('#demo output').text_content()
                    assert page.locator('#demo svg rect.edu-accent').count()==0
                if l['id']=='8.8':
                    page.locator('#demo select').select_option(index=1)
                    assert 'キーは存在します' in page.locator('#demo output').text_content()
                    page.locator('#demo select').select_option(index=2)
                    assert 'キーは存在しません' in page.locator('#demo output').text_content()
                if l['id']=='8.11':
                    for case_index, answer in enumerate(['[1, 2, 3]', '[2]', '[1]', '[1, 3]']):
                        page.locator('#demo select').select_option(index=case_index)
                        assert answer in page.locator('#demo output').text_content()
                # Inspect actual SVG text bounds, including interactive examples.
                if l['track']=='python':
                    clipped = page.locator('#lesson .edu-canvas svg').evaluate_all('''svgs => svgs.flatMap(svg=>{const v=svg.viewBox.baseVal;return [...svg.querySelectorAll('text')].filter(t=>{const b=t.getBBox();return b.x < v.x-2 || b.y < v.y-2 || b.x+b.width>v.x+v.width+2 || b.y+b.height>v.y+v.height+2}).map(t=>t.textContent)})''')
                    assert not clipped, ('SVG text clipped',width,l['id'],clipped)
                if width in (393,1280) and l['id'] in ('1.2','1.7','2.2.1','2.3.3','2.4.4','2.5.1','2.5.2','3.2.1','3.3.1','3.5.1','4.3.2','5.2','5.5','5.6','6.2','6.5','6.6','6.9','7.1','7.3','7.7','8.2','8.5','8.7','8.11'):
                    target=page.locator('#lesson figure.edu-visual, #demo').first
                    if target.count():
                        target.screenshot(path=str(out/f'illustration-{l["id"]}-{width}.png'))
                overflow = page.evaluate('document.documentElement.scrollWidth > innerWidth + 1')
                assert not overflow, ('page overflow',width,l['id'])
                page.locator('#reveal').click()
                expect(page.locator('#feedback')).not_to_be_empty()
            results['widths'][str(width)] = {'viewed':113,'exercise_explanations':113,'code_whitespace':'preserved','page_overflow':False}
            page.screenshot(path=str(out/f'width-{width}.png'))
            print(f'width {width}: 113 lessons OK',flush=True)
        # All glossary entries render, including references.
        for key in terms:
            page.evaluate('(key)=>openDict(key)',key)
            expect(page.locator('#dict-body h2')).to_have_text(terms[key]['name'])
        page.locator('#dict-close').click()
        page.locator('#section-search-open').click()
        page.locator('#section-query').fill('インデント')
        assert page.locator('#section-results button').count()>0
        page.locator('#section-results button').first.click()
        # Exercise interactive diagrams, not only their static containers.
        for i,l in enumerate(lessons):
            if not l.get('demo'): continue
            page.evaluate('(i)=>go(i)',i)
            demo = page.locator('#demo')
            for select in demo.locator('select').all():
                if select.locator('option').count()>1: select.select_option(index=1)
            for button in demo.locator('button:not([data-term])').all():
                if button.is_visible() and button.is_enabled(): button.click()
        # Persistence and the original JSON transfer format.
        page.evaluate('(i)=>go(i)',0)
        page.get_by_label('学習状態',exact=True).select_option('要復習')
        page.locator('#reveal').click()
        page.reload()
        expect(page.get_by_label('学習状態',exact=True)).to_have_value('要復習')
        expect(page.locator('.previous-answer').first).to_contain_text('解答を確認')
        page.locator('#records-open').click()
        with page.expect_download() as download:
            page.locator('#export-progress').click()
        archive_path = out/'test-progress.json'
        download.value.save_as(archive_path)
        archive = json.loads(archive_path.read_text(encoding='utf-8'))
        assert archive['format']=='python-yomu-progress-v8'
        page.locator('#records-close').click()
        page.get_by_label('学習状態',exact=True).select_option('未学習')
        page.locator('#records-open').click()
        page.on('dialog',lambda dialog: dialog.accept())
        page.locator('#progress-file').set_input_files(str(archive_path))
        expect(page.locator('#import-status')).to_have_text('読み込みました。')
        page.locator('#records-close').click()
        expect(page.get_by_label('学習状態',exact=True)).to_have_value('要復習')
        results['progress']='reload + actual export/import passed (synthetic test records only)'
        # Run every stored example using the real Worker, CDN and WASM runtime.
        page.set_viewport_size({'width':1280,'height':900})
        for i,l in enumerate(lessons):
            if l['id'] not in examples: continue
            runner_lesson_id = l['id']
            page.evaluate('(i)=>go(i)',i)
            for j,x in enumerate(examples[l['id']]):
                page.locator('#live-example').select_option(str(j))
                expect(page.locator('#live-code')).to_have_value(x['code'])
                page.locator('#live-run').click()
                expect(page.locator('#live-status')).to_contain_text('Python 3.12',timeout=100000)
                expected = expected_examples[l['id']][j]
                stdout = page.locator('#live-output').text_content()
                error = page.locator('#live-error').text_content()
                assert stdout == (expected[0] or '（出力なし）'), (l['id'],j,stdout,expected)
                if len(expected)==2:
                    assert error.startswith(expected[1]), (l['id'],j,error,expected)
                else:
                    assert error=='（なし）', (l['id'],j,error)
                results['examples'].append({'lesson':l['id'],'example':j,'status':page.locator('#live-status').inner_text(),'error':page.locator('#live-error').inner_text()})
            print(f"Pyodide {l['id']}: {len(examples[l['id']])} examples OK",flush=True)
        # Deliberate error, real arithmetic, stop, code reset and runtime reset.
        page.locator('#live-code').fill('print(6 * 7)')
        page.locator('#live-run').click()
        expect(page.locator('#live-output')).to_have_text('42\n',timeout=100000)
        page.locator('#live-code').fill('print(1 / 0)')
        page.locator('#live-run').click()
        expect(page.locator('#live-error')).to_contain_text('ZeroDivisionError',timeout=100000)
        page.locator('#live-code').fill('while True:\n    pass')
        page.locator('#live-run').click()
        expect(page.locator('#live-stop')).to_be_enabled()
        page.locator('#live-stop').click()
        expect(page.locator('#live-status')).to_contain_text('停止しました')
        page.locator('#live-reset').click()
        expect(page.locator('#live-code')).to_have_value(examples[runner_lesson_id][int(page.locator('#live-example').input_value())]['code'])
        page.locator('#live-restart').click()
        expect(page.locator('#live-status')).to_contain_text('リセットしました')
        page.locator('#live-code').fill('print("reset OK")')
        page.locator('#live-run').click()
        expect(page.locator('#live-output')).to_have_text('reset OK\n',timeout=100000)
        assert not results['errors'],results['errors']
        results['runtime']='real Pyodide 0.27.7: 299 examples with exact stdout and exception type + output/error/stop/reset passed'
        browser.close()
    results['passed']=True
finally:
    (out/'results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
    if server: server.shutdown()
