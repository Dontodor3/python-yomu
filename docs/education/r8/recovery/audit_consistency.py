"""Fast, read-only mechanical consistency audit for Pythonを読む (R8).

Replaces ad-hoc inline Python checks with one reusable script (<1s, no browser).
Checks:
  1. Part II unit JSON schema (pages, supplement.topics[].sids, chapterCheck, newTerms, SVGs)
  2. Banned learner-facing phrases & mid-prose supplement punts
  3. Part II tone / forced-analogy regression counts (report-only by default; --strict-tone fails)
  4. Mutability terminology consistency (ミュータブル / イミュータブル; protects 可変長 / 不変条件)
  5. Part I optional question curation sanity (part1-optional-keep.json vs part1-pages.json)

Usage:
  python3 docs/education/r8/recovery/audit_consistency.py
  python3 docs/education/r8/recovery/audit_consistency.py --chapters B01 B02 B03 B04
  python3 docs/education/r8/recovery/audit_consistency.py --chapters B03 --strict-tone
  python3 docs/education/r8/recovery/audit_consistency.py --json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

REC = Path(__file__).resolve().parent

BANNED_LEARNER_PHRASES = (
    "旧教材",
    "旧資料",
    "3段構成",
    "元のR7",
    "章末後の補足ページ",
)

PUNT_PATTERNS = (
    "data-unit-supp=",
    "data-b01-supp=",
    "r8-detail-links",
)

TONE_ANALOGY_PATTERNS = [
    r"なの？",
    r"いいの？",
    r"してみよう",
    r"と思いますよね",
    r"ですよね",
    r"新しい言葉[①-⑳\d]?",
    r"道具[①-③]",
    r"！",
    r"不思議",
    r"ドキッ",
    r"スッキリ",
    r"怖くない",
    r"インチキ",
    r"意地悪",
    r"泥沼",
    r"キッチン",
    r"レシピ",
    r"本棚",
    r"作業机",
    r"アルバム",
    r"仮置きトレイ",
    r"道具箱",
    r"配達",
    r"しおり",
    r"付箋",
]
TONE_RE = re.compile("|".join(TONE_ANALOGY_PATTERNS))


def strip_markup(fragment: str) -> str:
    s = re.sub(r"<svg\b.*?</svg>", " ", fragment or "", flags=re.S | re.I)
    s = re.sub(r"<pre\b.*?</pre>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<code\b.*?</code>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def validate_svgs(html: str, where: str) -> list[str]:
    errors = []
    for idx, svg in enumerate(re.findall(r"<svg\b.*?</svg>", html or "", flags=re.S | re.I), 1):
        try:
            ET.fromstring(svg)
        except ET.ParseError as exc:
            errors.append(f"{where} svg#{idx}: XML parse error: {exc}")
    return errors


def check_part2(chapters: list[str] | None, strict_tone: bool, strict_banned: bool = False) -> tuple[list[str], list[dict]]:
    errors: list[str] = []
    reports: list[dict] = []

    p2_terms_path = REC / "part2-terms.json"
    p2_terms = set(json.loads(p2_terms_path.read_text(encoding="utf-8")).get("terms", {}).keys()) if p2_terms_path.is_file() else set()

    files = sorted(REC.glob("part2-b0*.json"))
    for fp in files:
        ch_id = fp.stem.split("-")[1].upper()
        if chapters and ch_id not in chapters:
            continue
        d = json.loads(fp.read_text(encoding="utf-8"))
        secs = d.get("sections", {})
        ch_errors: list[str] = []
        ch_warnings: list[str] = []
        tone_hits: dict[str, int] = {}

        # 1. Check newTerms registration
        missing_terms = [t for t in d.get("newTerms", []) if t not in p2_terms]
        if missing_terms:
            ch_errors.append(f"unregistered newTerms: {missing_terms}")

        # 2. Check pages grouping (when present)
        if d.get("pages"):
            seen = set()
            for pg in d["pages"]:
                if not pg.get("id") or not pg.get("title") or not pg.get("sections"):
                    ch_errors.append(f"invalid page entry: {pg}")
                for sid in pg.get("sections", []):
                    if sid not in secs:
                        ch_errors.append(f"page {pg.get('id')} references unknown section '{sid}'")
                    seen.add(sid)
            unmapped = set(secs.keys()) - seen
            if unmapped:
                ch_errors.append(f"sections not mapped to any page: {sorted(unmapped)}")

        # 3. Check supplement topics have required `sids` array (prevents runtime forEach crash)
        sup_topics = d.get("supplement", {}).get("topics", [])
        for t in sup_topics:
            tid = t.get("id", "<missing>")
            sids = t.get("sids")
            if not isinstance(sids, list) or not sids:
                ch_errors.append(f"supplement topic '{tid}' missing non-empty `sids` list")
            else:
                bad_sids = [s for s in sids if s not in secs]
                if bad_sids:
                    ch_errors.append(f"supplement topic '{tid}' has unknown sids: {bad_sids}")
            ch_errors.extend(validate_svgs(t.get("html", ""), f"{ch_id}:supp:{tid}"))

        # 4. Check section markup: banned phrases, mid-prose punts, SVG XML, tone
        has_any_full = any(s.get("fullHtml") for s in secs.values())
        chunks = [
            ("partIntro", d.get("partIntroHtml", ""), has_any_full),
            ("chapterIntro", d.get("chapterIntroHtml", ""), has_any_full),
        ]
        for pg in d.get("pages", []):
            chunks.append((f"page:{pg.get('id')}", pg.get("pageIntro", ""), True))
        for sid, s in secs.items():
            html = s.get("fullHtml") or (s.get("bridgeHtml", "") + s.get("diagramHtml", "") + s.get("afterHtml", ""))
            ch_errors.extend(validate_svgs(html, f"{ch_id}:{sid}"))
            if s.get("fullHtml"):
                for pat in PUNT_PATTERNS:
                    if pat in s["fullHtml"]:
                        ch_errors.append(f"{ch_id}:{sid} contains mid-prose punt '{pat}'")
                chunks.append((f"sec:{sid}", s["fullHtml"], True))
            else:
                chunks.append((f"sec:{sid}", s.get("bridgeHtml", "") + s.get("afterHtml", ""), False))
        chunks.append(("suppIntro", d.get("supplement", {}).get("intro", ""), has_any_full))
        for t in sup_topics:
            chunks.append((f"supp:{t.get('id')}", t.get("html", ""), has_any_full))

        for label, html, is_migrated in chunks:
            plain = strip_markup(html)
            for phrase in BANNED_LEARNER_PHRASES:
                if phrase in plain:
                    msg = f"{ch_id}:{label} contains banned phrase '{phrase}'"
                    if is_migrated or strict_banned:
                        ch_errors.append(msg)
                    else:
                        ch_warnings.append(msg)
            for m in TONE_RE.finditer(plain):
                w = m.group(0)
                tone_hits[w] = tone_hits.get(w, 0) + 1

        tone_total = sum(tone_hits.values())
        if strict_tone and tone_total > 0:
            ch_errors.append(f"{ch_id} tone/analogy hits={tone_total} (strict mode)")

        # 5. Prose-only depth check (exclude <svg>, <pre>, <table> so tables/code can't hide thin explanations)
        sec_prose_list = []
        pre_total = 0
        for sid, s in secs.items():
            raw_html = s.get("fullHtml") or (s.get("bridgeHtml", "") + s.get("afterHtml", ""))
            no_blocks = re.sub(r"<svg\b.*?</svg>|<pre\b.*?</pre>|<table\b.*?</table>", " ", raw_html, flags=re.S | re.I)
            prose_len = len(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", no_blocks)).strip())
            sec_prose_list.append((sid, prose_len))
            pre_total += len(re.findall(r"<pre\b", raw_html, flags=re.I))
        avg_prose = (sum(n for _, n in sec_prose_list) // len(sec_prose_list)) if sec_prose_list else 0
        thin_secs = [f"{sid}({n})" for sid, n in sec_prose_list if n < 1800]
        if avg_prose < 2200:
            ch_warnings.append(f"thin prose: avg={avg_prose}/sec (<2200; B01=5269, B02=3769)")
        if thin_secs:
            ch_warnings.append(f"thin sections(<1800 prose chars): {', '.join(thin_secs)}")

        errors.extend(f"[{ch_id}] {e}" for e in ch_errors)
        reports.append({
            "chapter": ch_id,
            "sections": len(secs),
            "grouped_pages": len(d.get("pages", [])),
            "fullHtml_sections": sum(1 for s in secs.values() if s.get("fullHtml")),
            "avg_prose_per_sec": avg_prose,
            "pre_blocks": pre_total,
            "thin_sections": thin_secs,
            "tone_hits": tone_total,
            "top_tone": sorted(tone_hits.items(), key=lambda kv: -kv[1])[:6],
            "errors": ch_errors,
            "warnings": ch_warnings,
        })
    return errors, reports


def check_part1_optional() -> tuple[list[str], dict]:
    errors: list[str] = []
    pages_path = REC / "part1-pages.json"
    keep_path = REC / "part1-optional-keep.json"
    if not pages_path.is_file() or not keep_path.is_file():
        return ["missing part1-pages.json or part1-optional-keep.json"], {}
    p1 = json.loads(pages_path.read_text(encoding="utf-8"))
    keep = json.loads(keep_path.read_text(encoding="utf-8"))
    valid_pages = {pg["id"] for ch in p1["chapters"] for pg in ch["pages"]}
    keep_pages = keep.get("pages", {})
    missing = valid_pages - set(keep_pages.keys())
    extra = set(keep_pages.keys()) - valid_pages
    if missing:
        errors.append(f"part1-optional-keep missing pages: {sorted(missing)}")
    if extra:
        errors.append(f"part1-optional-keep unknown pages: {sorted(extra)}")
    dist: dict[int, int] = {}
    total = 0
    for pid, qids in keep_pages.items():
        if len(qids) != len(set(qids)):
            errors.append(f"part1-optional-keep duplicate IDs in {pid}")
        dist[len(qids)] = dist.get(len(qids), 0) + 1
        total += len(qids)
    if keep.get("total_optional_shown") != total:
        errors.append(f"total_optional_shown mismatch: meta={keep.get('total_optional_shown')} actual={total}")
    return errors, {"pages": len(keep_pages), "optional_shown": total, "dist": dict(sorted(dist.items()))}


def check_mutability_terms() -> tuple[list[str], list[str]]:
    """Verify edited Part I JSON sources use ミュータブル/イミュータブル (protecting 可変長/不変条件)."""
    warnings: list[str] = []
    for fn in ("part1-oop-additions.json", "part1-details.json", "part1-supplements-v2.json"):
        p = REC / fn
        if not p.is_file():
            continue
        raw = p.read_text(encoding="utf-8")
        cleaned = raw.replace("可変長", "").replace("不変条件", "")
        cleaned = cleaned.replace("以前は「可変」", "").replace("以前は「不可変」「不変」", "")
        k_n = cleaned.count("可変") + cleaned.count("不可変")
        if k_n:
            warnings.append(f"{fn}: {k_n} leftover 可変/不可変 occurrence(s)")
    return [], warnings


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--chapters", nargs="*", help="Filter Part II chapters (e.g. B01 B03)")
    ap.add_argument("--strict-tone", action="store_true", help="Fail if tone/analogy hits > 0")
    ap.add_argument("--strict-banned", action="store_true", help="Fail on banned phrases even in unmigrated (non-fullHtml) chapters")
    ap.add_argument("--json", action="store_true", help="Emit JSON output")
    args = ap.parse_args()

    ch_filter = [c.upper() for c in args.chapters] if args.chapters else None
    p2_errors, p2_reports = check_part2(ch_filter, args.strict_tone, args.strict_banned)
    opt_errors, opt_info = check_part1_optional()
    mut_errors, mut_warnings = check_mutability_terms()
    all_errors = p2_errors + opt_errors + mut_errors

    if args.json:
        print(json.dumps({
            "errors": all_errors,
            "warnings": mut_warnings,
            "part2": p2_reports,
            "part1_optional": opt_info,
        }, ensure_ascii=False, indent=2))
    else:
        print("=== R8 Consistency Audit (schema / punts / banned / tone / mutability) ===")
        for r in p2_reports:
            status = "FAIL" if r["errors"] else "PASS"
            tone_note = f"tone_hits={r['tone_hits']} {r['top_tone']}" if r["tone_hits"] else "tone=clean"
            warn_note = f" | legacy_banned={len(r['warnings'])}" if r["warnings"] else ""
            print(
                f"  {r['chapter']} {status} (secs={r['sections']}, pages={r['grouped_pages']}, "
                f"fullHtml={r['fullHtml_sections']}, prose/sec={r['avg_prose_per_sec']}, pre={r['pre_blocks']}) | {tone_note}{warn_note}"
            )
            for e in r["errors"]:
                print(f"     ERROR: {e}")
            for w in r["warnings"]:
                print(f"     WARN : {w}")
        print(f"  Part I optional-keep: {'FAIL' if opt_errors else 'PASS'} {opt_info}")
        for e in opt_errors:
            print(f"     ERROR: {e}")
        if mut_warnings:
            print("  Mutability notes:", "; ".join(mut_warnings))
        else:
            print("  Mutability terminology: PASS (ミュータブル/イミュータブル clean)")

    return 1 if all_errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
