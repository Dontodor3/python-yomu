"""Verify Part II glossary linking & 2-tier dictionary modal in a real browser.

Usage:
  python docs/education/r8/recovery/test_part2_glossary.py <out_dir_with_html>
"""
from __future__ import annotations

import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path(sys.argv[1]).resolve()
HTML = OUT / "python-yomu-remix.html"
URL = HTML.as_uri()


def main() -> int:
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 820})
        errors: list[str] = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(URL, wait_until="domcontentloaded")
        page.wait_for_selector("#lesson h1")

        # 1. Check glossary links appear on Part II lesson pages
        targets = [
            ("#b01/computer-system", "B01 1.1"),
            ("#p2/B02/terminal", "B02 2.1"),
            ("#p2/B03/git-basics", "B03 3.1"),
            ("#p2/B03/git-branch", "B03 3.2"),
            ("#p2/B05/refactor", "B05 5.1"),
            ("#p2/B06/test-quality", "B06 6.2"),
        ]
        summary = []
        for h, label in targets:
            page.evaluate("(hash) => { location.hash = hash; }", h)
            page.wait_for_timeout(120)
            info = page.evaluate("""() => {
              const prose = document.querySelector('#lesson-prose');
              const btns = prose ? [...prose.querySelectorAll('button.term[data-term]')] : [];
              const ids = btns.map(b => b.dataset.term);
              const dupes = ids.filter((x, i) => ids.indexOf(x) !== i);
              const inHeadings = prose ? prose.querySelectorAll('h1 button.term, h2 button.term, h3 button.term').length : 0;
              return { count: btns.length, sample: btns.slice(0, 6).map(b => `${b.textContent}(${b.dataset.term})`), dupes, inHeadings };
            }""")
            assert info["count"] >= 3, f"{label} expected >=3 glossary links, got {info}"
            assert info["inHeadings"] == 0, f"{label} glossary link leaked into heading: {info}"
            summary.append(f"{label}: {info['count']} links {info['sample']}")

        # 2. Verify newly registered Part II term (.gitignore) opens 2-tier modal on B03 3.1
        page.evaluate("() => { location.hash = '#p2/B03/git-basics'; }")
        page.wait_for_timeout(150)
        gi_btn = page.locator("#lesson-prose button.term[data-term='p2_gitignore']").first
        assert gi_btn.count() == 1, "Expected clickable p2_gitignore link on B03 3.1"
        gi_btn.click()
        page.wait_for_selector("dialog[open], #dictionary[open]")
        page.wait_for_timeout(100)
        brief_text = page.locator("#dictionary .definition").inner_text().strip()
        assert len(brief_text) >= 40, f"Brief card text too short: {brief_text!r}"
        page.screenshot(path=str(OUT / "b03-glossary-modal.png"))

        # Switch to detailed definition tab
        page.locator("button[data-dict-face='full']").click()
        page.wait_for_timeout(100)
        full_text = page.locator("#dictionary").inner_text().strip()
        assert full_text != brief_text, "Full tab must differ from brief tab"
        assert "git rm --cached" in full_text, "Expected deep detail text for .gitignore"

        # Close dialog
        close_btn = page.locator("#dictionary button.close, #dictionary [data-close], #dict-close").first
        if close_btn.count():
            close_btn.click()
        else:
            page.keyboard.press("Escape")
        page.wait_for_timeout(80)

        # 3. Verify Part II supplement page also gets glossary links + static TOC
        page.evaluate("() => { location.hash = '#p2-supp/B03'; }")
        page.wait_for_timeout(150)
        sup_info = page.evaluate("""() => {
          const toc = document.querySelector('nav.r8-detail-toc');
          const pos = toc ? getComputedStyle(toc).position : 'missing';
          const btns = [...document.querySelectorAll('#lesson-prose button.term[data-term]')];
          return { tocPos: pos, count: btns.length, hasGitignore: btns.some(b => b.dataset.term === 'p2_gitignore'), sample: btns.slice(0, 6).map(b => `${b.textContent}(${b.dataset.term})`) };
        }""")
        assert sup_info["tocPos"] == "static", f"SUP-B03 nav.r8-detail-toc must be static, got {sup_info['tocPos']}"
        assert sup_info["count"] >= 5, f"SUP-B03 expected >=5 glossary links, got {sup_info}"

        assert not errors, f"JS errors during glossary test: {errors}"
        browser.close()

    print("PASS Part II glossary links & 2-tier modal:")
    for s in summary:
        print(" ", s)
    print(f"  SUP-B03: {sup_info['count']} links (tocPos={sup_info['tocPos']}) {sup_info['sample']}")
    print("  Verified p2_gitignore 2-tier tab switch (brief != full) & saved b03-glossary-modal.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
