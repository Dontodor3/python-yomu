"""R1 browser smoke test: actual navigation, dictionary, trace, width and isolation."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
url=sys.argv[1] if len(sys.argv)>1 else (root/'pilot-build/index.html').as_uri()
with sync_playwright() as p:
    browser=p.chromium.launch()
    for width in (360,393,768,1280):
        page=browser.new_page(viewport={'width':width,'height':900})
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(url)
        page.locator('[data-track="python"]').click()
        for i in range(1,10):
            page.evaluate("(id)=>location.hash='#lesson/'+id",f'0.{i}')
            page.wait_for_function("(id)=>document.querySelector('.eyebrow')?.textContent.includes(id)",arg=f'0.{i}')
            assert page.locator('#lesson-prose').is_visible()
            assert page.locator('#lesson-prose button[data-term]').count()>0
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2'),(width,i)
            page.locator('#lesson-prose button[data-term]').first.click()
            assert page.locator('#dictionary').is_visible()
            page.locator('#dict-close').click()
            if i==4:
                page.locator('#pilot-next').click()
                page.locator('#pilot-next').click()
                assert '2行目の右辺を評価' in page.locator('#pilot-trace').inner_text()
                page.locator('#pilot-next').click()
                page.locator('#pilot-next').click()
                assert page.locator('#pilot-next').is_disabled()
        page.locator('[data-track="archive"]').click()
        assert 'コンピュータ' in page.locator('h1').inner_text()
        page.locator('[data-track="math"]').click()
        assert '情報数学' in page.locator('.eyebrow').inner_text()
        page.locator('[data-track="python"]').click()
        page.locator('select[aria-label="学習状態"]').select_option('学習済')
        assert page.evaluate("localStorage.getItem('py-r1-progress')!==null")
        assert page.evaluate("localStorage.getItem('py-v5-progress')===null")
        assert not errors,errors
        page.close()
    browser.close()
print('R1 browser smoke passed at 360/393/768/1280 px. Not a learner study or exhaustive legacy regression.')
