"""Hard educational-depth audit gate for Part II units (B01..B14).

Prevents hollow, thin, link-less, or diagram-less chapters from passing builds
silently. Compares every Part II chapter against fixed minimum floors inspired
by the sister textbook `web-yomu` Ch.1 (`~27.5 KB / 1 section`, `~25.8 KB /
chapter extras`, `>= 3,500 chars` independent supplements).

Usage:
  python docs/education/r8/recovery/audit_part2_depth.py <built_html>
  python docs/education/r8/recovery/audit_part2_depth.py <built_html> --chapters B03
  python docs/education/r8/recovery/audit_part2_depth.py <built_html> --json

Exit code: 0 if every checked chapter passes ALL gates; 1 otherwise.
"""
from __future__ import annotations

import argparse
import html as html_lib
import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Benchmarks (web-yomu Ch.1 reference)
WEB_YOMU_BENCH = {
    "single_section_bytes": 27511,   # ch01_01_web_how_it_works.json
    "chapter_extras_bytes": 25752,   # ch01_extras.json
    "supplement_chars_target": 3500, # edu-textbook-author SKILL.md target
}

# Hard minimum floors for Part II (NOT inflation targets; thinness brakes!)
MIN_ADDED_SECTION_CHARS = 900          # bridgeHtml + afterHtml plain text (normal section)
MIN_ADDED_SINGLE_SEC_CHARS = 2400      # 1-section chapter (e.g. B05)
MIN_CODE_BLOCKS_PER_PRACTICAL_CH = 2   # <pre><code> command/code walkthrough blocks in tool chapters
PRACTICAL_TOOL_CHAPTERS = {"B02", "B03", "B06", "B07", "B08", "B09", "B10", "B11", "B12"}
MIN_NEW_TERMS_PER_CH = 6               # 2-tier terms declared & registered in part2-terms.json
MIN_ACTIVE_TERM_HITS_PER_SEC = 3       # glossary terms matching inside section plain text
MIN_CHECK_QUESTIONS = 6
MIN_CHECK_OPTIONS = 4                  # ban lazy 3-option questions with joke distractors
MIN_WRONG_FEEDBACK_CHARS = 25          # every wrong option must explain *why* that misconception fails
MIN_SUPP_TOPICS = 4
MIN_SUPP_CHARS_PER_TOPIC = 750
MIN_SUPP_TOTAL_CHARS = 3500
MIN_SUPP_RICH_BLOCKS = 2               # tables + SVGs + code blocks across supplement topics
MIN_REFERENCES = 2                     # official authoritative sources documented in unit.references

PITFALL_KEYWORDS = ("誤解", "反例", "注意", "使い分け", "失敗", "落とし穴", "危険", "比較", "トラブル", "よくある")
JOKE_DISTRACTOR_PATTERNS = ("PCをすぐ初期化", "自動で隠して", "魔法のように", "何もせず放置すれば直る", "すべて削除すれば安全")


