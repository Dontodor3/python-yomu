"""Deterministic depth and quality gate for Part I addition guides.

Prevents thin cheat-sheet entries (lots of SVG/code/table markup, almost no prose)
from silently passing verification. Driven by part1-depth-contract.json.

Modes:
  default (used by r8_verify.py):
    - Hard-FAILs (exit 1) on any entry with passes=true that falls below its contract
      OR has lint/f-string/banned-word defects.
    - Prints [DEBT] counts for entries with passes=false so backlog stays visible.
  --entries sid1 sid2 ...:
    - Hard-FAILs (exit 1) if any specified entry fails its threshold or lint checks.
  --strict-all:
    - Hard-FAILs (exit 1) if ANY entry in the contract fails its threshold or lint checks.
"""
from __future__ import annotations

import argparse
import html as htmllib
import json
import re
import sys
from pathlib import Path

REC = Path(__file__).resolve().parent
CONTRACT_PATH = REC / "part1-depth-contract.json"

BANNED_PATTERNS = [
    (r"旧教材", "旧教材への参照が残っています。本編内で完結させてください。"),
    (r"旧資料", "旧資料への参照が残っています。"),
    (r"可変(?!長)", "型の性質は「ミュータブル」へ統一してください（「可変長」は可）。"),
    (r"不可変", "型の性質は「イミュータブル」へ統一してください。"),
    (r"なの？|いいの？", "落ち着いた「です・ます」調へ統一してください。"),
    (r"たい焼き|付箋|ホワイトボード|印刷済み", "禁止されたたとえ表現が残っています。"),
    (r"道具|部品", "曖昧な言い換え（道具・部品）を具体的な概念語へ直してください。"),
    (r"取り込[むみめ]", "曖昧語「取り込む」を「読み込む」「importする」等へ直してください。"),
    (r"！", "過剰な感嘆符（！）を除いてください。"),
    (r"\{\{|\}\}", "f-stringの二重括弧 {{ / }} が未展開のまま残っています。"),
    (r"json\.dumps\(\(\d", "f-string事故の疑い：json.dumps((1, 2)) のような集合リテラル誤表記です。"),
]


def measure(html: str) -> dict:
    # Pure prose: exclude SVG, pre, details, table, figcaption, headings, tags, whitespace
    pp = re.sub(r"<svg\b[\s\S]*?</svg>", " ", html, flags=re.I)
    pp = re.sub(r"<pre\b[\s\S]*?</pre>", " ", pp, flags=re.I)
    pp = re.sub(r"<details\b[^>]*>[\s\S]*?</details>", " ", pp, flags=re.I)
    pp = re.sub(r"<table\b[\s\S]*?</table>", " ", pp, flags=re.I)
    pp = re.sub(r"<figcaption\b[\s\S]*?</figcaption>", " ", pp, flags=re.I)
    pp = re.sub(r"<h[1-6]\b[\s\S]*?</h[1-6]>", " ", pp, flags=re.I)
    pp_txt = re.sub(r"\s+", "", htmllib.unescape(re.sub(r"<[^>]+>", "", pp)))

    # Paragraphs outside SVG/details/table
    pm = re.sub(r"<svg\b[\s\S]*?</svg>", "", html, flags=re.I)
    pm = re.sub(r"<details\b[^>]*>[\s\S]*?</details>", "", pm, flags=re.I)
    pm = re.sub(r"<table\b[\s\S]*?</table>", "", pm, flags=re.I)
    ps = [
        re.sub(r"\s+", "", htmllib.unescape(re.sub(r"<[^>]+>", "", x)))
        for x in re.findall(r"<p\b[^>]*>([\s\S]*?)</p>", pm, flags=re.I)
    ]
    ps = [x for x in ps if x]
    p_count = len(ps)
    avg_p = sum(len(x) for x in ps) // p_count if p_count else 0
    max_p = max((len(x) for x in ps), default=0)

    # Lint text (visible prose + table + code, excluding SVG markup comments/coords)
    no_svg = re.sub(r"<svg\b[\s\S]*?</svg>", " ", html, flags=re.I)
    lint_txt = htmllib.unescape(re.sub(r"<[^>]+>", " ", no_svg))
    lint_hits = []
    for pat, msg in BANNED_PATTERNS:
        m = re.search(pat, lint_txt)
        if m:
            lint_hits.append(f"{m.group(0)}: {msg}")

    # No '#' teaching comments in walkthrough code
    for blk in re.findall(r'<pre class="r8-cmd-walkthrough"><code>([\s\S]*?)</code></pre>', html):
        if re.search(r"(^|\n)\s*#", blk):
            lint_hits.append("walkthrough内に # コメントがあります。折り畳み行解説へ移してください。")
            break

    # Every table must use r8-compact-table
    for tbl in re.findall(r"<table\b[^>]*>", html, flags=re.I):
        if "r8-compact-table" not in tbl:
            lint_hits.append('table に class="r8-compact-table" がありません（スマホ崩れ防止）。')
            break

    svgs = len(re.findall(r"<svg\b", html, flags=re.I))
    return {
        "pure_prose": len(pp_txt),
        "paragraphs": p_count,
        "avg_p": avg_p,
        "max_p": max_p,
        "svgs": svgs,
        "lint_hits": lint_hits,
    }


