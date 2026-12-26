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

        # --- B02 (2.1 Shell Lab & 2.2 PATH/venv Collision Lab) ---
        page.evaluate("() => { location.hash = '#p2/B02/terminal'; }")
        page.wait_for_selector("#sec-terminal figure.remix-figure svg")
        assert page.locator("#sec-terminal figure.remix-figure svg").count() == 3
        assert "第Ⅱ部 第2章" in page.locator("#count").inner_text()
        page.locator(".r8-git-cmd-input").fill("cd shop")
        page.get_by_role("button", name="実行", exact=True).click()
        page.get_by_role("button", name="python sales.py > out.txt", exact=True).click()
        page.get_by_role("button", name="python sales.py --bad 2> err.log", exact=True).click()
        page.get_by_role("button", name="echo $?", exact=True).click()
        assert page.locator(".r8-git-mission.is-done").count() == 2, "Expected both Shell lab missions completed"
        page.locator(".r8-b01-widget").first.scroll_into_view_if_needed()
        page.screenshot(path=str(out / "b02-1280-shell-lab.png"))

        page.evaluate("() => { location.hash = '#p2/B02/env'; }")
        page.wait_for_selector("#sec-env figure.remix-figure svg")
        assert page.locator("#sec-env figure.remix-figure svg").count() == 3
        page.get_by_role("button", name="案件A / .venv を有効化", exact=True).click()
        page.get_by_role("button", name="素の pip install requests==2.32（ズレ罠）", exact=True).click()
        assert "罠！" in page.locator(".r8-b01-widget").nth(1).locator(".r8-b01-output").inner_text()
        page.get_by_role("button", name="python -m pip install requests==2.32", exact=True).click()
        page.get_by_role("button", name="実行: 案件A（2.32必要）", exact=True).click()
        assert "成功！" in page.locator(".r8-b01-widget").nth(1).locator(".r8-b01-output").inner_text()
        page.get_by_role("button", name="案件B / .venv を有効化", exact=True).click()
        page.get_by_role("button", name="python -m pip install requests==2.28", exact=True).click()
        page.get_by_role("button", name="実行: 案件B（2.28必要）", exact=True).click()
        assert "成功！" in page.locator(".r8-b01-widget").nth(1).locator(".r8-b01-output").inner_text()
        page.locator(".r8-b01-widget").nth(1).scroll_into_view_if_needed()
        page.screenshot(path=str(out / "b02-1280-venv-lab.png"))

        # --- B02 2.3 import-sim & 2.4 pip-audit-sim ---
        page.evaluate("() => { location.hash = '#p2/B02/packages'; }")
        page.wait_for_selector("#sec-packages figure.remix-figure svg")
        assert page.locator("#sec-packages figure.remix-figure svg").count() == 2
        page.get_by_role("button", name="import json（同名json.py衝突）", exact=True).click()
        assert "AttributeError" in page.locator(".r8-b01-widget").first.locator(".r8-b01-output").inner_text()
        page.locator(".r8-b01-widget").first.scroll_into_view_if_needed()
        page.screenshot(path=str(out / "b02-1280-import-lab.png"))

        page.evaluate("() => { location.hash = '#p2/B02/install'; }")
        page.wait_for_selector("#sec-install figure.remix-figure svg")
        assert page.locator("#sec-install figure.remix-figure svg").count() == 2
        page.get_by_role("button", name="差し戻し：標準混入／素のpip", exact=True).click()
        assert "正解" in page.locator(".r8-b01-widget").nth(1).locator(".r8-b01-output").inner_text()
        page.get_by_role("button", name="提案② 怪しいパッケージ名", exact=True).click()
        page.get_by_role("button", name="差し戻し：実在・配布元の未確認", exact=True).click()
        page.get_by_role("button", name="提案③ 管理者権限＋全体破壊", exact=True).click()
        page.get_by_role("button", name="差し戻し：sudo／全体環境破壊", exact=True).click()
        assert "3/3件" in page.locator(".r8-b01-widget").nth(1).inner_text()
        page.locator(".r8-b01-widget").nth(1).scroll_into_view_if_needed()
        page.screenshot(path=str(out / "b02-1280-pip-audit.png"))

        page.evaluate("() => { location.hash = '#p2-check/B02'; }")
        page.wait_for_selector("#B02-Q6", state="attached")
        assert page.locator("section.exercise").count() == 6
        assert not page.locator("#B02-Q6").is_visible(), "B02-Q6 optional should be collapsed by default"
        page.locator("details.remix-optional-bank > summary").first.click()
        page.wait_for_selector("#B02-Q6", state="visible")
        for qi in range(1, 7):
            assert page.locator(f"#B02-Q{qi} .option").count() == 4, f"B02-Q{qi} must have 4 options"
        page.locator("#B02-Q6 .answer-option").nth(1).click()
        fb2 = page.locator("#B02-Q6 .feedback").inner_text()
        assert "正解" in fb2 and "標準ライブラリ" in fb2
        page.locator("#B02-Q6 .remix-review-links button").first.click()
        page.wait_for_selector("#recovery-back")
        page.locator("#recovery-back").click()
        page.wait_for_selector("#B02-Q6", state="attached")
        if not page.locator("#B02-Q6").is_visible():
            page.locator("details.remix-optional-bank > summary").first.click()
        page.wait_for_selector("#B02-Q6", state="visible")
        assert page.locator("#B02-Q6 .feedback").inner_text() == fb2

        page.evaluate("() => { location.hash = '#p2-supp/B02'; }")
        page.wait_for_selector("nav.r8-detail-toc")
        assert page.locator("nav.r8-detail-toc").evaluate("el => getComputedStyle(el).position") == "static"
        assert page.locator(".r8-detail-topic").count() == 4
        assert page.locator("#supp-ai-install-audit svg").count() == 1
        assert page.evaluate("() => document.documentElement.scrollWidth <= window.innerWidth + 1")

        # --- B03 (3.1 Command Lab & 3.2 Live Graph + Conflict Resolution Lab) ---
        page.evaluate("() => { location.hash = '#p2/B03/git-basics'; }")
        page.wait_for_selector("#sec-git-basics figure.remix-figure svg")
        assert page.locator("#sec-git-basics figure.remix-figure svg").count() == 2
        assert "第Ⅱ部 第3章" in page.locator("#count").inner_text()
        page.screenshot(path=str(out / "b03-1280-basics-svg.png"))

        # Test typed command + buttons + both missions in 4-Area Command Lab
        page.get_by_role("button", name="作成: .env (秘密キー)", exact=True).click()
        page.get_by_role("button", name=".gitignore に .env を登録", exact=True).click()
        page.get_by_role("button", name="編集: price_calc.py を120円に", exact=True).click()
        page.locator(".r8-git-cmd-input").fill("git add price_calc.py")
        page.get_by_role("button", name="実行", exact=True).click()
        page.get_by_role("button", name="編集: price_calc.py を150円に", exact=True).click()
        page.get_by_role("button", name="git diff --staged", exact=True).click()
        page.get_by_role("button", name='git commit -m "単価更新"', exact=True).click()
        page.get_by_role("button", name="git push", exact=True).click()
        assert page.locator(".r8-git-mission.is-done").count() == 2, "Expected both Git lab missions completed"
        assert "漏洩" not in page.locator(".r8-b01-grid").inner_text()
        page.locator(".r8-b01-widget").scroll_into_view_if_needed()
        page.screenshot(path=str(out / "b03-1280-stage-lab.png"))

        page.evaluate("() => { location.hash = '#p2/B03/git-branch'; }")
        page.wait_for_selector("#sec-git-branch figure.remix-figure svg")
        assert page.locator("#sec-git-branch figure.remix-figure svg").count() == 2
        # Trigger real 3-way merge conflict!
        page.get_by_role("button", name="git switch -c trial", exact=True).click()
        page.get_by_role("button", name="commit（現在ブランチ）", exact=True).click()
        assert "無傷" in page.locator(".r8-b01-output").inner_text()
        page.get_by_role("button", name="git switch main", exact=True).click()
        page.get_by_role("button", name="commit（現在ブランチ）", exact=True).click()
        page.get_by_role("button", name="git merge trial", exact=True).click()
        assert page.locator(".r8-git-conflict-box").is_visible(), "Conflict editor must appear"
        page.locator(".r8-git-conflict-box").scroll_into_view_if_needed()
        page.screenshot(path=str(out / "b03-1280-branch-conflict.png"))
        # Try leaving markers -> SyntaxError warning!
        page.get_by_role("button", name="印を残したまま commit を試す（失敗例）", exact=True).click()
        assert "SyntaxError" in page.locator(".r8-b01-output").inner_text()
        # Resolve cleanly -> MC commit!
        page.get_by_role("button", name="印を削除し仕様どおり >= 1000 で解消", exact=True).click()
        assert not page.locator(".r8-git-conflict-box").is_visible()
        assert "MC" in page.locator(".r8-git-graph-wrap svg").inner_html()

        # --- B03 3.3 env-diag-sim ---
        page.evaluate("() => { location.hash = '#p2/B03/env-check'; }")
        page.wait_for_selector("#sec-env-check figure.remix-figure svg")
        page.get_by_role("button", name="sys.executable（Python実体）", exact=True).click()
        page.get_by_role("button", name="git status", exact=True).click()
        page.get_by_role("button", name="仮想環境 (.venv) を有効化し、.venv 内の python で実行する", exact=True).click()
        assert "正解" in page.locator(".r8-b01-output").last.inner_text()
        page.locator(".r8-b01-widget").scroll_into_view_if_needed()
        page.screenshot(path=str(out / "b03-1280-diag-lab.png"))

        # --- B03 3.4 diff-audit-sim ---
        page.evaluate("() => { location.hash = '#p2/B03/review-diff'; }")
        page.wait_for_selector("#sec-review-diff figure.remix-figure svg")
        page.get_by_role("button", name="差し戻し：境界バグ", exact=True).click()
        assert "正解" in page.locator(".r8-b01-output").last.inner_text()
        page.get_by_role("button", name="差分② payment.py（検証削除）", exact=True).click()
        page.get_by_role("button", name="差し戻し：例外/検証の削除", exact=True).click()
        page.get_by_role("button", name="差分③ config.py（秘密情報）", exact=True).click()
        page.get_by_role("button", name="差し戻し：秘密情報の混入", exact=True).click()
        assert "3/3件" in page.locator(".r8-b01-widget").inner_text()
        page.locator(".r8-b01-widget").scroll_into_view_if_needed()
        page.screenshot(path=str(out / "b03-1280-diff-lab.png"))

        page.evaluate("() => { location.hash = '#p2-check/B03'; }")
        page.wait_for_selector("#B03-Q6")
        assert page.locator("#lesson-prose section.exercise").count() == 6
        for qi in range(1, 7):
            assert page.locator(f"#B03-Q{qi} .option").count() == 4, f"B03-Q{qi} must have 4 options"
        page.locator("#B03-Q5 .answer-option").nth(1).click()
        assert "正解" in page.locator("#B03-Q5 .feedback").inner_text()
        page.locator("#B03-Q5 .remix-review-links button").first.click()
        page.wait_for_selector("#recovery-back")
        page.locator("#recovery-back").click()
        page.wait_for_selector("#B03-Q5")
        assert "正解" in page.locator("#B03-Q5 .feedback").inner_text()
        page.screenshot(path=str(out / "b03-1280-check.png"))

        page.evaluate("() => { location.hash = '#p2-supp/B03'; }")
        page.wait_for_selector("nav.r8-detail-toc")
        assert page.locator("nav.r8-detail-toc").evaluate("el => getComputedStyle(el).position") == "static"
        assert page.locator(".r8-detail-topic").count() == 4
        assert page.locator("#supp-diff-review svg").count() == 1
        page.screenshot(path=str(out / "b03-1280-supp.png"))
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
            ("#p2/B02/packages", "b02-393-packages.png"),
            ("#p2-supp/B02", "b02-393-supp.png"),
            ("#p2/B03/git-basics", "b03-393-basics.png"),
            ("#p2/B03/git-branch", "b03-393-branch.png"),
            ("#p2/B03/env-check", "b03-393-diag.png"),
            ("#p2/B03/review-diff", "b03-393-diff.png"),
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
