"""Browser check for all new pages, two-face dictionary, questions and comparison model."""
from pathlib import Path
import json,sys
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
url=sys.argv[1] if len(sys.argv)>1 else (root/'r3-build/index.html').as_uri()
chapter_files=sorted((root/'src/redesign-r3').glob('chapter*.json'),key=lambda p:int(p.stem.removeprefix('chapter')))
lessons=[l for f in chapter_files for l in json.loads(f.read_text())]
with sync_playwright() as p:
    browser=p.chromium.launch()
    for width in (360,393,768,1280):
        page=browser.new_page(viewport={'width':width,'height':900})
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(url)
        page.locator('[data-track="python"]').click()
        for l in lessons:
            ident=l['id']
            print(f'Checking {width}px {ident}',flush=True)
            page.evaluate("(id)=>location.hash='#lesson/'+id",ident)
            page.wait_for_function("(title)=>document.querySelector('#lesson h1')?.textContent===title",arg=l['title'])
            assert page.locator('#lesson-prose').is_visible()
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2'),(width,ident)
            buttons=page.locator('#lesson-prose button[data-term]')
            assert buttons.count()==len(l['terms']),(ident,buttons.count(),l['terms'])
            assert [b.get_attribute('data-term') for b in buttons.all()]==l['terms'],(ident,'dictionary order or target mismatch')
            for i in range(buttons.count()) if width==393 else range(min(1,buttons.count())):
                buttons.nth(i).click()
                assert page.locator('#dictionary').is_visible()
                assert page.locator('#dict-body').get_by_text('この節での定義',exact=True).is_visible()
                page.locator('#dict-body [data-dict-face="full"]').first.click()
                assert page.locator('#dict-body').get_by_text('分類・位置づけ',exact=True).is_visible()
                page.locator('#dict-close').click()
            assert page.locator('main .exercise').count()==1+len(l['extra_questions'])
            if width==393:
                for i,q in enumerate([l]+l['extra_questions']):
                    opts=page.locator('main .exercise').nth(i).locator('.answer-option')
                    opts.nth((q['correct']+1)%len(q['options'])).click()
                    assert 'もう一度確認' in page.locator('main .exercise').nth(i).locator('.feedback').inner_text()
                    opts.nth(q['correct']).click()
                    assert '正解' in page.locator('main .exercise').nth(i).locator('.feedback').inner_text()
                for svg in page.locator('#lesson-prose svg').all():
                    assert svg.get_attribute('aria-label')
            if l['id']=='R3-1.4':
                for mode in ('対話モード','スクリプト実行'):
                    for code,answer in [('2 + 3','5'),('print(2 + 3)','5'),('print(4 * 6)','24')]:
                        page.locator('#mode').select_option(mode)
                        page.locator('#snippet').select_option(code)
                        page.locator('#run-code').click()
                        screen=page.locator('#visual').inner_text()
                        if mode=='対話モード':
                            assert '>>> '+code in screen and answer in screen
                        else:
                            assert 'calc.py' in screen and code in screen
                            if code=='2 + 3':
                                assert '出力なし' in screen or '何も' in screen
                            else:
                                assert answer in screen
            if l['id']=='R3-1.3':
                body=page.locator('#lesson-prose').inner_text()
                assert '広義の人工言語の一種' in body and 'エスペラント' in body
                assert body.index('広義の人工言語の一種') < body.index('自然言語の依頼とPythonの記述を比較する')
            if l['id'] in ('R3-1.6','R3-2.7'):
                folds=page.locator('#lesson-prose details')
                assert folds.count()>=2
                assert not folds.first.evaluate('(e)=>e.open')
                folds.first.locator('summary').click()
                assert folds.first.evaluate('(e)=>e.open')
            if l.get('trace') and l['stable_id']!='precedence':
                rows=l['trace']['rows']
                for n in range(1,len(rows)):
                    page.locator('#pilot-next').click()
                    assert page.locator('#pilot-trace tbody tr').count()==n+1
                    assert page.locator('#pilot-trace tbody tr').last.locator('td').all_inner_texts()==rows[n]
                assert page.locator('#pilot-next').is_disabled()
                for n in range(len(rows)-2,-1,-1):
                    page.locator('#pilot-prev').click()
                    assert page.locator('#pilot-trace tbody tr').count()==n+1
                assert page.locator('#pilot-prev').is_disabled()
            if l['stable_id']=='input-convert':
                assert not any('入力付き例' in t for t in page.locator('#live-example option').all_inner_texts())
                assert '未対応' in page.locator('#lesson-prose').inner_text()
            if l['stable_id'] in ('state-check','function-check'):
                fold=page.locator('#lesson-prose details').first
                assert not fold.evaluate('(e)=>e.open')
                fold.locator('summary').click()
                assert fold.evaluate('(e)=>e.open')
            if l['stable_id']=='precedence':
                page.locator('#pilot-next').click()
                assert '20' in page.locator('#pilot-trace').inner_text()
                assert page.locator('#pilot-next').is_disabled()
                page.locator('#pilot-prev').click()
                assert page.locator('#pilot-prev').is_disabled()
        page.locator('[data-track="archive"]').click()
        assert 'コンピュータ' in page.locator('h1').inner_text()
        page.locator('[data-track="math"]').click()
        assert '情報数学' in page.locator('.eyebrow').inner_text()
        page.locator('[data-track="python"]').click()
        page.locator('select[aria-label="学習状態"]').select_option('学習済')
        assert page.evaluate("localStorage.getItem('py-r6-candidate-v1-progress')!==null")
        assert page.evaluate("localStorage.getItem('py-v5-progress')===null")
        assert not errors,errors
        page.close()
    browser.close()
print(f'R6 browser check: all {len(lessons)} current pages at four widths, all contextual/full term cards and answers at 393px, trace states, comparison model, archive/math navigation and progress isolation.')