def plain_text(fragment: str) -> str:
    if not fragment:
        return ""
    s = re.sub(r"<svg\b.*?</svg>", " ", fragment, flags=re.S | re.I)
    s = re.sub(r"<style\b.*?</style>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<script\b.*?</script>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html_lib.unescape(s)
    return re.sub(r"\s+", " ", s).strip()


def extract_terms_from_html(built_html: str) -> dict:
    m = re.search(r'<script type="application/json" id="term-data">(.*?)</script>', built_html, re.S)
    if not m:
        raise RuntimeError("term-data script tag missing in built HTML")
    return json.loads(m.group(1))


def build_term_labels(terms: dict) -> list[tuple[str, str]]:
    """Mirror applyPageGlossaryLinks label extraction closely (longest first)."""
    seen: dict[str, str] = {}
    for tid, t in terms.items():
        name = t.get("name", "")
        clean = re.sub(r"[（(][^）)]*[）)]", "", name).strip()
        for label in (clean, name):
            if label and len(label) >= 2:
                seen.setdefault(label, tid)
        if "・" in clean:
            for part in clean.split("・"):
                part = part.strip()
                if len(part) >= 2:
                    seen.setdefault(part, tid)
        m = re.search(r"[（(]([^）)]+)[）)]$", name)
        if m and re.fullmatch(r"[A-Za-z][A-Za-z0-9_ -]*", m.group(1)):
            seen.setdefault(m.group(1), tid)
    return sorted(seen.items(), key=lambda kv: -len(kv[0]))


def count_matching_terms(text: str, labels: list[tuple[str, str]]) -> int:
    matched_ids: set[str] = set()
    for label, tid in labels:
        if tid in matched_ids:
            continue
        if re.fullmatch(r"[A-Za-z0-9_]+", label):
            if re.search(r"(?<![A-Za-z0-9_])" + re.escape(label) + r"(?![A-Za-z0-9_])", text):
                matched_ids.add(tid)
        elif label in text:
            matched_ids.add(tid)
    return len(matched_ids)


def audit_unit(unit_path: Path, all_terms: dict, term_labels: list[tuple[str, str]], p2_terms_bundle: dict) -> dict:
    unit = json.loads(unit_path.read_text(encoding="utf-8"))
    ch_id = unit["chapterId"]
    raw_bytes = unit_path.stat().st_size
    secs = unit.get("sections", {})
    n_secs = len(secs)
    failures: list[str] = []

    p2_reg = set(p2_terms_bundle.get("terms", {}).keys())
    p2_brief = p2_terms_bundle.get("brief", {})
    p2_details = p2_terms_bundle.get("details", {})

    # 1. Section-level checks
    sec_reports = []
    svg_count = 0
    widget_count = 0
    runner_count = 0
    code_block_count = 0
    total_added_chars = 0

    for sid, spec in secs.items():
        full_html = spec.get("fullHtml", "")
        bridge_html = spec.get("bridgeHtml", "")
        diag_html = spec.get("diagramHtml", "")
        after_html = spec.get("afterHtml", "")
        combined_html = full_html if full_html else (bridge_html + diag_html + after_html)

        if full_html:
            added_chars = len(plain_text(full_html))
        else:
            bridge_chars = len(plain_text(bridge_html))
            after_chars = len(plain_text(after_html))
            added_chars = bridge_chars + after_chars
        total_added_chars += added_chars

        n_svg = len(re.findall(r"<svg\b", combined_html, re.I))
        has_widget = bool(spec.get("widget"))
        n_runner = len(spec.get("runnerExamples", []))
        n_code = len(re.findall(r"<pre\b[^>]*>\s*<code\b", combined_html, re.I))
        has_compare_or_pitfall = bool(
            re.search(r"<table\b", combined_html, re.I)
            or any(kw in plain_text(combined_html) for kw in PITFALL_KEYWORDS)
        )
        term_hits = count_matching_terms(plain_text(combined_html), term_labels)

        svg_count += n_svg
        widget_count += int(has_widget)
        runner_count += n_runner
        code_block_count += n_code

        sec_min = MIN_ADDED_SINGLE_SEC_CHARS if n_secs == 1 else MIN_ADDED_SECTION_CHARS
        sec_fails = []
        if added_chars < sec_min:
            sec_fails.append(f"added_chars={added_chars} < {sec_min}")
        if not (n_svg > 0 or has_widget or n_runner > 0):
            sec_fails.append("no SVG, no widget, no runnerExample")
        if not has_compare_or_pitfall:
            sec_fails.append("no comparison table or pitfall/counterexample")
        if term_hits < MIN_ACTIVE_TERM_HITS_PER_SEC:
            sec_fails.append(f"glossary_hits={term_hits} < {MIN_ACTIVE_TERM_HITS_PER_SEC}")
        for sf in sec_fails:
            failures.append(f"{sid}: {sf}")

        sec_reports.append({
            "sid": sid,
            "added_chars": added_chars,
            "svgs": n_svg,
            "widget": has_widget,
            "runners": n_runner,
            "code_blocks": n_code,
            "term_hits": term_hits,
            "fails": sec_fails,
        })

    # Chapter-level visual/interactive & practical code requirements
    min_svgs = max(1, math.ceil(n_secs * 0.75))
    min_widgets = 1 if n_secs == 1 else 2
    if svg_count < min_svgs:
        failures.append(f"chapter SVGs={svg_count} < {min_svgs}")
    if (widget_count + runner_count) < min_widgets:
        failures.append(f"interactive(widgets+runners)={widget_count + runner_count} < {min_widgets}")
    if ch_id in PRACTICAL_TOOL_CHAPTERS and code_block_count < MIN_CODE_BLOCKS_PER_PRACTICAL_CH:
        failures.append(f"tool chapter code walkthrough blocks={code_block_count} < {MIN_CODE_BLOCKS_PER_PRACTICAL_CH}")

    # 2. New 2-tier terms declared for this chapter
    declared_terms = list(unit.get("newTerms", []))
    valid_new_terms = [
        k for k in declared_terms
        if k in p2_reg and k in p2_brief and k in p2_details and k in all_terms
    ]
    if len(valid_new_terms) < MIN_NEW_TERMS_PER_CH:
        failures.append(f"newTerms(2-tier registered)={len(valid_new_terms)} < {MIN_NEW_TERMS_PER_CH}")

    # 3. References check
    refs = unit.get("references", [])
    valid_refs = [r for r in refs if isinstance(r, dict) and r.get("url", "").startswith("http") and r.get("title")]
    if len(valid_refs) < MIN_REFERENCES:
        failures.append(f"official references={len(valid_refs)} < {MIN_REFERENCES}")

    # 4. Chapter Check (exercises)
    chk = unit.get("chapterCheck", {})
    qs = chk.get("questions", [])
    three_opt_qs = []
    thin_fb_qs = []
    joke_qs = []
    if len(qs) < MIN_CHECK_QUESTIONS:
        failures.append(f"chapterCheck questions={len(qs)} < {MIN_CHECK_QUESTIONS}")
    for q in qs:
        qid = q.get("id", "?")
        opts = q.get("options", [])
        fbs = q.get("feedback", [])
        corr = q.get("correct", -1)
        if len(opts) < MIN_CHECK_OPTIONS:
            three_opt_qs.append(qid)
        for oi, fb in enumerate(fbs):
            if oi != corr and len(plain_text(fb)) < MIN_WRONG_FEEDBACK_CHARS:
                thin_fb_qs.append(f"{qid}#{oi}")
        joined_opts = " ".join(opts)
        if any(pat in joined_opts for pat in JOKE_DISTRACTOR_PATTERNS):
            joke_qs.append(qid)
    if three_opt_qs:
        failures.append(f"options < {MIN_CHECK_OPTIONS}: {three_opt_qs}")
    if thin_fb_qs:
        failures.append(f"thin wrong-option feedback (<{MIN_WRONG_FEEDBACK_CHARS} chars): {thin_fb_qs}")
    if joke_qs:
        failures.append(f"obvious/joke distractors detected: {joke_qs}")

    # 5. Supplement check
    sup = unit.get("supplement", {})
    topics = sup.get("topics", [])
    topic_chars = [len(plain_text(t.get("html", ""))) for t in topics]
    supp_total = sum(topic_chars)
    supp_rich_blocks = sum(
        len(re.findall(r"<table\b|<svg\b|<pre\b", t.get("html", ""), re.I))
        for t in topics
    )
    if len(topics) < MIN_SUPP_TOPICS:
        failures.append(f"supplement topics={len(topics)} < {MIN_SUPP_TOPICS}")
    for t, tc in zip(topics, topic_chars):
        if tc < MIN_SUPP_CHARS_PER_TOPIC:
            failures.append(f"supp:{t.get('id')} chars={tc} < {MIN_SUPP_CHARS_PER_TOPIC}")
    if supp_total < MIN_SUPP_TOTAL_CHARS:
        failures.append(f"supplement total chars={supp_total} < {MIN_SUPP_TOTAL_CHARS}")
    if supp_rich_blocks < MIN_SUPP_RICH_BLOCKS:
        failures.append(f"supplement rich blocks(table/svg/code)={supp_rich_blocks} < {MIN_SUPP_RICH_BLOCKS}")

    # Simple 0-100 health score (honest visual indicator alongside hard pass/fail)
    score = 0
    score += min(25, int(25 * (total_added_chars / max(1, (MIN_ADDED_SINGLE_SEC_CHARS if n_secs == 1 else MIN_ADDED_SECTION_CHARS * n_secs)))))
    score += min(20, int(20 * ((svg_count + widget_count + runner_count) / max(1, min_svgs + min_widgets))))
    score += min(15, int(15 * (len(valid_new_terms) / MIN_NEW_TERMS_PER_CH)))
    score += min(20, int(20 * (supp_total / MIN_SUPP_TOTAL_CHARS)))
    q_ratio = 0.0
    if qs:
        ok_opts = sum(1 for q in qs if len(q.get("options", [])) >= MIN_CHECK_OPTIONS)
        q_ratio = ok_opts / len(qs)
    score += int(15 * q_ratio)
    score += 5 if len(valid_refs) >= MIN_REFERENCES else 0

    return {
        "chapterId": ch_id,
        "file": unit_path.name,
        "raw_bytes": raw_bytes,
        "sections": n_secs,
        "total_added_chars": total_added_chars,
        "svgs": svg_count,
        "widgets": widget_count,
        "runners": runner_count,
        "code_blocks": code_block_count,
        "new_terms": len(valid_new_terms),
        "references": len(valid_refs),
        "check_qs": len(qs),
        "check_4opt_ok": len(qs) - len(three_opt_qs),
        "supp_total_chars": supp_total,
        "supp_topic_chars": topic_chars,
        "supp_rich_blocks": supp_rich_blocks,
        "score": score,
        "passed": len(failures) == 0,
        "failures": failures,
        "section_details": sec_reports,
        "vs_web_yomu_pct": round(100 * raw_bytes / (WEB_YOMU_BENCH["single_section_bytes"] * max(1, n_secs) + WEB_YOMU_BENCH["chapter_extras_bytes"]), 1),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit Part II educational depth (fails thin chapters).")
    ap.add_argument("html", type=Path, help="Built python-yomu-remix.html")
    ap.add_argument("--chapters", nargs="*", help="Filter chapter IDs (e.g. B03)")
    ap.add_argument("--json", action="store_true", help="Output JSON instead of table")
    args = ap.parse_args()

    built_html = args.html.read_text(encoding="utf-8")
    all_terms = extract_terms_from_html(built_html)
    term_labels = build_term_labels(all_terms)
    p2_path = HERE / "part2-terms.json"
    p2_bundle = json.loads(p2_path.read_text(encoding="utf-8")) if p2_path.exists() else {}

    unit_files = sorted(HERE.glob("part2-b[0-9][0-9].json"))
    if args.chapters:
        want = {c.upper() for c in args.chapters}
        unit_files = [
            p for p in unit_files
            if json.loads(p.read_text(encoding="utf-8")).get("chapterId", "").upper() in want
        ]
    if not unit_files:
        print("No matching Part II unit files found.", file=sys.stderr)
        return 1

    reports = [audit_unit(p, all_terms, term_labels, p2_bundle) for p in unit_files]
    if args.json:
        print(json.dumps({"benchmark": WEB_YOMU_BENCH, "chapters": reports}, ensure_ascii=False, indent=2))
    else:
        print("=== Part II 教育品質・密度監査スコアカード ===")
        print(f"参照基準 (web-yomu Ch.1): 1節={WEB_YOMU_BENCH['single_section_bytes']:,}B / 章末+補足={WEB_YOMU_BENCH['chapter_extras_bytes']:,}B / 補足目安={WEB_YOMU_BENCH['supplement_chars_target']:,}字")
        print(f"辞書総数 (ビルドHTML内): {len(all_terms)}語（うち第Ⅱ部新規2層登録: {len(p2_bundle.get('terms', {}))}語）")
        print("-" * 108)
        print(f"{'章':4s} {'判定':4s} {'点':>3s} {'サイズ':>8s} {'節':>2s} {'追加字数':>8s} {'SVG':>3s} {'操作':>4s} {'コード':>4s} {'新語':>4s} {'出典':>4s} {'4択問':>5s} {'補足字数':>8s} {'web比':>6s}")
        print("-" * 108)
        for r in reports:
            st = "PASS" if r["passed"] else "FAIL"
            print(
                f"{r['chapterId']:4s} {st:4s} {r['score']:3d} {r['raw_bytes']:7,d}B "
                f"{r['sections']:2d} {r['total_added_chars']:8,d} {r['svgs']:3d} "
                f"{r['widgets']+r['runners']:4d} {r['code_blocks']:4d} {r['new_terms']:4d} "
                f"{r['references']:4d} {r['check_4opt_ok']:2d}/{r['check_qs']:<2d} "
                f"{r['supp_total_chars']:8,d} {r['vs_web_yomu_pct']:5.1f}%"
            )
        print("-" * 108)
        for r in reports:
            if r["failures"]:
                print(f"\n[FAIL] {r['chapterId']} ({r['file']}) — 赤点 {len(r['failures'])}件:")
                for f in r["failures"]:
                    print(f"  - {f}")
    return 0 if all(r["passed"] for r in reports) else 1


if __name__ == "__main__":
    raise SystemExit(main())
