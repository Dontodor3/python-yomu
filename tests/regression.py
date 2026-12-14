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
        expect(page.locator('#course-guide h1')).to_contain_text('はじめに')
        assert page.locator('#course-guide .guide-chapters a').count()==8
        page.locator('#course-guide .guide-chapters a').first.click()
        expect(page.locator('#lesson-prose')).to_be_visible()
        page.locator('#guide-open').click()
        expect(page.locator('#course-guide')).to_be_visible()
        page.go_back()
        expect(page.locator('#lesson-prose')).to_be_visible()
        page.go_forward()
        expect(page.locator('#course-guide')).to_be_visible()
        ds = page.evaluate('''() => ({lessons:JSON.parse(document.querySelector('#data').textContent), terms:JSON.parse(document.querySelector('#term-data').textContent), examples:JSON.parse(document.querySelector('#runner-data').textContent)})''')
        lessons, terms, examples = ds['lessons'], ds['terms'], ds['examples']
        catalog = json.loads((ROOT/'src/catalog.json').read_text(encoding='utf-8'))
        assert [l['id'] for l in lessons] == catalog['lessons']
        # Preserve every historical ID and the order outside chapter 2.
        assert set(baseline['lesson_ids']) <= {l['id'] for l in lessons}
        assert [l['id'] for l in lessons if l['id'] in baseline['lesson_ids'] and not l['id'].startswith('2.')] == [i for i in baseline['lesson_ids'] if not i.startswith('2.')]
        expected_ch2 = ["2.3.1","2.3.2","2.4.2","2.2.3","2.3.3","2.3.4","2.4.1","2.4.3","2.4.4","2.5.2","2.6.2","2.6.3","2.2.2","2.1.1","2.1.2","2.6.1","2.2.1","2.3.5","2.5.1","2.7"]
        assert [l['id'] for l in lessons if l['id'].startswith('2.')] == expected_ch2
        page.evaluate("() => go(lessons.findIndex(l => l.id === '2.3.1'))")
        expect(page.locator('#lesson .eyebrow')).to_contain_text('2章 01／20')
        page.locator('#lesson footer button').last.click()
        expect(page.locator('#lesson .eyebrow')).to_contain_text('2章 02／20')
        assert '数・文字列・名前・比較' in page.locator('#lesson h1').inner_text()
        page.evaluate("() => go(lessons.findIndex(l => l.id === '1.1'))")
        assert len([l for l in lessons if l['id'].startswith('4.')])==10
        assert len(lessons) == 113 and sum(l['track']=='python' for l in lessons)==96
        assert len([l for l in lessons if l['id'].startswith('8.')])==12
        assert len([l for l in lessons if l['id'].startswith('6.')])==11
        assert len([l for l in lessons if l['id'].startswith('7.')])==10
        assert len([l for l in lessons if l['id'].startswith('5.')])==9
        assert sum(l['track']=='math' for l in lessons)==17
        assert set(terms) >= set(baseline['term_ids']) and len(terms)==266 and set(terms)==set(catalog['terms'])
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
        results['counts'] = {'lessons':113,'python':96,'math':17,'terms':266,'examples':299}
        # Matching a glossary spelling must never create an inline link.
        page.evaluate("go(1)")
        assert page.locator('#lesson-prose .auto-term').count()==0
        assert page.locator('#lesson-prose [data-term="input"]').count()==1
        page.evaluate("go(1)")
        assert page.locator('#lesson-prose button[data-term="input"]').count()==1
        assert page.locator('#lesson-prose button[data-term="output"]').count()==1
        page.locator('#lesson-prose button[data-term="input"]').click()
        expect(page.locator('#dict-body h2')).to_have_text(terms['input']['name'])
        page.locator('#dict-close').click()
        expect(page.locator('#lesson-glossary button[data-term="input"]')).not_to_be_visible()
        page.locator('details.lesson-glossary > summary').click()
        expect(page.locator('#lesson-glossary button[data-term="input"]')).to_be_visible()
        assert page.locator('#lesson-glossary p').count()==0
        page.locator('#lesson-glossary button[data-term="input"]').click()
        expect(page.locator('#dict-body h2')).to_have_text(terms['input']['name'])
        page.locator('#dict-close').click()
        assert page.locator('#lesson .exercise [data-term]').count()==0
        page.locator('#lesson .answer-option').first.click()
        expect(page.locator('#lesson .answer-option').first).to_have_attribute('aria-pressed','true')
        expect(page.locator('#feedback')).not_to_be_empty()
        for lid in ['5.7','7.4']:
            page.evaluate("(i)=>go(i)",next(i for i,l in enumerate(lessons) if l['id']==lid))
            assert page.locator('#lesson-prose button[data-term="test"]').count()==0
        results['recurring_terms']='explicit editorial markers only; no automatic matching; heading/code/exercise protection; persistent glossary'
        # Exercise each actual renderer at every requested width.
        for width in [320,360,393,430,768,1280]:
            page.set_viewport_size({'width':width,'height':900})
            for i,l in enumerate(lessons):
                page.evaluate('(i)=>go(i)',i)
                expect(page.locator('#lesson h1')).to_have_text(l['title'])
                assert page.locator('#lesson button button').count()==0
                assert page.locator('#lesson :is(h1,h2,h3,h4,h5,h6,summary) [data-term]').count()==0, l['id']
                assert page.locator('#lesson .term-note').count()==0, l['id']
                links=page.locator('#lesson-prose button[data-term]').evaluate_all('els=>els.map(e=>e.dataset.term)')
                assert len(links)==len(set(links)), (l['id'],links)
                authored=page.evaluate('''body=>{const t=document.createElement("template");t.innerHTML=body;return [...t.content.querySelectorAll("[data-reviewed-term]")].map(e=>e.dataset.reviewedTerm)}''',l['body'])
                assert links==authored, (l['id'],links,authored)
                assert page.locator('#lesson-prose .auto-term').count()==0
                if width == 393:
                    results.setdefault('glossary_context',{})[l['id']]=page.locator('#lesson-prose button[data-term]').evaluate_all("""els=>els.map(e=>({id:e.dataset.term, surface:e.textContent, context:e.closest('p,h2,h3,td,li,summary')?.textContent||e.parentElement.textContent}))""")
                listed=page.locator('#lesson-glossary button[data-term]').evaluate_all('els=>els.map(e=>e.dataset.term)')
                assert set(links).issubset(listed) and set(l['terms']).issubset(listed)
                glossary=page.locator('details.lesson-glossary')
                assert glossary.get_attribute('open') is None, (l['id'], 'glossary must start collapsed')
                assert page.locator('#lesson-glossary p').count()==0
                if width == 393:
                    glossary.locator('summary').click()
                    assert glossary.get_attribute('open') is not None
                    assert not page.evaluate('document.documentElement.scrollWidth > innerWidth + 1'), (l['id'], 'expanded glossary overflow')
                    glossary.locator('summary').click()
                assert page.locator('#lesson .exercise [data-term]').count()==0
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
        # Context card and full dictionary are independently navigable.
        page.evaluate("() => go(lessons.findIndex(l => l.id === '2.2.2'))")
        page.locator('#lesson-prose button[data-term="identifier"]').click()
        expect(page.locator('#dict-body h2')).to_have_text('識別子')
        expect(page.locator('#dict-body .definition')).to_contain_text('規則に合った文字の並び')
        page.locator('.dict-faces [data-dict-face="full"]').click()
        expect(page.locator('#dict-body .related')).to_be_visible()
        page.locator('.dict-faces [data-dict-face="context"]').click()
        expect(page.locator('#dict-body .definition')).to_contain_text('規則に合った文字の並び')
        page.locator('#dict-close').click()
        # Chapter 1: check the authored context of every term and every finite demo case.
        page.set_viewport_size({'width':393,'height':900})
        def chapter1_go(lid):
            page.evaluate('(lid)=>go(lessons.findIndex(l=>l.id===lid))',lid)
        card_count=0
        for l in [l for l in lessons if l['id'].startswith('1.')]:
            chapter1_go(l['id'])
            assert set(l['term_context'])==set(l['terms'])
            page.locator('details.lesson-glossary > summary').click()
            for key in l['terms']:
                page.locator('#lesson-glossary button[data-term="'+key+'"]').click()
                expect(page.locator('#dict-body .definition')).to_have_text(l['term_context'][key]['definition'])
                page.locator('.dict-faces [data-dict-face="full"]').click()
                expect(page.locator('#dict-body .related')).to_be_visible()
                page.locator('.dict-faces [data-dict-face="context"]').click()
                expect(page.locator('#dict-body .definition')).to_have_text(l['term_context'][key]['definition'])
                page.locator('#dict-close').click()
                card_count+=1
        assert card_count==75
        # Chapters 2–3: verify every authored contextual card against the stored content.
        context23_count=0
        for l in [l for l in lessons if l['id'].startswith(('2.','3.'))]:
            chapter1_go(l['id'])
            assert set(l['term_context'])==set(l['terms'])
            page.locator('details.lesson-glossary > summary').click()
            for key in l['terms']:
                page.locator('#lesson-glossary button[data-term="'+key+'"]').click()
                expect(page.locator('#dict-body .definition')).to_have_text(l['term_context'][key]['definition'])
                page.locator('.dict-faces [data-dict-face="full"]').click()
                expect(page.locator('#dict-body .related')).to_be_visible()
                page.locator('.dict-faces [data-dict-face="context"]').click()
                expect(page.locator('#dict-body .definition')).to_have_text(l['term_context'][key]['definition'])
                page.locator('#dict-close').click()
                context23_count+=1
        assert context23_count==278
        # Chapters 4–5: verify every authored contextual card against the stored content.
        context45_count=0
        for l in [l for l in lessons if l['id'].startswith(('4.','5.'))]:
            chapter1_go(l['id'])
            assert set(l['term_context'])==set(l['terms'])
            page.locator('details.lesson-glossary > summary').click()
            for key in l['terms']:
                page.locator('#lesson-glossary button[data-term="'+key+'"]').click()
                expect(page.locator('#dict-body .definition')).to_have_text(l['term_context'][key]['definition'])
                page.locator('.dict-faces [data-dict-face="full"]').click()
                expect(page.locator('#dict-body .related')).to_be_visible()
                page.locator('.dict-faces [data-dict-face="context"]').click()
                expect(page.locator('#dict-body .definition')).to_have_text(l['term_context'][key]['definition'])
                page.locator('#dict-close').click()
                context45_count+=1
        assert context45_count==156
        cases=0
        for lid in ('1.2','1.4'):
            chapter1_go(lid)
            for q in range(1,6):
                page.locator('#demo #qty').select_option(str(q))
                page.locator('#demo #reset-step').click()
                display=page.locator('#demo .edu-calc-display' if lid=='1.2' else '#demo .edu-receipt strong').last
                expected_initial='120 × '+str(q) if lid=='1.2' else '—'
                expect(display).to_have_text(expected_initial)
                page.locator('#demo #next-step').click()
                expect(display).to_have_text(expected_initial)
                expect(page.locator('#demo #visual')).to_contain_text(str(120*q))
                page.locator('#demo #next-step').click()
                expect(display).to_have_text(str(120*q) if lid=='1.2' else str(120*q)+' 円')
                expect(page.locator('#demo #next-step')).to_be_disabled()
                cases+=3
        chapter1_go('1.3')
        for i,meaning in enumerate(('何についての数か不明','室温の記録が25℃','商品の個数の記録が25個','年齢の記録が25歳')):
            page.locator('#demo #context').select_option(index=i)
            expect(page.locator('#demo #visual')).to_contain_text(meaning)
            cases+=1
        chapter1_go('1.6')
        for mode in ('対話モード','スクリプト実行'):
            for snippet,expected in (('2 + 3','5'),('print(2 + 3)','5'),('print(4 * 6)','24')):
                page.locator('#demo #mode').select_option(mode)
                page.locator('#demo #snippet').select_option(snippet)
                page.locator('#demo #run-code').click()
                screen=page.locator('#demo .mock-screen pre').last
                if mode=='スクリプト実行':
                    expect(screen).to_have_text('（何も表示されない）' if snippet=='2 + 3' else expected)
                else:
                    assert screen.inner_text().splitlines()[1]==expected
                cases+=1
        chapter1_go('1.7')
        for state in range(4):
            expect(page.locator('#demo #disk figure')).to_have_count(2 if state==3 else 1)
            expect(page.locator('#demo #ram figure')).to_have_count(0 if state==0 else 1)
            if state:
                expect(page.locator('#demo #ram figcaption')).to_have_text('元画像' if state==1 else '加工後の画像')
            if state<3:
                page.locator('#demo #photo-next').click()
            cases+=1
        expect(page.locator('#demo #photo-next')).to_be_disabled()
        page.locator('#demo #photo-reset').click()
        expect(page.locator('#demo #ram figure')).to_have_count(0)
        chapter1_go('1.9')
        for price in (120,200,350):
            for qty in range(1,6):
                for method,actual in (('足し算',price+qty),('いつも3個',price*3),('入力した個数を掛ける',price*qty)):
                    page.locator('#demo #price').select_option(str(price))
                    page.locator('#demo #qty').select_option(str(qty))
                    page.locator('#demo #method').select_option(method)
                    page.locator('#demo #test-run').click()
                    expect(page.locator('#demo #visual .two > div').first).to_contain_text(str(price*qty)+'円')
                    expect(page.locator('#demo #visual .two > div').last).to_contain_text(str(actual)+'円')
                    assert page.locator('#demo output').inner_text().startswith('一致。' if actual==price*qty else '不一致。')
                    cases+=1
        assert cases==89
        results['chapter1_v14']={'context_cards':card_count,'demo_states':cases,'width':393}
        # Restore desktop viewport for the existing dictionary and runtime checks.
        page.set_viewport_size({'width':1280,'height':900})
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
