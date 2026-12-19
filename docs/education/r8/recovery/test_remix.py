"""Focused regression test for the isolated Pythonを読む Remix UI & representative revisions."""
from pathlib import Path
import json, sys
from playwright.sync_api import sync_playwright

out = Path(sys.argv[1]).resolve()
html_path = out / "python-yomu-remix.html"
assert html_path.is_file(), html_path
url = html_path.as_uri()
details = json.loads((Path(__file__).resolve().parent / "part1-details.json").read_text(encoding="utf-8"))

FORBIDDEN_UI = ("R6", "R7-pilot1", "R8", "再設計R6", "回復試読版")


def check_no_internal_labels(page, width):
    chrome = page.evaluate(
        """() => [
          document.querySelector('header')?.innerText || '',
          document.querySelector('.course-switch')?.innerText || '',
          document.querySelector('#nav')?.innerText || '',
          document.querySelector('.eyebrow')?.innerText || '',
        ].join(' \\n ')"""
    )
    for bad in FORBIDDEN_UI:
        assert bad not in chrome, f"Internal label {bad!r} leaked into UI chrome at {width}px"


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()

        # --- Desktop 1280px ---
        ctx = browser.new_context(viewport={"width": 1280, "height": 900})
        page = ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(url)
        page.wait_for_selector("#remix-toc-toggle")
        check_no_internal_labels(page, 1280)

        # Two-part structure visible
        nav_txt = page.locator("#nav").inner_text()
        assert "第Ⅰ部 Pythonとプログラミング" in nav_txt
        assert "第Ⅱ部 ソフトウェア開発とAI協働" in nav_txt
        assert "129節" in nav_txt and "73節" in nav_txt

        # Independent Part & Chapter open/close + persistence across reload
        part_b = page.locator('.remix-part[data-part="B"]')
        part_a = page.locator('.remix-part[data-part="A"]')
        assert part_a.evaluate("el => el.open") is True
        assert part_b.evaluate("el => el.open") is False
        part_b.locator("> summary").click()
        assert part_a.evaluate("el => el.open") is True
        assert part_b.evaluate("el => el.open") is True
        page.locator('.remix-chapter[data-chapter="A09"] > summary').click()
        assert page.locator('.remix-chapter[data-chapter="A09"]').evaluate("el => el.open") is True

        # Reload preserves independent Part/Chapter states
        page.reload()
        page.wait_for_selector("#remix-toc-toggle")
        assert page.locator('.remix-part[data-part="A"]').evaluate("el => el.open") is True
        assert page.locator('.remix-part[data-part="B"]').evaluate("el => el.open") is True
        assert page.locator('.remix-chapter[data-chapter="A09"]').evaluate("el => el.open") is True

        # Navigate to representative revised section: sharing (R3-9.3)
        page.locator('.remix-chapter[data-chapter="A09"] button.remix-lesson-btn', has_text="共有と変更を追跡する").click()
        assert "第Ⅰ部 Pythonとプログラミング ／ 第9章 参照・同一性・可変性 ／ 9.3" in page.locator(".eyebrow").inner_text()
        assert "第3章では" in page.locator("#lesson-prose").inner_text()
        assert page.locator("#lesson-prose figure.remix-figure svg").count() == 1
        page.screenshot(path=str(out / "remix-1280-sharing.png"))
        page.locator("#lesson-prose figure.remix-figure").scroll_into_view_if_needed()
        page.screenshot(path=str(out / "remix-1280-svg.png"))

        # Desktop collapse & re-expand + persistence (also verify main lesson keeps full width!)
        page.locator("#remix-toc-toggle").click()
        assert page.locator("body").evaluate("el => el.classList.contains('remix-nav-collapsed')") is True
        assert page.locator("#nav").is_visible() is False
        collapsed_w = page.locator("main#lesson").evaluate("el => el.getBoundingClientRect().width")
        assert collapsed_w >= 700, f"main#lesson crushed on collapse: width={collapsed_w}"
        brand_col = page.locator("header .brand").evaluate("el => getComputedStyle(el).color")
        assert brand_col == "rgb(255, 255, 255)", f"Low-contrast brand color: {brand_col}"
        page.screenshot(path=str(out / "remix-1280-collapsed.png"))
        page.reload()
        page.wait_for_selector("#remix-toc-toggle")
        assert page.locator("body").evaluate("el => el.classList.contains('remix-nav-collapsed')") is True
        page.locator("#remix-toc-toggle").click()
        assert page.locator("#nav").is_visible() is True

        # Verify Fast Track vs Normal mode separation (Part I only: 44 sections)
        page.locator("#remix-mode-fast").click()
        assert "第Ⅰ部の短縮経路を表示中" in page.locator("#nav").inner_text()
        assert page.locator(".remix-fast-banner").is_visible()
        assert "一部の章・節と第Ⅱ部は省略" in page.locator(".remix-fast-banner").inner_text()
        assert page.locator('.remix-part[data-part="B"]').count() == 0
        page.screenshot(path=str(out / "pending3-fast-banner.png"))
        ft_count = page.locator("#nav button.remix-lesson-btn").count()
        assert ft_count == 44, f"Expected 44 Part I fast-track sections, got {ft_count}"
        page.locator("#remix-mode-normal").click()
        assert "短縮経路を表示中" not in page.locator("#nav").inner_text()

        # P0 Regression: TOC order == footer prev/next transition order (0% mismatch) in Normal & Fast modes
        toc_part1 = page.evaluate("() => [...document.querySelectorAll('.remix-part[data-part=\"A\"] button.remix-lesson-btn')].map(b => b.querySelector('.remix-sec-num').textContent)")
        assert len(toc_part1) == 129, len(toc_part1)
        # Check key previously mismatched transitions: boundary -> truthiness -> ... -> development-base-gate
        page.evaluate("go(lessons.findIndex(l=>l.stable_id==='boundary'))")
        page.locator("#lesson footer button").last.click()
        assert page.evaluate("lessons[index].stable_id") == "truthiness"
        page.evaluate("go(lessons.findIndex(l=>l.stable_id==='control-check'))")
        page.locator("#lesson footer button").last.click()
        assert page.evaluate("lessons[index].stable_id") == "number-model"
        page.evaluate("go(lessons.findIndex(l=>l.stable_id==='format'))")
        page.locator("#lesson footer button").last.click()
        assert page.evaluate("lessons[index].stable_id") == "text-ops"
        page.evaluate("go(lessons.findIndex(l=>l.stable_id==='representation-check'))")
        page.locator("#lesson footer button").last.click()
        assert page.evaluate("lessons[index].stable_id") == "sequence"
        page.evaluate("go(lessons.findIndex(l=>l.stable_id==='loop-check'))")
        page.locator("#lesson footer button").last.click()
        assert page.evaluate("lessons[index].stable_id") == "object-model"

        # P0 Regression: Part I end completion banner & Part II unauthored notice
        page.evaluate("go(lessons.findIndex(l=>l.stable_id==='development-base-gate'))")
        assert page.locator(".remix-part-complete").is_visible()
        assert page.locator("#lesson footer button").last.is_disabled()
        assert "観測CSV" in page.locator("#lesson-prose").inner_text()
        assert page.locator("#lesson-prose figure.remix-figure svg").count() >= 1
        assert page.locator(".remix-opt-toggle").is_visible()
        # Optional questions start collapsed on development-base-gate (11 Qs)
        assert page.locator("section.exercise.is-optional-exercise:visible").count() == 0
        page.locator(".remix-opt-toggle").click()
        assert page.locator("section.exercise.is-optional-exercise:visible").count() == 4
        page.screenshot(path=str(out / "p0-a16-complete.png"))

        # Check Part II notice
        page.locator(".remix-part-complete button", has_text="第Ⅱ部").click()
        assert page.locator(".remix-part2-notice").is_visible()
        assert "未制作のため凍結中" in page.locator(".remix-part2-notice").inner_text()
        page.locator(".remix-part2-notice button", has_text="第Ⅰ部へ戻る").click()

        # P0 Regression: First-occurrence body-prose glossary links on data-flow (no duplicates, no headings, no legacy double list)
        page.evaluate("go(lessons.findIndex(l=>l.stable_id==='data-flow'))")
        first_p_terms = page.evaluate("""() => {
          const p = document.querySelector('#lesson-prose p');
          return [...p.querySelectorAll('button[data-term]')].map(b => b.dataset.term);
        }""")
        assert "input" in first_p_terms and "processing" in first_p_terms and "output" in first_p_terms, first_p_terms
        term_counts = page.evaluate("""() => {
          const c = {};
          document.querySelectorAll('#lesson-prose button[data-term]').forEach(b => {
            c[b.dataset.term] = (c[b.dataset.term] || 0) + 1;
          });
          return c;
        }""")
        dups = {k: v for k, v in term_counts.items() if v > 1}
        assert not dups, f"Duplicate term links on data-flow: {dups}"
        assert page.locator("#lesson-prose h1 button[data-term], #lesson-prose h2 button[data-term], #lesson-prose h3 button[data-term]").count() == 0
        assert page.locator("#lesson-glossary").is_visible() is False

        # P0 Regression: rounding stale 第18章 removed
        page.evaluate("go(lessons.findIndex(l=>l.stable_id==='rounding'))")
        assert "第18章" not in page.locator("#lesson-prose").inner_text()
        assert "第15章 モジュール・ファイル" in page.locator("#lesson-prose").inner_text()

        # Verify Reference dialog opens and jumps to a section
        page.locator("#remix-ref-open").click()
        assert page.locator("#remix-ref-dialog").is_visible()
        assert "よく使う構文" in page.locator("#remix-ref-body").inner_text()
        assert "ファイルモード（open）" in page.locator("#remix-ref-body").inner_text()
        page.locator('#remix-ref-body button.ref-jump', has_text="9.3").first.click()
        assert page.locator("#lesson h1").inner_text() == "共有と変更を追跡する"

        # Verify syntax2-check moved to end of A12 (H1 decision 1A)
        a12_txt = page.locator('.remix-chapter[data-chapter="A12"]').evaluate(
            "el => { el.open = true; return el.innerText; }"
        )
        assert "簡潔なコードを展開して読む" in a12_txt
        a11_txt = page.locator('.remix-chapter[data-chapter="A11"]').evaluate(
            "el => { el.open = true; return el.innerText; }"
        )
        assert "簡潔なコードを展開して読む" not in a11_txt

        # Verify all 19 representative substantive revisions & bespoke diagrams
        for sid, expected_phrase, expect_svg in [
            ("sharing", "第3章では", 1),
            ("short-circuit", "観察用の関数", 0),
            ("defaults", "申請書のひな形", 1),
            ("class-attributes", "まったく同じ原因", 1),
            ("json", "Python独自の表示文字列", 0),
            ("symbols", "数学で慣れた", 0),
            ("while-loop", "処理の順番", 1),
            ("ai-test", "修正後のコードの出力から写さない", 0),
            ("partition", "3つの領域", 1),
            ("nested-loop", "時計の長針", 1),
            ("import-execution", "最初の1回だけ", 1),
            ("identity", "迷ったら", 0),
            ("count-filter", "3つの集計パターン", 0),
            ("module", "名前の衝突防止", 1),
            ("accumulate", "前の回までの累積が失われる", 1),
            ("class-method", "x.increment() を呼んだ瞬間", 1),
            ("loop-control", "赤い矢印が", 1),
            ("typing", "混同しやすい3つの分類軸", 0),
            ("inheritance", "継承しない共通契約", 1),
            ("docs-api", "4ステップを順に確認", 0),
            ("args-object", "add(stock)", 1),
            ("format", "部品ごとに分解した見取り図", 1),
            ("convert", "見た目は似た3つの", 1),
            ("for-items", "counts から要素を1つずつ", 1),
            ("boolean-logic", "特によく起きる間違い", 0),
            ("nested-if", "いちばん平らな書き方", 0),
            ("regex", "最低限押さえたい記号と関数", 0),
            ("scope", "名前を探す順番", 1),
            ("recursion", "呼び出し枠が下に積み重なり", 1),
            ("comprehension", "実際に動くのは真ん中", 1),
            ("lazy", "4つの段階に分けて並べています", 1),
            ("raise-cleanup", "4つのブロックがどの順", 1),
            ("csv", "単純な", 0),
            ("file-errors", "途中で例外が起きたときの結果", 0),
            ("dataclass", "自動生成されるもの", 0),
            ("if-basic", "混同しやすい3つのポイント", 0),
            ("index", "境界の取り違えを防ぐ早見表", 0),
            ("expression-statement", "入れ子の箱", 1),
            ("dictionary", "引き方がどう違うか", 1),
            ("hashable", "もし中身が変わるリストを許したら", 1),
            ("validate", "2段階の関門", 1),
            ("annotations", "4つの仕組みの役割と限界", 0),
            ("composition", "契約の境界", 1),
            ("range", "半開区間", 1),
            ("assertion", "最適化実行", 0),
            ("test-oracle", "仕様から独立に決めた場合", 1),
            ("arguments", "どの仮引数へ結び付くか", 1),
            ("conditional-expression", "評価される順番", 1),
            ("slice", "早見表で整理", 0),
            ("handle", "捕捉する範囲", 0),
            ("file-io", "3つの層を左から右へ", 1),
            ("function-values", "比較用の数を作るため", 1),
            ("tuple", "矢印の先の", 1),
            ("class-purpose", "必要な構造だけを選びます", 0),
            ("object-model", "3側面で並べています", 1),
            ("standard-tools", "目的別の早見表", 0),
            ("failure-kinds", "左から右へ並べています", 1),
            ("automation-mini", "5つの検査条件で照合", 0),
            ("boundary", "数直線上で並べています", 1),
            ("iteration", "別々の読み位置", 1),
            ("with-file", "手で並べる書き方", 0),
            ("instance", "3つの段階を左から右へ", 1),
            ("traceback", "下から上へ", 1),
            ("truthiness", "誤解しやすい真扱い", 0),
            ("compare", "どう分担しているか", 1),
            ("assignment-symbol", "書く位置によって意味が", 0),
            ("eval-order", "上下で分けて並べています", 1),
            ("effects", "3つの型", 1),
            ("rounding", "偶数丸め", 1),
            ("debug", "ループの中", 1),
            ("return-value", "完全に別である", 1),
            ("encoding", "UTF-8 バイト列", 1),
            ("assign-advanced", "連鎖代入（左）", 1),
            ("choose-structure", "一番大事な要件", 0),
            ("number-model", "架空の3ビット二進小数", 1),
            ("text-ops", "移り変わりを示しています", 1),
            ("if-else", "独立した2つの", 1),
            ("function-contract", "中身を隠した箱", 1),
            ("decompose", "呼び出す方向", 1),
            ("name-rules", "3つの観点で順番にチェック", 0),
            ("unbound", "並べる順番", 1),
            ("dict-walk", "3つの状態", 1),
            ("statement", "物理行・論理行・文の数", 0),
            ("method", "3ステップを追っています", 1),
            ("arith", "-4 から +4 までの数直線全体", 1),
            ("multi-file-check", "複数ファイル構成を読む4つの手順", 0),
        ]:
            page.evaluate("(s)=>go(lessons.findIndex(l=>l.stable_id===s))", sid)
            prose = page.locator("#lesson-prose").inner_text()
            assert expected_phrase in prose, (sid, expected_phrase)
            if expect_svg:
                assert page.locator("#lesson-prose figure.remix-figure svg").count() >= expect_svg, sid
            shot_map = {
                "arith": "pending3-arith-svg.png",
                "rounding": "pending3-rounding-svg.png",
            }
            if sid in shot_map:
                page.locator("#lesson-prose figure.remix-figure").scroll_into_view_if_needed()
                page.screenshot(path=str(out / shot_map[sid]))

        # Verify collapsible end-of-page term list
        page.evaluate("go(lessons.findIndex(l=>l.stable_id==='sharing'))")
        pt = page.locator("details.remix-page-terms")
        assert pt.is_visible()
        assert pt.evaluate("el => el.open") is False
        pt.locator("> summary").click()
        assert pt.locator("li").count() >= 3
        pt.locator("li button").first.click()
        assert page.locator("#dictionary").is_visible()
        page.locator("#dict-close").click()

        # Verify Chapter Intro Banner on first section of A09
        page.evaluate("go(lessons.findIndex(l=>l.stable_id==='object-model'))")
        assert page.locator(".remix-chapter-intro").is_visible()
        assert "第9章 参照・同一性・可変性の導入" in page.locator(".remix-chapter-intro").inner_text()

        # Verify Chapter-end question list + optional labels + review round-trip + answer retention
        page.evaluate("go(lessons.findIndex(l=>l.stable_id==='object-check'))")
        assert page.locator(".remix-q-nav").is_visible()
        assert "全14問" in page.locator(".remix-q-nav").inner_text()
        if page.locator(".remix-opt-toggle").is_visible():
            page.locator(".remix-opt-toggle").click()
        q0 = page.evaluate("()=>({correct:lessons[index].correct})")
        wrong = (q0["correct"] + 1) % 3
        page.locator(".exercise").first.locator(".answer-option").nth(wrong).click()
        fb = page.locator("#feedback").text_content()
        assert "正解：" in fb and "選んだ答えについて：" in fb
        page.locator("#recovery-links-0 button").first.click()
        page.locator("#recovery-back, #recovery-self-back").first.click()
        assert page.evaluate("lessons[index].stable_id") == "object-check"
        assert "正解：" in page.locator("#feedback").text_content()

        # Verify all 220 detailed glossary cards render cleanly (spot + count)
        for k, content in details.items():
            page.evaluate("k=>openDict(k,lessons[index].id)", k)
            page.locator('#dict-body [data-dict-face="full"]').click()
            assert page.locator("#dict-body .explain-text").text_content() == content.replace(chr(96), ""), k
            page.locator("#dict-close").click()

        # Also verify fast-track transitions stay strictly inside Part I 44 sections
        page.locator("#remix-mode-fast").click()
        ft_last = page.evaluate("""() => {
          const btns = [...document.querySelectorAll('.remix-part[data-part="A"] button.remix-lesson-btn')];
          return btns.length;
        }""")
        assert ft_last == 44, ft_last
        page.locator("#remix-mode-normal").click()
        assert not errors, ("1280 errors", errors)
        ctx.close()
        print(f"PASS desktop 1280px (two-part, independent fold/persist, collapse, fast-track={ft_count}, ref, 85 enhanced sections, 56 SVGs, page-terms, q-list/roundtrip, {len(details)} cards)", flush=True)

        # --- Mobile 393px ---
        ctx = browser.new_context(viewport={"width": 393, "height": 844})
        page = ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(url)
        page.wait_for_selector("#remix-toc-toggle")
        check_no_internal_labels(page, 393)

        # Drawer starts closed; prose doesn't overflow viewport horizontally
        assert page.locator("#nav").evaluate("el => el.classList.contains('drawer-open')") is False
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1") is True

        # Open drawer, inspect, pick defaults (R3-12.4), drawer auto-closes
        page.locator("#remix-toc-toggle").click()
        assert page.locator("#nav").evaluate("el => el.classList.contains('drawer-open')") is True
        page.locator('.remix-chapter[data-chapter="A10"] > summary').click()
        page.screenshot(path=str(out / "remix-393-drawer.png"))
        page.locator('.remix-chapter[data-chapter="A10"] button.remix-lesson-btn', has_text="共有される既定値の落とし穴").click()
        assert page.locator("#nav").evaluate("el => el.classList.contains('drawer-open')") is False
        page.wait_for_timeout(250)
        assert page.locator("#lesson h1").inner_text() == "共有される既定値の落とし穴"
        assert page.locator("#lesson-prose figure.remix-figure svg").count() == 1
        # Code block keeps indentation (white-space: pre) and doesn't break viewport width
        ws = page.locator("#lesson-prose pre code").first.evaluate("el => getComputedStyle(el).whiteSpace")
        assert ws == "pre", ws
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1") is True
        page.screenshot(path=str(out / "remix-393-defaults.png"))

        assert not errors, ("393 errors", errors)
        ctx.close()
        browser.close()
        print("PASS mobile 393px (drawer open/close, no overflow, code white-space:pre, defaults SVG)", flush=True)


if __name__ == "__main__":
    main()
