"""Browser check for all new pages, two-face dictionary, questions and comparison model."""
from pathlib import Path
import json,sys
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
url=sys.argv[1] if len(sys.argv)>1 else (root/'r3-build/index.html').as_uri()
lessons=[l for name in ('chapter1.json','chapter2.json') for l in json.loads((root/'src/redesign-r3'/name).read_text())]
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
            page.evaluate("(id)=>location.hash='#lesson/'+id",ident)
            page.wait_for_function("(title)=>document.querySelector('#lesson h1')?.textContent===title",arg=l['title'])
            assert page.locator('#lesson-prose').is_visible()
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2'),(width,ident)
            buttons=page.locator('#lesson-prose button[data-term]')
            assert buttons.count()==len(l['terms']),(ident,buttons.count(),l['terms'])
            for i in range(buttons.count()) if width==393 else range(1):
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
        assert page.evaluate("localStorage.getItem('py-r3-ch12-v1-progress')!==null")
        assert page.evaluate("localStorage.getItem('py-v5-progress')===null")
        assert not errors,errors
        page.close()
    browser.close()
print('R3 browser check: all 13 pages at four widths, all contextual/full term cards and answers at 393px, comparison model, archive/math navigation and progress isolation.')
