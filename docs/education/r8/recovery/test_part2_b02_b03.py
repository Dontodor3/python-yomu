"""End-to-end PC (1280px) & Mobile (393px) verification for Part II B02 & B03 (3-tier vertical units)."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

def main():
    out = Path(sys.argv[1]).resolve()
    html_path = out / "python-yomu-remix.html"
    assert html_path.is_file(), html_path
    url = html_path.as_uri()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(viewport={"width": 1280, "height": 840})
        page = ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(url)
        page.wait_for_selector("#remix-toc-toggle")

        # --- B02 ---
        page.evaluate("() => { location.hash = '#p2/B02/terminal'; }")
        page.wait_for_selector("#sec-terminal figure.remix-figure svg")
        assert "B02（3段構成）" in page.locator("#count").inner_text()
        page.get_by_role("button", name="cd shop", exact=True).click()
        page.get_by_role("button", name="python main.py", exact=True).click()
        assert "集計結果: 480円" in page.locator(".r8-b01-output").inner_text()
        page.screenshot(path=str(out / "b02-1280-terminal.png"))

        page.evaluate("() => { location.hash = '#p2/B02/env'; }")
        page.wait_for_selector("#sec-env figure.remix-figure svg")
        page.get_by_role("button", name="案件B / .venv", exact=True).click()
        assert "requests == 2.28.1" in page.locator(".r8-b01-output").inner_text()

        page.evaluate("() => { location.hash = '#p2-check/B02'; }")
        page.wait_for_selector("#B02-Q6")
        assert page.locator("#lesson-prose section.exercise").count() == 6
        page.locator("#B02-Q6 .answer-option").first.click()
        fb2 = page.locator("#B02-Q6 .feedback").inner_text()
        assert "標準ライブラリ" in fb2
        page.locator("#B02-Q6 .remix-review-links button").first.click()
        page.wait_for_selector("#recovery-back")
        page.locator("#recovery-back").click()
        page.wait_for_selector("#B02-Q6")
        assert page.locator("#B02-Q6 .feedback").inner_text() == fb2

        page.evaluate("() => { location.hash = '#p2-supp/B02'; }")
        page.wait_for_selector("nav.r8-detail-toc")
        assert page.locator("nav.r8-detail-toc").evaluate("el => getComputedStyle(el).position") == "static"
        assert page.locator(".r8-detail-topic").count() == 4
        assert page.evaluate("() => document.documentElement.scrollWidth <= window.innerWidth + 1")

        # --- B03 ---
        page.evaluate("() => { location.hash = '#p2/B03/git-basics'; }")
        page.wait_for_selector("#sec-git-basics figure.remix-figure svg")
        assert "B03（3段構成）" in page.locator("#count").inner_text()
        page.get_by_role("button", name="① 編集して保存 (count=5)", exact=True).click()
        page.get_by_role("button", name="② git add", exact=True).click()
        page.get_by_role("button", name="③ git commit", exact=True).click()
        assert "ローカル履歴" in page.locator(".r8-b01-grid").inner_text()
        page.screenshot(path=str(out / "b03-1280-git.png"))

        page.evaluate("() => { location.hash = '#p2/B03/git-branch'; }")
        page.wait_for_selector("#sec-git-branch figure.remix-figure svg")
        page.get_by_role("button", name="trial へ切替", exact=True).click()
        page.get_by_role("button", name="コミット C を追加", exact=True).click()
        assert "無傷" in page.locator(".r8-b01-output").inner_text()

        page.evaluate("() => { location.hash = '#p2-check/B03'; }")
        page.wait_for_selector("#B03-Q6")
        assert page.locator("#lesson-prose section.exercise").count() == 6
        page.screenshot(path=str(out / "b03-1280-check.png"))

        page.evaluate("() => { location.hash = '#p2-supp/B03'; }")
        page.wait_for_selector("nav.r8-detail-toc")
        assert page.locator("nav.r8-detail-toc").evaluate("el => getComputedStyle(el).position") == "static"
        assert page.locator(".r8-detail-topic").count() == 4
        assert not errors, ("B02/B03 1280 errors", errors)
        ctx.close()
        print("PASS B02 & B03 desktop 1280px (widgets, 6-Q checks, round-trip, static TOC)")

        # --- Mobile 393px ---
        ctx = browser.new_context(viewport={"width": 393, "height": 844})
        page = ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(url)
        page.wait_for_selector("#remix-toc-toggle")
        for h, shot in [
            ("#p2/B02/env", "b02-393-env.png"),
            ("#p2-supp/B02", None),
            ("#p2/B03/git-basics", "b03-393-git.png"),
            ("#p2-supp/B03", "b03-393-supp.png"),
        ]:
            page.evaluate("(hh) => { location.hash = hh; }", h)
            page.wait_for_timeout(180)
            assert page.evaluate("() => document.documentElement.scrollWidth <= window.innerWidth + 1"), f"393px overflow on {h}"
            if "supp" in h:
                assert page.locator("nav.r8-detail-toc").evaluate("el => getComputedStyle(el).position") == "static"
            if shot:
                page.screenshot(path=str(out / shot))
        assert not errors, ("B02/B03 393 errors", errors)
        ctx.close()
        browser.close()
        print("PASS B02 & B03 mobile 393px (zero overflow, static TOC)")

if __name__ == "__main__":
    main()
