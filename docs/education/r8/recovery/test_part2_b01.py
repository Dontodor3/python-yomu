"""End-to-end PC (1280px) & Mobile (393px) verification for Part II B01 (3-tier vertical unit)."""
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

        # --- Desktop 1280px ---
        ctx = browser.new_context(viewport={"width": 1280, "height": 840})
        page = ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(url)
        page.wait_for_selector("#remix-toc-toggle")

        # 1. Sidebar Part II B01 badge & navigation
        page.locator('.remix-part[data-part="B"] > summary').click()
        part_b_text = page.locator('.remix-part[data-part="B"] > summary').inner_text()
        assert "第Ⅱ部" in part_b_text and "第1〜2章" in part_b_text, part_b_text

        # 2. Tier 1: B01 1.1 computer-system
        page.evaluate("() => { location.hash = '#b01/computer-system'; }")
        page.wait_for_selector("#sec-computer-system figure.remix-figure svg")
        assert page.locator(".r8-b01-widget").is_visible()
        # Click process-sim buttons and verify RAM isolation & SSD immutability + persistence
        page.get_by_role("button", name="プロセス①を +1 実行", exact=True).click()
        grid_txt = page.locator(".r8-b01-grid").inner_text()
        assert "count = 5" in grid_txt and "count = 4" in grid_txt, grid_txt
        page.get_by_role("button", name="①の結果を data.txt へ保存", exact=True).click()
        assert "saved = 5" in page.locator(".r8-b01-grid").inner_text()
        page.get_by_role("button", name="両プロセスを終了して再起動", exact=True).click()
        assert page.locator("#sec-computer-system figure.remix-figure svg").count() == 4
        assert page.locator("#live-python").is_visible()
        assert "os.getpid()" in page.locator("#live-code").input_value() or "実行状態" in page.locator("#live-example").inner_text()
        assert page.evaluate("() => document.documentElement.scrollWidth <= window.innerWidth + 1")
        page.screenshot(path=str(out / "b01-1280-lesson.png"))

        # 3. Tier 1: B01 1.2 paths
        page.evaluate("() => { location.hash = '#b01/paths'; }")
        page.wait_for_selector("#sec-paths figure.remix-figure svg")
        assert page.locator("#b01-cwd-select").is_visible()
        page.locator("#b01-cwd-select").select_option("/work")
        page.locator("#b01-path-select").select_option("data/sales.csv")
        assert "FileNotFoundError" in page.locator(".r8-b01-output").inner_text()
        page.locator("#b01-cwd-select").select_option("/work/shop")
        page.locator("#b01-path-select").select_option("../trial/data/sales.csv")
        assert "/work/trial/data/sales.csv" in page.locator(".r8-b01-output").inner_text()
        page.locator("#b01-cwd-select").select_option("/work")
        page.locator("#b01-base-select").select_option("file")
        page.locator("#b01-path-select").select_option("data/sales.csv")
        assert "/work/shop/data/sales.csv" in page.locator(".r8-b01-output").inner_text()
        page.locator("#b01-path-select").select_option("../../secret.txt")
        assert "パストラバーサル" in page.locator(".r8-b01-output").inner_text()
        assert page.locator("#sec-paths figure.remix-figure svg").count() == 4
        assert page.locator("#live-python").is_visible()
        assert page.evaluate("() => document.documentElement.scrollWidth <= window.innerWidth + 1")

        # 4. Tier 2: B01-check (6 integrated 4-option questions + review round-trip with answer preservation)
        page.evaluate("() => { location.hash = '#b01-check'; }")
        page.wait_for_selector("#B01-Q6", state="attached")
        assert page.locator("section.exercise").count() == 6
        assert not page.locator("#B01-Q6").is_visible(), "B01-Q6 optional should be collapsed by default"
        page.locator("details.remix-optional-bank > summary").first.click()
        page.wait_for_selector("#B01-Q6", state="visible")
        for qi in range(1, 7):
            assert page.locator(f"#B01-Q{qi} .option").count() == 4, f"B01-Q{qi} must have 4 options"
        q6 = page.locator("#B01-Q6")
        q6.locator(".answer-option").nth(0).click()  # choose wrong answer intentionally
        fb_before = q6.locator(".feedback").inner_text()
        assert "パストラバーサル" in fb_before, fb_before
        assert page.evaluate("() => document.documentElement.scrollWidth <= window.innerWidth + 1")
        page.screenshot(path=str(out / "b01-1280-check.png"))
        # Jump to review section and return
        q6.locator(".remix-review-links button").first.click()
        page.wait_for_selector("#recovery-back")
        page.locator("#recovery-back").click()
        page.wait_for_selector("#B01-Q6", state="attached")
        if not page.locator("#B01-Q6").is_visible():
            page.locator("details.remix-optional-bank > summary").first.click()
        page.wait_for_selector("#B01-Q6", state="visible")
        assert page.locator("#B01-Q6 .feedback").inner_text() == fb_before

        # 5. Tier 3: SUP-B01 (nav.r8-detail-toc MUST be position: static + 4 topics + return links)
        page.evaluate("() => { location.hash = '#b01-supp'; }")
        page.wait_for_selector("nav.r8-detail-toc")
        toc_pos = page.locator("nav.r8-detail-toc").evaluate("el => getComputedStyle(el).position")
        assert toc_pos == "static", f"Expected static TOC, got {toc_pos}"
        assert page.locator(".r8-detail-topic").count() == 4
        assert page.locator("#supp-ai-path-audit svg").count() == 1
        assert page.evaluate("() => document.documentElement.scrollWidth <= window.innerWidth + 1")
        page.screenshot(path=str(out / "b01-1280-supp.png"))
        page.locator("#supp-os-paths-encoding .r8-detail-links button").first.click()
        page.wait_for_selector("#sec-paths")

        assert not errors, ("B01 1280 errors", errors)
        ctx.close()
        print("PASS B01 desktop 1280px (3-tier: 1.1/1.2 widgets+runner, 6-Q check+round-trip, 4-topic static-TOC supplement)")

        # --- Mobile 393px ---
        ctx = browser.new_context(viewport={"width": 393, "height": 844})
        page = ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(url)
        page.wait_for_selector("#remix-toc-toggle")
        for h, shot in [("#b01/paths", "b01-393-paths.png"), ("#b01-check", None), ("#b01-supp", "b01-393-supp.png")]:
            page.evaluate("(hh) => { location.hash = hh; }", h)
            page.wait_for_timeout(180)
            ok = page.evaluate("() => document.documentElement.scrollWidth <= window.innerWidth + 1")
            assert ok, f"393px horizontal overflow on {h}"
            if h == "#b01-supp":
                assert page.locator("nav.r8-detail-toc").evaluate("el => getComputedStyle(el).position") == "static"
            if shot:
                page.screenshot(path=str(out / shot))
        assert not errors, ("B01 393 errors", errors)
        ctx.close()
        browser.close()
        print("PASS B01 mobile 393px (zero overflow on 1.2/check/supp, static TOC)")

if __name__ == "__main__":
    main()