def check_entry(sid: str, spec: dict, m: dict) -> list[str]:
    errs = []
    min_pp = spec["min_pure_prose"]
    min_p = spec["min_paragraphs"]
    avg_lo, avg_hi = spec.get("avg_para_range", [70, 170])
    max_lim = spec.get("max_single_para", 279)

    if m["pure_prose"] < min_pp:
        diff = min_pp - m["pure_prose"]
        errs.append(f"純地の文 {m['pure_prose']}字 < 下限 {min_pp}字（あと {diff}字不足。理由・仕組み・過程・反例を地の文で加筆してください）")
    if m["paragraphs"] < min_p:
        errs.append(f"段落数 {m['paragraphs']} < 下限 {min_p}（説明段落を分割・加筆してください）")
    if m["paragraphs"] > 0 and not (avg_lo <= m["avg_p"] <= avg_hi):
        errs.append(f"段落平均 {m['avg_p']}字 が推奨範囲 {avg_lo}〜{avg_hi}字 外です")
    if m["max_p"] > max_lim:
        errs.append(f"最長段落 {m['max_p']}字 > 上限 {max_lim}字（読みやすく分割してください）")
    errs.extend(m["lint_hits"])
    return errs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--entries", nargs="*", help="Strictly verify specific entry stable_ids")
    ap.add_argument("--strict-all", action="store_true", help="Fail if ANY contract entry fails")
    args = ap.parse_args()

    contract = json.loads(CONTRACT_PATH.read_text(encoding="utf-8"))
    files_cache: dict[str, dict] = {}
    hard_fails: list[tuple[str, str, list[str], dict]] = []
    debt: list[tuple[str, str, dict, int]] = []
    passed_req = 0

    target_set = set(args.entries) if args.entries else None
    found_targets = set()

    for item in contract["entries"]:
        sid = item["sid"]
        fn = item["file"]
        if fn not in files_cache:
            files_cache[fn] = json.loads((REC / fn).read_text(encoding="utf-8"))
        data = files_cache[fn]
        if sid not in data:
            hard_fails.append((sid, fn, [f"{fn} にエントリ {sid} が見つかりません"], {}))
            continue

        if target_set is not None and sid in target_set:
            found_targets.add(sid)

        m = measure(data[sid]["html"])
        errs = check_entry(sid, item, m)
        is_strict = args.strict_all or (target_set is not None and sid in target_set) or item.get("passes", False)

        if target_set is not None and sid not in target_set:
            continue

        if errs:
            if is_strict:
                hard_fails.append((sid, fn, errs, m))
            else:
                debt.append((sid, fn, m, item["min_pure_prose"]))
        else:
            if item.get("passes", False) or (target_set is not None and sid in target_set):
                passed_req += 1

    if target_set is not None:
        missing = target_set - found_targets
        for sid in sorted(missing):
            hard_fails.append((sid, "?", [f"contract に {sid} が未登録です"], {}))

    if debt:
        print(f"DEBT ({len(debt)} pending entries below contract threshold):")
        for sid, fn, m, min_pp in debt:
            diff = max(0, min_pp - m["pure_prose"])
            print(f"  [DEBT] {sid:24s} ({fn}) pp={m['pure_prose']:4d}/{min_pp} (-{diff:4d}) p={m['paragraphs']:2d} avg={m['avg_p']:3d}")

    unified_errs = check_unified_chapters()
    if unified_errs:
        hard_fails.append(("C05-C16-unified", "part1-c*-body.json", unified_errs, {}))

    if hard_fails:
        print(f"FAIL ({len(hard_fails)} required/target entries violated depth contract):")
        for sid, fn, errs, m in hard_fails:
            meta = f"pp={m.get('pure_prose', '?')} p={m.get('paragraphs', '?')} avg={m.get('avg_p', '?')}" if m else ""
            print(f"  [FAIL] {sid:24s} ({fn}) {meta}")
            for e in errs:
                print(f"         - {e}")
        return 1

    print(f"PASS Part I depth gate: {passed_req} required/target entries passed (debt={len(debt)})")
    return 0


