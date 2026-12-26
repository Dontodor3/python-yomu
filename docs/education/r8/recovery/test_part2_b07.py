"""End-to-end PC (1280px) & Mobile (393px) verification for Part II B07 (3-tier vertical unit)."""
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
        page.goto(url, wait_until="domcontentloaded")
        page.wait_for_selector("#remix-toc-toggle")

        sections = [
            ("#p2/B07/algorithm", "7.1", "b07-71-svg.png"),
            ("#p2/B07/correctness", "7.2", None),
            ("#p2/B07/search", "7.3", "b07-73-svg.png"),
            ("#p2/B07/sort", "7.4", "b07-74-svg.png"),
            ("#p2/B07/complexity", "7.5", "b07-75-svg.png"),
            ("#p2/B07/measure", "7.6", None),
            ("#p2/B07/algo-check", "7.7", None),
            ("#p2/B07/performance", "7.8", "b07-78-svg.png"),
        ]
        for h, label, shot in sections:
            page.evaluate("(hh) => { location.hash = hh; }", h)
            page.wait_for_timeout(160)
            assert "第Ⅱ部 第7章" in page.locator("#count").inner_text()
            info = page.evaluate("""() => {
                const prose = document.querySelector('#lesson-prose');
                const btns = prose ? [...prose.querySelectorAll('button.term[data-term]')] : [];
                const inH = prose ? prose.querySelectorAll('h1 button.term, h2 button.term, h3 button.term').length : 0;
                const svgs = prose ? prose.querySelectorAll('figure.remix-figure svg').length : 0;
                const p2 = btns.filter(b => b.dataset.term.startsWith('p2_')).map(b => b.dataset.term);
                return { count: btns.length, inH, svgs, p2 };
            }""")
            assert info["count"] >= 3, (label, info)
            assert info["inH"] == 0, (label, info)
            assert info["svgs"] >= 1, (label, info)
            print(f"  B07 {label}: {info['count']} terms, {info['svgs']} SVG, p2={info['p2']}")
            if h == "#p2/B07/complexity":
                page.get_by_role("button", name="n = 100,000", exact=True).click()
                assert "100,000" in page.locator(".r8-b01-output").first.inner_text()
                page.get_by_role("button", name="事例B 未整列・100回検索", exact=True).click()
                page.get_by_role("button", name="1回だけ set 化または整列+bisect", exact=True).click()
                assert "判定OK" in page.locator(".r8-b01-output").nth(1).inner_text()
                page.locator(".r8-b01-widget").scroll_into_view_if_needed()
                page.screenshot(path=str(out / "b07-1280-complexity-lab.png"))
            elif h == "#p2/B07/performance":
                page.get_by_role("button", name="has_dup_slow を seen=set() へ変更", exact=True).click()
                assert "判定OK" in page.locator(".r8-b01-output").first.inner_text()
                page.locator(".r8-b01-widget").scroll_into_view_if_needed()
                page.screenshot(path=str(out / "b07-1280-profile-lab.png"))
            if shot:
                page.locator("#lesson-prose figure.remix-figure").first.scroll_into_view_if_needed()
                page.screenshot(path=str(out / shot))

        # Verify 2-tier modal on new B07 terms (p2_timsort, p2_amdahls_law)
        for h, tid, expected in [
            ("#p2/B07/sort", "p2_timsort", "Tim Peters"),
            ("#p2/B07/performance", "p2_amdahls_law", "1 / ((1 - p)"),
        ]:
            page.evaluate("(hh) => { location.hash = hh; }", h)
            page.wait_for_timeout(140)
            btn = page.locator(f"#lesson-prose button.term[data-term='{tid}']").first
            assert btn.count() == 1, f"Missing {tid} on {h}"
            btn.click()
            page.wait_for_selector("dialog[open], #dictionary[open]")
            brief = page.locator("#dictionary .definition").inner_text().strip()
            page.locator("button[data-dict-face='full']").click()
            page.wait_for_timeout(80)
            full = page.locator("#dictionary").inner_text().strip()
            assert brief != full and expected in full, (tid, brief, full)
            page.keyboard.press("Escape")
            page.wait_for_timeout(80)
            print(f"  PASS 2-tier modal for {tid}")

        # Chapter Check (6 x 4-option + round-trip)
        page.evaluate("() => { location.hash = '#p2-check/B07'; }")
        page.wait_for_selector("#B07-Q6", state="attached")
        assert page.locator("section.exercise").count() == 6
        assert not page.locator("#B07-Q6").is_visible(), "B07-Q6 optional should be collapsed by default"
        page.locator("details.remix-optional-bank > summary").first.click()
        page.wait_for_selector("#B07-Q6", state="visible")
        for qi in range(1, 7):
            assert page.locator(f"#B07-Q{qi} .answer-option").count() == 4
        page.locator("#B07-Q6 .answer-option").nth(1).click()
        fb6 = page.locator("#B07-Q6 .feedback").inner_text()
        assert "正解" in fb6
        page.locator("#B07-Q6 .remix-review-links button").first.click()
        page.wait_for_selector("#recovery-back")
        page.locator("#recovery-back").click()
        page.wait_for_selector("#B07-Q6", state="attached")
        if not page.locator("#B07-Q6").is_visible():
            page.locator("details.remix-optional-bank > summary").first.click()
        page.wait_for_selector("#B07-Q6", state="visible")
        assert page.locator("#B07-Q6 .feedback").inner_text() == fb6

        # Supplement (static TOC + 4 topics + 1 SVG)
        page.evaluate("() => { location.hash = '#p2-supp/B07'; }")
        page.wait_for_selector("nav.r8-detail-toc")
        assert page.locator("nav.r8-detail-toc").evaluate("el => getComputedStyle(el).position") == "static"
        assert page.locator(".r8-detail-topic").count() == 4
        assert page.locator(".r8-detail-topic figure.remix-figure svg").count() == 1
        page.locator(".r8-detail-topic figure.remix-figure").first.scroll_into_view_if_needed()
        page.screenshot(path=str(out / "b07-1280-supp-svg.png"))

        assert not errors, ("B07 1280 errors", errors)
        ctx.close()
        print("PASS B07 desktop 1280px (8 SVGs+supp, 2 labs, 2-tier modals, 6x4-opt, round-trip, static TOC)")

        # Mobile 393px
        ctx = browser.new_context(viewport={"width": 393, "height": 844})
        page = ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(url, wait_until="domcontentloaded")
        page.wait_for_selector("#remix-toc-toggle")
        all_hashes = [s[0] for s in sections] + ["#p2-check/B07", "#p2-supp/B07"]
        for h in all_hashes:
            page.evaluate("(hh) => { location.hash = hh; }", h)
            page.wait_for_timeout(150)
            ov = page.evaluate("() => ({ sw: document.documentElement.scrollWidth, iw: window.innerWidth })")
            assert ov["sw"] <= ov["iw"] + 1, (h, ov)
            if h == "#p2/B07/complexity":
                page.screenshot(path=str(out / "b07-393-complexity.png"))
            elif h == "#p2-supp/B07":
                page.screenshot(path=str(out / "b07-393-supp.png"))
        assert not errors, ("B07 393 errors", errors)
        ctx.close()
        browser.close()
        print("PASS B07 mobile 393px (zero overflow across all 10 pages)")

if __name__ == "__main__":
    main()
