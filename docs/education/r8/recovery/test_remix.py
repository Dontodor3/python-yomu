"""Comprehensive regression test for the redesigned 16-chapter / 70-page Part I Remix UI."""
from pathlib import Path
import json, sys
from playwright.sync_api import sync_playwright

out = Path(sys.argv[1]).resolve()
html_path = out / "python-yomu-remix.html"
assert html_path.is_file(), html_path
url = html_path.as_uri()
here = Path(__file__).resolve().parent
part1_ids = json.loads((here / "part1-ids.json").read_text(encoding="utf-8"))
page_spec = json.loads((here / "part1-pages.json").read_text(encoding="utf-8"))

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

        # 1. Verify Two-part TOC: Part I 16 chapters / 70 display pages, Part II frozen 73 sections
        nav_txt = page.locator("#nav").inner_text()
        assert "第Ⅰ部 Pythonとプログラミング" in nav_txt
        assert "第Ⅱ部 ソフトウェア開発とAI協働" in nav_txt
        assert "70ページ" in nav_txt and "第1〜2章 改訂済 / 第3〜8章 閲覧可" in nav_txt

        part1_count = page.evaluate("() => window.__REMIX__.part1Pages.length")
        supp_count = page.evaluate("() => window.__REMIX__.supplementPages.length")
        part2_count = page.evaluate("() => window.__REMIX__.part2Pages.length")
        assert part1_count == 70, part1_count
        assert supp_count == 16, supp_count
        assert part2_count == 73, part2_count  # B01(1)+B02(2)+B03(2)+B04(3)+B05(1)+B06(2)+B07(4)+B08(3)+frozen(39)+B01–B08 check+supp(16)
        assert page.locator("#count").inner_text() == "第Ⅰ部 学習済 0/70"
        page.locator("#lesson footer select").select_option("学習済")
        assert page.locator("#count").inner_text() == "第Ⅰ部 学習済 1/70"
        page.locator("#lesson footer select").select_option("未学習")
        assert page.locator("#count").inner_text() == "第Ⅰ部 学習済 0/70"

        # Verify each chapter ends with EXACTLY ONE chapter-check page and none mid-chapter
        ch_checks = page.evaluate("""() => {
          const pages = window.__REMIX__.part1Pages;
          const byCh = {};
          pages.forEach(pg => { (byCh[pg.chId] = byCh[pg.chId] || []).push(pg.type); });
          return byCh;
        }""")
        assert len(ch_checks) == 16
        for cid, types in ch_checks.items():
            assert types[-1] == "chapter-check", (cid, types)
            assert all(t == "lesson" for t in types[:-1]), (cid, types)

        # 2. Verify Part I intro & Chapter 1 intro on Page 1.1 + merged glossary (no duplicates across run + data-flow)
        assert page.locator(".remix-part-intro-box").is_visible()
        assert page.locator(".remix-chapter-intro").is_visible()
        assert "第1章 プログラムを読む入口の導入" in page.locator(".remix-chapter-intro").inner_text()
        dups = page.evaluate("""() => {
          const c = {};
          document.querySelectorAll('#lesson button[data-term]').forEach(b => {
            c[b.dataset.term] = (c[b.dataset.term] || 0) + 1;
          });
          return Object.entries(c).filter(([k,v]) => v > 1);
        }""")
        assert not dups, f"Duplicate glossary links on merged 1.1: {dups}"
        assert page.locator("#lesson-prose h1 button[data-term], #lesson-prose h2 button[data-term], #lesson-prose h3 button[data-term]").count() == 0
        # Actual first appropriate occurrence, not only duplicate count.
        for tid in ("ai", "program", "data", "processing"):
            assert page.locator(f'#lesson button[data-term="{tid}"]').count() == 1
        # Part/chapter introductory notices must not consume the first link in lesson prose.
        for tid in ("data", "processing"):
            assert page.locator(f'#lesson-prose button[data-term="{tid}"]').count() == 1
        page.evaluate("() => window.__REMIX__.goToSid('precedence')")
        sup = page.locator("#sec-precedence details.remix-supplement")
        assert sup.count() == 1
        sup.locator("summary").click()
        assert "-2 ** 2" in sup.inner_text()
        assert sup.locator('a[href*="docs.python.org"]').count() > 0
        assert "公式言語リファレンス" in sup.inner_text()
        assert "監査記録" not in sup.inner_text()
        page.evaluate("() => window.__REMIX__.goToSid('run')")
        run_sup = page.locator("#sec-run details.remix-supplement")
        assert run_sup.count() == 1
        run_sup.locator("summary").click()
        assert "式文" in run_sup.inner_text() and "組み込み関数 print" in run_sup.inner_text()
        run_sup.locator("summary").click()
        page.evaluate("() => window.__REMIX__.goToSid('encoding')")
        enc_sup = page.locator("#sec-encoding details.remix-supplement")
        enc_sup.locator("summary").click()
        assert enc_sup.locator('a[href*="howto/unicode"]').count() == 1
        page.evaluate("() => window.__REMIX__.goToSid('run')")
        page.screenshot(path=str(out / "master-1280-p1-1.png"))

        assert page.locator("#r8-header-nav").count() == 0
        assert page.locator("#sec-run .remix-subsec-num").inner_text() == "1.1.1"
        assert page.locator("#sec-data-flow .remix-subsec-num").inner_text() == "1.1.2"
        assert page.locator("#sec-run .r8-subsec-goal").count() == 1
        assert page.locator("#sec-run .worked .label", has_text="例の整理").count() == 0
        disclosure = page.locator('.r8-page-disclosure[data-page="P-1.1"]')
        if not disclosure.evaluate("el => el.open"):
            disclosure.locator("summary").click()
        page.locator('.r8-subsec-link[data-sid="data-flow"]').click()
        assert page.evaluate("location.hash") == "#section/data-flow" 
        assert page.locator("#sec-data-flow").bounding_box()["y"] >= 0
        page.reload()
        assert page.locator("#sec-data-flow").bounding_box()["y"] >= 0
        page.locator("#section-search-open").click()
        page.locator("#section-query").fill("1.1.2")
        page.locator("#section-results button", has_text="1.1.2").first.click()
        assert page.locator("#sec-data-flow").bounding_box()["y"] >= 0
        page.evaluate("() => window.__REMIX__.goToSid('run')")

        # 3. Verify total required vs optional questions in live data == 166 / 492 (658 total)
        q_stats = page.evaluate("""() => {
          const p1 = new Set(window.__REMIX__.part1Pages.flatMap(p => p.sections));
          let req = 0, opt = 0;
          lessons.forEach(l => {
            if (!p1.has(l.stable_id)) return;
            [l, ...(l.extra_questions || [])].forEach(q => {
              if (q.required !== false) req++; else opt++;
            });
          });
          return { req, opt, total: req + opt };
        }""")
        assert q_stats == {"req": 166, "opt": 492, "total": 658}, q_stats

        # 4. Independent collapse & persistence
        part_b = page.locator('.remix-part[data-part="B"]')
        assert part_b.evaluate("el => el.open") is False
        part_b.locator("> summary").click()
        assert part_b.evaluate("el => el.open") is True
        page.locator("#remix-toc-toggle").click()
        assert page.locator("body").evaluate("el => el.classList.contains('remix-nav-collapsed')") is True
        page.reload()
        page.wait_for_selector("#remix-toc-toggle")
        assert page.locator("body").evaluate("el => el.classList.contains('remix-nav-collapsed')") is True
        page.locator("#remix-toc-toggle").click()
        assert page.locator('.remix-part[data-part="B"]').evaluate("el => el.open") is True

        # 5. Optional chapter supplements, header navigation, and interaction
        assert page.locator("#remix-mode-fast").count() == 0
        assert page.locator('.remix-part[data-part="B"]').count() == 1
        page.evaluate("() => window.__REMIX__.goToSid('entry-check')")
        page.get_by_role("button", name="補足学習を開く", exact=True).click()
        assert page.locator(".r8-supplement-page h1").inner_text() == "第1章 補足学習（任意）"
        assert "情報とデータ" in page.locator(".r8-supplement-page").inner_text()
        assert page.locator("#count").inner_text() == "第Ⅰ部 学習済 0/70"
        assert page.locator("#lesson footer select").count() == 0
        assert page.evaluate("() => location.hash") == "#supplement/C01"
        page.reload()
        assert page.locator(".r8-supplement-page").is_visible()
        page.get_by_role("button", name="章末問題へ戻る", exact=True).click()
        assert page.evaluate("() => window.__REMIX__.activePage.type") == "chapter-check"
        # Stage 2A: zero mid-prose punt boxes, direct supplement topic route, reload, and return to source subsection.
        page.evaluate("() => window.__REMIX__.goToSid('data-flow')")
        assert page.locator("#sec-data-flow .r8-detail-links").count() == 0
        page.evaluate("() => { location.hash = '#supplement/C01/information'; }")
        page.wait_for_selector("#supp-information")
        assert page.evaluate("() => location.hash") == "#supplement/C01/information"
        assert page.locator("#supp-information").is_visible()
        page.reload()
        assert page.locator("#supp-information").is_visible()
        assert page.locator(".r8-detail-topic").count() == 6
        assert page.locator("nav.r8-detail-toc").evaluate("el => getComputedStyle(el).position") == "static"
        page.locator("#supp-information .r8-detail-links button").first.click()
        assert page.evaluate("() => location.hash") == "#section/data-flow"
        page.evaluate("() => window.__REMIX__.goToSid('arith')")
        diagnosis = page.locator("#sec-arith .r8-error-diagnosis").first
        assert diagnosis.is_visible()
        assert "実際のエラーメッセージ" in diagnosis.inner_text()
        assert "修正コード" in diagnosis.inner_text() and "修正後の結果" in diagnosis.inner_text()
        # Stage 2B: an actual dictionary failure and standalone detailed error.
        page.evaluate("() => window.__REMIX__.goToSid('dictionary')")
        assert "KeyError: 'C31'" in page.locator("#sec-dictionary .r8-error-diagnosis").inner_text()
        page.evaluate("() => window.__REMIX__.goToSid('nested-data')")
        assert page.locator("#sec-nested-data .r8-detail-links").count() == 0
        page.evaluate("() => { location.hash = '#supplement/C08/nested-path'; }")
        page.wait_for_selector("#supp-nested-path")
        assert page.evaluate("() => location.hash") == "#supplement/C08/nested-path"
        diag = page.locator("#supp-nested-path .r8-error-diagnosis")
        assert diag.count() == 2
        assert "KeyError: 'score'" in diag.last.inner_text()
        page.reload()
        assert page.locator("#supp-nested-path").is_visible()
        page.locator("#supp-nested-path .r8-detail-links button").first.click()
        assert page.evaluate("() => location.hash") == "#section/nested-data"
        # Combined Stage 2C: executable errors, standalone SVG supplement, and restored early operation.
        page.evaluate("() => window.__REMIX__.goToSid('hashable')")
        assert page.locator("#sec-hashable .r8-error-diagnosis").count() == 3
        assert "TypeError: unhashable type: 'list'" in page.locator("#sec-hashable .r8-error-diagnosis").first.inner_text()
        assert page.locator("#sec-hashable .r8-detail-links").count() == 0
        page.evaluate("() => { location.hash = '#supplement/C09/hash-conditions'; }")
        page.wait_for_selector("#supp-hash-conditions")
        assert page.evaluate("() => location.hash") == "#supplement/C09/hash-conditions"
        assert page.locator("#supp-hash-conditions svg").count() >= 1
        page.reload()
        assert page.locator("#supp-hash-conditions").is_visible()
        page.locator("#supp-hash-conditions .r8-detail-links button").first.click()
        assert page.evaluate("() => location.hash") == "#section/hashable"
        page.evaluate("() => window.__REMIX__.goToSid('expect')")
        fixed = page.locator("#sec-expect .r8-old-case").filter(has=page.locator(".r8-fixed-qty"))
        assert fixed.evaluate("el => el.open") is True
        fixed.locator(".r8-fixed-qty").select_option("5")
        assert fixed.locator(".r8-fixed-total").inner_text() == "—"
        fixed.locator(".r8-fixed-next").click()
        assert "600" in fixed.locator("output").inner_text()
        assert fixed.locator(".r8-fixed-total").inner_text() == "—"
        fixed.locator(".r8-fixed-next").click()
        assert fixed.locator(".r8-fixed-total").inner_text() == "600 円"
        page.evaluate("() => window.__REMIX__.goToSid('number-model')")
        radix = page.locator("#sec-number-model .r8-old-case").filter(has=page.locator(".r8-radix-row"))
        assert radix.evaluate("el => el.open") is True
        assert "81" in radix.locator("output").inner_text()
        radix.get_by_role("button", name="重み 64 のビット", exact=True).click()
        assert "C1" in radix.locator("output").inner_text() and "193" in radix.locator("output").inner_text()
        page.evaluate("() => window.__REMIX__.goToSid('recursion')")
        trace = page.locator("#sec-recursion .r8-trace")
        assert trace.is_visible()
        old_state = trace.locator(".r8-trace-state").inner_text()
        trace.get_by_role("button", name="次の段階", exact=True).click()
        assert trace.locator(".r8-trace-state").inner_text() != old_state
        page.evaluate("() => window.scrollTo(0, document.body.scrollHeight)")
        assert page.locator("#r8-header-nav").count() == 0
        for tool in ("#section-search-open", "#remix-ref-open", "#glossary-open"):
            assert page.locator(tool).is_visible()
            assert 0 <= page.locator(tool).bounding_box()["y"] < 100
        page.locator("#lesson footer button.primary").click()
        assert page.evaluate("() => window.__REMIX__.activePage.type") == "chapter-check"
        page.evaluate("() => window.__REMIX__.goToSid('value')")
        old_case = page.locator("#sec-value .r8-old-case").first
        old_case.locator("summary").click()
        assert old_case.locator("select").is_visible()
        old_case.locator("select").select_option(index=1)
        page.evaluate("() => window.__REMIX__.goToSid('development-base-gate')")
        assert "0/166" in page.locator(".remix-route-summary").inner_text()

        # 6. Check line-by-line code guides (`details.line-guide`) across C05, C07, C10, C11, C14, C16
        for sid, expected_lg_min in [
            ("if-else", 1),
            ("while-loop", 1),
            ("defaults", 2),
            ("recursion", 2),
            ("comprehension", 2),
            ("dataclass", 1),
            ("automation-mini", 1),
        ]:
            page.evaluate("(s) => window.__REMIX__.goToSid(s)", sid)
            lg_cnt = page.locator("#lesson-prose details.line-guide").count()
            assert lg_cnt >= expected_lg_min, (sid, lg_cnt)
            if sid == "defaults":
                lg = page.locator("#sec-defaults details.line-guide").first
                lg.locator("> summary").click()
                assert "1回だけ" in lg.inner_text() or "定義" in lg.inner_text()
                page.screenshot(path=str(out / "master-1280-c10-defaults.png"))

        # 7. Chapter 11 consolidated end-of-chapter check (syntax-check + syntax2-check combined)
        page.evaluate("() => window.__REMIX__.goToSid('syntax-check')")
        assert "第11章 章末問題" in page.locator("#lesson h1").inner_text()
        assert page.locator("section.exercise:not(.is-optional-exercise)").count() == 7
        mandatory = page.locator("section.exercise:not(.is-optional-exercise)").all_inner_texts()
        assert not any("公式字句文法上の分類" in t or "Trueの字句上の役割" in t for t in mandatory)
        assert any("2行目について適切な説明" in t for t in mandatory)
        assert page.locator("details.remix-optional-bank").count() == 1
        # Answer a question, verify line-guide trace appears AFTER answering, review jump & return restores state
        card0 = page.locator("section.exercise").first
        card0.locator(".answer-option").first.click()
        assert card0.locator(".feedback").inner_text().strip() != ""
        page.screenshot(path=str(out / "master-1280-c11-check.png"))
        rev_btn = card0.locator(".remix-review-links button").first
        assert rev_btn.count() > 0, "Missing review navigation after answering"
        if rev_btn.count() > 0:
            original_feedback = card0.locator(".feedback").inner_text()
            original_key = card0.get_attribute("data-q-key")
            original_trace = card0.locator(".remix-q-trace").count()
            original_pressed = card0.locator(".answer-option").evaluate_all("els => els.map(e => e.getAttribute('aria-pressed'))")
            rev_btn.click()
            assert page.locator("#recovery-back").is_visible()
            page.locator("#recovery-back").click()
            assert "第11章 章末問題" in page.locator("#lesson h1").inner_text()
            restored = page.locator(f'section.exercise[data-q-key="{original_key}"]')
            assert restored.locator(".feedback").inner_text() == original_feedback
            assert restored.locator(".remix-q-trace").count() == original_trace
            assert restored.locator(".answer-option").evaluate_all("els => els.map(e => e.getAttribute('aria-pressed'))") == original_pressed
            assert restored.locator(".remix-review-links button").count() > 0

        # 8. Chapter 16 capstone (no Part II dependencies, Part I completion banner, CSV->JSON SVG + next disabled)
        page.evaluate("() => window.__REMIX__.goToSid('development-base-gate')")
        assert page.locator(".remix-part-complete").is_visible()
        assert "/166" in page.locator(".remix-route-summary").inner_text()
        final_card = page.locator("section.exercise:not(.is-optional-exercise)").first
        final_correct = page.evaluate("() => lessons.find(l => l.stable_id === 'development-base-gate').correct")
        final_card.locator(".answer-option").nth(final_correct).click()
        assert "1/166" in page.locator(".remix-route-summary").inner_text()
        final_card.locator(".answer-option").nth((final_correct + 1) % 3).click()
        assert "0/166" in page.locator(".remix-route-summary").inner_text()
        assert page.locator("#lesson footer button").last.is_disabled()
        # Expand recap to verify CSV->JSON walkthrough SVG is present and valid
        recap = page.locator("details.remix-summary-review")
        assert recap.evaluate("el => el.open"), "Section jump must open the chapter recap"
        assert "総合評価" in page.locator(".remix-recap-prose").inner_text()
        assert "観測CSV" not in page.locator(".remix-recap-prose").inner_text()
        assert page.locator(".remix-recap-prose details.line-guide").count() >= 1
        page.screenshot(path=str(out / "master-1280-c16-complete.png"))

        # Required capstone is visible on its own lesson; old alternative remains optional.
        page.evaluate("() => window.__REMIX__.goToSid('automation-mini')")
        assert page.locator("#sec-automation-mini").get_by_text("仕様を満たすように修正する").is_visible()
        assert page.locator("#sec-automation-mini .remix-extension").count() == 1
        page.evaluate("() => window.__REMIX__.goToSid('development-base-gate')")
        # Check Part II B01 unlocked + Part II B09+ frozen notice & back button
        page.locator(".remix-part-complete button", has_text="第Ⅱ部").click()
        assert page.locator("#sec-computer-system").is_visible()
        page.evaluate("() => window.__REMIX__.goToSid('db')")
        assert page.locator(".remix-part2-notice").is_visible()
        page.locator(".remix-part2-notice button", has_text="第Ⅰ部へ戻る").click()
        assert "1.1" in page.locator("#lesson h1").inner_text()

        # 9. Verify EVERY single one of the 129 original Part I stable_ids resolves to a valid Display Page + anchor
        missing = page.evaluate("""(sids) => {
          const miss = [];
          for (const sid of sids) {
            window.__REMIX__.goToSid(sid);
            if (!document.getElementById('sec-' + sid)) miss.push(sid);
          }
          return miss;
        }""", part1_ids)
        assert not missing, f"Unreachable stable_ids: {missing}"

        # 10. Reference dialog opens and jumps properly
        page.locator("#remix-ref-open").click()
        assert page.locator("#remix-ref-dialog").is_visible()
        page.locator("#remix-ref-body button.ref-jump").first.click()
        assert page.locator("#lesson h1").inner_text().strip() != ""

        # 11. Stale chapter ref checks + deep encoding & 2-tier hex term card verification
        page.evaluate("() => window.__REMIX__.goToSid('encoding')")
        enc_txt = page.locator("#lesson-prose").inner_text()
        assert "まずは土台から" in enc_txt and "0x41" in enc_txt and "0xE3" in enc_txt and "文字化け" in enc_txt
        assert page.locator('#lesson button[data-term="hex"]').count() == 1
        page.screenshot(path=str(out / "polish-1280-encoding.png"))
        # Verify 2-tier dictionary card for hex (independent brief vs full, zero raw backticks)
        page.locator('#lesson button[data-term="hex"]').click()
        assert page.locator("#dictionary").is_visible()
        brief_txt = page.locator("#dict-body .definition").inner_text()
        assert "`" not in brief_txt and "0x41" in brief_txt
        assert "初出の理解（必要十分）" in page.locator("#dict-body .dict-faces").inner_text()
        page.screenshot(path=str(out / "polish-1280-hex-card-brief.png"))
        page.locator('#dict-body [data-dict-face="full"]').click()
        full_txt = page.locator("#dict-body .explain-text").inner_text()
        assert "`" not in full_txt and "ニブル" in full_txt and brief_txt != full_txt
        assert brief_txt not in full_txt and full_txt not in brief_txt
        page.screenshot(path=str(out / "polish-1280-hex-card-full.png"))
        page.locator("#dict-close").click()

        # Verify dataclass decorator bridge + line-guide polish
        page.evaluate("() => window.__REMIX__.goToSid('dataclass')")
        assert "dataclass(Record)" in page.locator("#lesson-prose").inner_text()
        dc_lg = page.locator("#sec-dataclass details.line-guide").nth(1)
        dc_lg.locator("> summary").click()
        assert "デコレータを適用" in dc_lg.inner_text()

        # Verify module/import-execution/regex/recursion/traceback bridges
        for bsid, phrase in [
            ("module", "検索パス"),
            ("import-execution", "'__main__'"),
            ("regex", "re.fullmatch"),
            ("recursion", "基底条件"),
            ("traceback", "皿のように上へ積み重なり"),
            ("number-model", "ビット・バイト・十六進法"),
        ]:
            page.evaluate("(s) => window.__REMIX__.goToSid(s)", bsid)
            assert phrase in page.locator("#lesson-prose").inner_text(), (bsid, phrase)

        page.evaluate("() => window.__REMIX__.goToSid('rounding')")
        assert "第18章" not in page.locator("#lesson-prose").inner_text()
        assert "第15章" in page.locator("#lesson-prose").inner_text()
        page.evaluate("() => window.__REMIX__.goToSid('object-model')")
        assert "第20章" not in page.locator("#lesson-prose").inner_text()

        # Verify page-wide first-occurrence linking and no duplicates across ALL 70 Part I pages
        all_dup_report = page.evaluate("""() => {
          const bad = [];
          for (const pg of window.__REMIX__.part1Pages) {
            window.__REMIX__.goPage(pg);
            const counts = {};
            document.querySelectorAll('#lesson button[data-term]').forEach(b => {
              const tid = b.dataset.term;
              counts[tid] = (counts[tid] || 0) + 1;
            });
            const dups = Object.entries(counts).filter(([, v]) => v > 1);
            const hLinks = document.querySelectorAll('#lesson-prose h1 button[data-term], #lesson-prose h2 button[data-term], #lesson-prose h3 button[data-term], #lesson-prose h4 button[data-term]').length;
            if (dups.length || hLinks) bad.push({ page: pg.num, dups, hLinks });
          }
          return bad;
        }""")
        assert not all_dup_report, f"Duplicate or heading term links found: {all_dup_report}"

        # Verify newly added glossary terms link on their pages (1x each, cross-page allowed)
        for tsid, tids in [
            ("encoding", ["hex", "ascii", "shift_jis", "mojibake", "variable_length", "bit", "byte"]),
            ("number-model", ["hex", "bit", "byte", "binary"]),
            ("rounding", ["tolerance"]),
            ("import-execution", ["top_level"]),
            ("inheritance", ["base_class"]),
            ("multi-file-check", ["current_directory"]),
            ("compare", ["comparison_operator"]),
            ("range", ["half_open_interval"]),
            ("operator", ["integer_literal"]),
            ("dataclass", ["dataclass_field"]),
            ("with-file", ["buffering"]),
        ]:
            page.evaluate("(s) => window.__REMIX__.goToSid(s)", tsid)
            for tid in tids:
                cnt = page.locator(f'#lesson button[data-term="{tid}"]').count()
                assert cnt == 1, (tsid, tid, cnt)

        # Real runner wiring: preserve every original example, one panel per merged page.
        coverage = page.evaluate("""() => {
          const pages = window.__REMIX__.part1Pages;
          let sections = 0, count = 0;
          window.__REMIX__.goPage(pages[0]);
          for (const [i, pg] of pages.entries()) {
            if (window.__REMIX__.activePage.id !== pg.id) return {bad: pg.id, reason:'footer route'};
            const selector = document.getElementById('live-section');
            const panels = document.querySelectorAll('#live-python');
            if (!selector || panels.length !== 1 ||
                JSON.stringify([...selector.options].map(o => o.value)) !== JSON.stringify(pg.sections))
              return {bad: pg.id};
            for (const option of selector.options) {
              selector.value = option.value;
              selector.dispatchEvent(new Event('change'));
              const l = lessons.find(l => l.stable_id === option.value);
              const list = document.getElementById('live-example');
              if (list.options.length !== examples[l.id].length) return {bad: option.value};
              sections++;
              count += list.options.length;
            }
            if (i < pages.length - 1) {
              const next = document.querySelector('#lesson footer button.primary');
              if (!next || next.disabled) return {bad: pg.id, reason:'footer disabled'};
              next.click();
            }
          }
          return {sections, count};
        }""")
        assert coverage == {"sections": 129, "count": 447}, coverage
        page.evaluate("() => window.__REMIX__.goToSid('run')")
        page.locator("#live-section").select_option("run")
        page.locator("#live-code").fill("print(123456)")
        page.locator("#live-section").select_option("data-flow")
        assert page.locator("#live-code").input_value() != "print(123456)"
        page.locator("#live-section").select_option("run")
        assert page.locator("#live-code").input_value() == "print(123456)"
        # Test transport + output wiring without depending on the external Pyodide CDN.
        # The stub is NOT a test of the Python runtime.
        page.evaluate("""() => {
          window.__nativeWorker = window.Worker;
          window.Worker = class {
            terminate() {}
            postMessage({id, code}) {
              if (code !== 'print(123456)') throw Error('wrong runner code');
              this.onmessage({data:{id, kind:'result', result:{version:'test',
                stdout:'123456', stderr:'', error:null}}});
            }
          };
        }""")
        page.locator("#live-run").click()
        assert page.locator("#live-output").inner_text() == "123456"
        page.locator("#live-restart").click()
        page.evaluate("() => { window.Worker = window.__nativeWorker; delete window.__nativeWorker; }")
        page.locator("#live-reset").click()
        assert page.locator("#live-code").input_value() != "print(123456)"
        page.evaluate("() => window.__REMIX__.goToSid('automation-mini')")
        assert page.locator("#live-section").input_value() == "automation-mini"
        assert "TemporaryDirectory" in page.locator("#live-code").input_value()
        # Verify Stage A: input-convert runner example exposes pre-filled stdin UI
        page.evaluate("() => window.__REMIX__.goToSid('input-convert')")
        assert page.locator("#live-section").input_value() == "input-convert"
        ex_opts = page.locator("#live-example option").all_inner_texts()
        idx_input = next(i for i, t in enumerate(ex_opts) if "事前入力" in t)
        page.locator("#live-example").select_option(str(idx_input))
        assert page.locator("#live-stdin-wrap").evaluate("el => el.open") is True
        assert page.locator("#live-stdin").input_value().strip() == "4"
        # Verify Stage A/B: deepened Stage 2B/2C supplements render bespoke SVGs
        for ch_id, topic_id in [
            ("C06", "slice-interval"),
            ("C09", "reference-path"),
            ("C09", "copy-boundary"),
            ("C10", "recursive-boundary"),
            ("C11", "iterator-state"),
            ("C12", "unicode-bytes"),
            ("C14", "self-and-state"),
            ("C15", "module-namespace"),
            ("C16", "integration-spec"),
        ]:
            page.evaluate(f"() => {{ location.hash = '#supplement/{ch_id}/{topic_id}'; }}")
            page.wait_for_selector(f"#supp-{topic_id}")
            assert page.locator(f"#supp-{topic_id} svg").count() >= 1, (ch_id, topic_id)
        # Verify Stage A: Ch1 inline SVGs in run, data-flow, expect
        for sid in ("run", "data-flow", "expect"):
            page.evaluate("(s) => window.__REMIX__.goToSid(s)", sid)
            assert page.locator(f"#sec-{sid} figure.remix-figure svg").count() >= 1, sid
        print("PASS Stage A/B checks (Ch1 SVGs open, input() stdin UI, deepened Stage 2C SVGs)", flush=True)
        print("PASS runner coverage 129 sections / 444+ examples, draft switch and mocked transport", flush=True)

        assert not errors, ("1280 errors", errors)
        ctx.close()
        print(f"PASS desktop 1280px (16ch/70p, 129/129 IDs reachable, 70/70 footer walk, supplements=16, Q={q_stats['req']}/{q_stats['total']}, line-guides OK, glossary/review OK)", flush=True)

        # --- Mobile 393px ---
        ctx = browser.new_context(viewport={"width": 393, "height": 844})
        page = ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(url)
        page.wait_for_selector("#remix-toc-toggle")
        check_no_internal_labels(page, 393)

        assert page.locator("#nav").evaluate("el => el.classList.contains('drawer-open')") is False
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1") is True

        # Open drawer, jump to Ch 10.2 (defaults), verify auto-close, code pre, SVG, no overflow
        page.locator("#remix-toc-toggle").click()
        assert page.locator("#nav").evaluate("el => el.classList.contains('drawer-open')") is True
        page.locator('.remix-chapter[data-chapter="C10"] > summary').click()
        page.locator('.remix-chapter[data-chapter="C10"] .r8-page-disclosure > summary[aria-label*="引数の指定と既定値の共有"]').click()
        page.locator('.remix-chapter[data-chapter="C10"] .r8-subsec-link[data-sid="defaults"]').click()
        assert page.locator("#nav").evaluate("el => el.classList.contains('drawer-open')") is False
        page.wait_for_timeout(200)
        ws = page.locator("#lesson-prose pre code").first.evaluate("el => getComputedStyle(el).whiteSpace")
        assert ws == "pre", ws
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1") is True
        assert page.locator("#live-python").count() == 1
        assert page.locator("#live-section").input_value() == "defaults"
        page.locator("#live-section").select_option("arguments")
        assert page.locator("#live-code").is_visible()
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")
        page.screenshot(path=str(out / "master-393-c10.png"))

        page.evaluate("() => window.scrollTo(0, document.body.scrollHeight)")
        for tool in ("#remix-toc-toggle", "#section-search-open", "#remix-ref-open", "#glossary-open"):
            assert page.locator(tool).is_visible()
            assert 0 <= page.locator(tool).bounding_box()["y"] < 100
        assert page.locator("#r8-header-nav").count() == 0
        page.locator("#remix-ref-open").click()
        assert page.locator("#remix-ref-dialog").is_visible()
        page.locator("#remix-ref-close").click()

        # Repeat answer/review/back on the mobile viewport, including restored feedback.
        page.evaluate("() => window.__REMIX__.goToSid('syntax-check')")
        card = page.locator("section.exercise").first
        card.locator(".answer-option").first.click()
        key = card.get_attribute("data-q-key")
        feedback = card.locator(".feedback").inner_text()
        assert feedback.strip()
        page.screenshot(path=str(out / "master-393-answered.png"))
        card.locator(".remix-review-links button").first.click()
        page.locator("#recovery-back").click()
        assert page.locator(f'section.exercise[data-q-key="{key}"] .feedback').inner_text() == feedback
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1") is True
        page.screenshot(path=str(out / "master-393-review-return.png"))
        assert not errors, ("393 errors", errors)
        ctx.close()
        browser.close()
        print("PASS mobile 393px (drawer open/close, no overflow, code white-space:pre, C10 merged page)", flush=True)


if __name__ == "__main__":
    main()

