"""End-to-end PC (1280px) & Mobile (393px) verification for Part II B04–B06 (3-tier vertical units)."""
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

        # B04
        page.evaluate("() => { location.hash = '#p2/B04/tradeoffs'; }")
        page.wait_for_selector(".r8-b01-widget")
        assert "B04（3段構成）" in page.locator("#count").inner_text()
        page.get_by_role("button", name="複数表の関連検索・安全な更新", exact=True).click()
        assert "SQLite" in page.locator(".r8-b01-output").inner_text()
        page.screenshot(path=str(out / "b04-1280-tradeoffs.png"))

        page.evaluate("() => { location.hash = '#p2-check/B04'; }")
        page.wait_for_selector("#B04-Q6")
        assert page.locator("#lesson-prose section.exercise").count() == 6

        page.evaluate("() => { location.hash = '#p2-supp/B04'; }")
        page.wait_for_selector("nav.r8-detail-toc")
        assert page.locator("nav.r8-detail-toc").evaluate("el => getComputedStyle(el).position") == "static"
        assert page.locator(".r8-detail-topic").count() == 4

        # B05
        page.evaluate("() => { location.hash = '#p2/B05/refactor'; }")
        page.wait_for_selector("#sec-refactor figure.remix-figure svg")
        assert "B05（3段構成）" in page.locator("#count").inner_text()
        page.get_by_role("button", name="③ 共通関数へ抽出", exact=True).click()
        assert "with_tax" in page.locator(".r8-b01-output").inner_text()
        page.screenshot(path=str(out / "b05-1280-refactor.png"))

        page.evaluate("() => { location.hash = '#p2-check/B05'; }")
        page.wait_for_selector("#B05-Q6")
        assert page.locator("#lesson-prose section.exercise").count() == 6

        page.evaluate("() => { location.hash = '#p2-supp/B05'; }")
        page.wait_for_selector("nav.r8-detail-toc")
        assert page.locator("nav.r8-detail-toc").evaluate("el => getComputedStyle(el).position") == "static"
        assert page.locator(".r8-detail-topic").count() == 4

        # B06
        page.evaluate("() => { location.hash = '#p2/B06/test-quality'; }")
        page.wait_for_selector(".r8-b01-widget")
        assert "B06（3段構成）" in page.locator("#count").inner_text()
        page.get_by_role("button", name="境界テスト（4999 / 5000 / 6000円）", exact=True).click()
        assert "FAIL" in page.locator(".r8-b01-output").inner_text()
        page.screenshot(path=str(out / "b06-1280-test-quality.png"))

        page.evaluate("() => { location.hash = '#p2-check/B06'; }")
        page.wait_for_selector("#B06-Q6")
        assert page.locator("#lesson-prose section.exercise").count() == 6
        page.locator("#B06-Q6 .answer-option").nth(1).click()
        fb6 = page.locator("#B06-Q6 .feedback").inner_text()
        page.locator("#B06-Q6 .remix-review-links button").first.click()
        page.wait_for_selector("#recovery-back")
        page.locator("#recovery-back").click()
        page.wait_for_selector("#B06-Q6")
        assert page.locator("#B06-Q6 .feedback").inner_text() == fb6

        page.evaluate("() => { location.hash = '#p2-supp/B06'; }")
        page.wait_for_selector("nav.r8-detail-toc")
        assert page.locator("nav.r8-detail-toc").evaluate("el => getComputedStyle(el).position") == "static"
        assert page.locator(".r8-detail-topic").count() == 4
        assert not errors, ("B04-B06 1280 errors", errors)
        ctx.close()
        print("PASS B04–B06 desktop 1280px (widgets, 6-Q checks, round-trip, static TOC)")

        # Mobile 393px
        ctx = browser.new_context(viewport={"width": 393, "height": 844})
        page = ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(url)
        page.wait_for_selector("#remix-toc-toggle")
        for h, shot in [
            ("#p2/B05/refactor", "b05-393-refactor.png"),
            ("#p2-supp/B05", None),
            ("#p2/B06/test-quality", "b06-393-test-quality.png"),
            ("#p2-supp/B06", "b06-393-supp.png"),
        ]:
            page.evaluate("(hh) => { location.hash = hh; }", h)
            page.wait_for_timeout(180)
            assert page.evaluate("() => document.documentElement.scrollWidth <= window.innerWidth + 1"), f"393px overflow on {h}"
            if "supp" in h:
                assert page.locator("nav.r8-detail-toc").evaluate("el => getComputedStyle(el).position") == "static"
            if shot:
                page.screenshot(path=str(out / shot))
        assert not errors, ("B04-B06 393 errors", errors)
        ctx.close()
        browser.close()
        print("PASS B04–B06 mobile 393px (zero overflow, static TOC)")

if __name__ == "__main__":
    main()