def check_unified_chapters() -> list[str]:
    base_path = REC / "part1-c05-c16-baselines.json"
    if not base_path.exists():
        return []
    import xml.etree.ElementTree as ET
    baselines = json.loads(base_path.read_text(encoding="utf-8"))["chapters"]
    errs: list[str] = []
    present = 0
    total_base = 0
    total_new = 0
    total_svgs = 0
    for cid, spec in sorted(baselines.items()):
        p = REC / f"part1-{cid.lower()}-body.json"
        if not p.exists():
            continue
        present += 1
        data = json.loads(p.read_text(encoding="utf-8"))
        ch_pp = 0
        ch_svg = 0
        for sid, entry in data.items():
            h = entry["body"] if isinstance(entry, dict) else entry
            m = measure(h)
            no_svg_pre = re.sub(r"<svg\b[\s\S]*?</svg>", " ", h, flags=re.I)
            no_svg_pre = re.sub(r"<pre\b[\s\S]*?</pre>", " ", no_svg_pre, flags=re.I)
            vt = htmllib.unescape(re.sub(r"<[^>]+>", " ", no_svg_pre))
            for pat, msg in BANNED_PATTERNS:
                if pat in (r"\{\{|\}\}",):
                    continue
                if re.search(pat, vt):
                    errs.append(f"{cid}.{sid}: {msg}")
            if "詳解：" in vt:
                errs.append(f"{cid}.{sid}: 二階建て詳解見出し残存")
            for tbl in re.findall(r"<table\b[^>]*>", h, flags=re.I):
                if "r8-compact-table" not in tbl and "edu-table" not in tbl:
                    errs.append(f"{cid}.{sid}: table class missing")
                    break
            for i, svg in enumerate(re.findall(r"<svg\b[\s\S]*?</svg>", h, flags=re.I), 1):
                try:
                    ET.fromstring(svg)
                except Exception as exc:
                    errs.append(f"{cid}.{sid} SVG#{i} XML invalid: {exc}")
            ch_pp += m["pure_prose"]
            ch_svg += m["svgs"]
        total_base += spec["base_total"]
        total_new += ch_pp
        total_svgs += ch_svg
        ratio = ch_pp / spec["base_total"]
        if ch_pp < spec["min_1_5x"]:
            errs.append(f"{cid}: pure_prose {ch_pp} < 1.50x baseline {spec['min_1_5x']} ({ratio:.2f}x)")
    if present:
        print(f"Unified C05-C16 check: {present}/12 chapters | base={total_base} -> new={total_new} ({total_new/max(1,total_base):.2f}x) | svgs={total_svgs} | errs={len(errs)}")
    return errs


if __name__ == "__main__":
    raise SystemExit(main())
