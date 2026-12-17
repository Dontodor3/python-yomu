"""Focused browser checks for the isolated R7 heritage restorations."""
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser=p.chromium.launch()
    for width in (360,393,768,1280):
        page=browser.new_page(viewport={'width':width,'height':900})
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto((ROOT/'r3-build/index.html').as_uri())
        page.evaluate("()=>location.hash='#lesson/R3-10.3'")
        page.wait_for_function("()=>document.querySelector('#lesson-prose')?.textContent.includes('同じコードを三つの観点から読む')")
        prose=page.locator('#lesson-prose')
        for label,expected in [('字句：文字をどの単位に分けるか','NUMBER'),('構文：それらがどう組み合わさるか','整数リテラル'),('実行：何が計算され、何が表示されるか','360'),('考え方を確認','分類する観点が違います')]:
            summary=prose.locator('summary').filter(has_text=label)
            assert summary.count()==1,(width,label,summary.count())
            fold=summary.locator('..')
            assert not fold.evaluate('(x)=>x.open'),(width,label)
            summary.click()
            assert fold.evaluate('(x)=>x.open') and expected in fold.inner_text(),(width,label)
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2'),(width,label)
            summary.click()
            assert not fold.evaluate('(x)=>x.open')
        link=prose.locator('a[href="#lesson/2.5.1"]')
        assert link.count()>=1
        link.first.click()
        page.wait_for_function("()=>location.hash==='#lesson/2.5.1' && document.querySelector('#lesson h1')?.textContent.includes('字句・構文・実行')")
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
        assert not errors,(width,errors)
        page.close()
    browser.close()
print('R7 isolated heritage browser: three-view disclosures, optional self-explanation and archive link at four widths.')
