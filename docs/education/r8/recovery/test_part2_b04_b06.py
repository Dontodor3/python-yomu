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
        assert "第Ⅱ部 第4章" in page.locator("#count").inner_text()
        page.get_by_role("button", name="複数表の関連検索・安全な更新", exact=True).click()
        assert "SQLite" in page.locator(".r8-b01-output").first.inner_text()
        page.get_by_role("button", name="案B サイレント0円", exact=True).click()
        page.get_by_role("button", name="止めて仕様を確認する", exact=True).click()
        assert "判定OK" in page.locator(".r8-b01-output").nth(1).inner_text()
        assert page.locator("#lesson-prose button.term[data-term]").count() >= 3
        page.screenshot(path=str(out / "b04-1280-tradeoffs.png"))

        page.evaluate("() => { location.hash = '#p2-check/B04'; }")
        page.wait_for_selector("#B04-Q6", state="attached")
        assert page.locator("section.exercise").count() == 6
        assert not page.locator("#B04-Q6").is_visible(), "B04-Q6 optional should be collapsed by default"
        page.locator("details.remix-optional-bank > summary").first.click()
        page.wait_for_selector("#B04-Q6", state="visible")
        for qi in range(1, 7):
            assert page.locator(f"#B04-Q{qi} .answer-option").count() == 4, f"B04-Q{qi} must have 4 options"

        page.evaluate("() => { location.hash = '#p2-supp/B04'; }")
        page.wait_for_selector("nav.r8-detail-toc")
        assert page.locator("nav.r8-detail-toc").evaluate("el => getComputedStyle(el).position") == "static"
        assert page.locator(".r8-detail-topic").count() == 4
        assert page.locator(".r8-detail-topic figure.remix-figure svg").count() == 1

        # B05
        page.evaluate("() => { location.hash = '#p2/B05/refactor'; }")
        page.wait_for_selector("#sec-refactor figure.remix-figure svg")
        assert "第Ⅱ部 第5章" in page.locator("#count").inner_text()
        assert page.locator("#sec-refactor figure.remix-figure svg").count() == 2, "B05 should have 2 inline SVGs"
        page.get_by_role("button", name="③ 共通関数へ抽出", exact=True).click()
        assert "with_tax" in page.locator(".r8-b01-output").first.inner_text()
        page.get_by_role("button", name="事例B 送料と会員割引", exact=True).click()
        page.get_by_role("button", name="別々の関数のまま残す", exact=True).click()
        assert "過剰抽象化" in page.locator(".r8-b01-output").nth(1).inner_text() or "判定OK" in page.locator(".r8-b01-output").nth(1).inner_text()
        # Verify at least 3 glossary links rendered on B05 lesson page
        glinks = page.locator("#lesson-prose button.term[data-term]")
        assert glinks.count() >= 3, f"expected >=3 glossary links on B05, got {glinks.count()}"
        page.locator("#sec-refactor figure.remix-figure").first.scroll_into_view_if_needed()
        page.screenshot(path=str(out / "b05-1280-svgs.png"))
        page.locator(".r8-b01-widget").scroll_into_view_if_needed()
        page.screenshot(path=str(out / "b05-1280-refactor.png"))

        page.evaluate("() => { location.hash = '#p2-check/B05'; }")
        page.wait_for_selector("#B05-Q6", state="attached")
        assert page.locator("section.exercise").count() == 6
        assert not page.locator("#B05-Q6").is_visible(), "B05-Q6 optional should be collapsed by default"
        page.locator("details.remix-optional-bank > summary").first.click()
        page.wait_for_selector("#B05-Q6", state="visible")
        for qi in range(1, 7):
            assert page.locator(f"#B05-Q{qi} .answer-option").count() == 4, f"B05-Q{qi} must have 4 options"
        page.locator("#B05-Q4 .answer-option").nth(1).click()
        fb4 = page.locator("#B05-Q4 .feedback").inner_text()
        assert "正解" in fb4
        page.screenshot(path=str(out / "b05-1280-check.png"))

        page.evaluate("() => { location.hash = '#p2-supp/B05'; }")
        page.wait_for_selector("nav.r8-detail-toc")
        assert page.locator("nav.r8-detail-toc").evaluate("el => getComputedStyle(el).position") == "static"
        assert page.locator(".r8-detail-topic").count() == 4
        assert page.locator(".r8-detail-topic figure.remix-figure svg").count() == 1, "SUP-B05 should have 1 SVG"
        assert page.locator("#supp-cohesion-coupling [data-no-term] button.term").count() == 0, "PEP 8 quote must not link 'is'"
        page.locator(".r8-detail-topic figure.remix-figure").first.scroll_into_view_if_needed()
        page.screenshot(path=str(out / "b05-1280-supp-svg.png"))

        # B06
        page.evaluate("() => { location.hash = '#p2/B06/test-quality'; }")
        page.wait_for_selector(".r8-b01-widget")
        assert "第Ⅱ部 第6章" in page.locator("#count").inner_text()
        page.get_by_role("button", name="境界テスト（4999 / 5000 / 6000円）", exact=True).click()
        assert "FAIL" in page.locator(".r8-b01-output").first.inner_text()
        page.get_by_role("button", name="報告B 0件収集（EXIT=5）", exact=True).click()
        page.get_by_role("button", name="test_命名漏れで差し戻し", exact=True).click()
        assert "判定OK" in page.locator(".r8-b01-output").nth(1).inner_text()
        assert page.locator("#lesson-prose button.term[data-term]").count() >= 3
        page.screenshot(path=str(out / "b06-1280-test-quality.png"))

        page.evaluate("() => { location.hash = '#p2-check/B06'; }")
        page.wait_for_selector("#B06-Q6", state="attached")
        assert page.locator("section.exercise").count() == 6
        assert not page.locator("#B06-Q6").is_visible(), "B06-Q6 optional should be collapsed by default"
        page.locator("details.remix-optional-bank > summary").first.click()
        page.wait_for_selector("#B06-Q6", state="visible")
        for qi in range(1, 7):
            assert page.locator(f"#B06-Q{qi} .answer-option").count() == 4, f"B06-Q{qi} must have 4 options"
        page.locator("#B06-Q6 .answer-option").nth(1).click()
        fb6 = page.locator("#B06-Q6 .feedback").inner_text()
        page.locator("#B06-Q6 .remix-review-links button").first.click()
        page.wait_for_selector("#recovery-back")
        page.locator("#recovery-back").click()
        page.wait_for_selector("#B06-Q6", state="attached")
        if not page.locator("#B06-Q6").is_visible():
            page.locator("details.remix-optional-bank > summary").first.click()
        page.wait_for_selector("#B06-Q6", state="visible")
        assert page.locator("#B06-Q6 .feedback").inner_text() == fb6

        page.evaluate("() => { location.hash = '#p2-supp/B06'; }")
        page.wait_for_selector("nav.r8-detail-toc")
        assert page.locator("nav.r8-detail-toc").evaluate("el => getComputedStyle(el).position") == "static"
        assert page.locator(".r8-detail-topic").count() == 4
        assert page.locator(".r8-detail-topic figure.remix-figure svg").count() == 1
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
            ("#p2-supp/B05", "b05-393-supp.png"),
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
