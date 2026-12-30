"""Quality/integrity linter for Part I bodies and legacy addition guides.

Checks ONLY real defects (never mechanical character counts, paragraph counts,
or fake "1.5x" length ratios):
  - F-string accidents (`{{` / `}}`, `json.dumps((...`)
  - Banned expressions (`旧教材`, `旧資料`, `可変`, `不可変`, etc.)
  - Missing `r8-compact-table` / `edu-table` class on `<table>`
  - Broken SVG XML
  - Unbalanced `<details>` / `<pre>` tags inside unified bodies
  - Residual two-story `詳解：` heading inside unified bodies

Length/paragraph/SVG counts are printed strictly as informational metrics,
and unified chapter reports include both `base_only` and `old_add` (`old_REAL`)
so regressions from dropped addition guides are never hidden.
"""
from __future__ import annotations

import argparse
import html as htmllib
import json
import re
import xml.etree.ElementTree as ET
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

ADDITION_FILES = (
    "part1-oop-additions.json",
    "part1-c15-additions.json",
    "part1-c16-additions.json",
    "part1-feedback-guides.json",
)


def measure(html: str) -> dict:
    # Pure prose (informational only): exclude SVG, pre, details, table, figcaption, headings, tags, whitespace
    pp = re.sub(r"<svg\b[\s\S]*?</svg>", " ", html, flags=re.I)
    pp = re.sub(r"<pre\b[\s\S]*?</pre>", " ", pp, flags=re.I)
    pp = re.sub(r"<details\b[^>]*>[\s\S]*?</details>", " ", pp, flags=re.I)
    pp = re.sub(r"<table\b[\s\S]*?</table>", " ", pp, flags=re.I)
    pp = re.sub(r"<figcaption\b[\s\S]*?</figcaption>", " ", pp, flags=re.I)
    pp = re.sub(r"<h[1-6]\b[\s\S]*?</h[1-6]>", " ", pp, flags=re.I)
    pp_txt = re.sub(r"\s+", "", htmllib.unescape(re.sub(r"<[^>]+>", "", pp)))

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

    # Defect lint text (visible prose + table + code, excluding SVG markup)
    no_svg = re.sub(r"<svg\b[\s\S]*?</svg>", " ", html, flags=re.I)
    lint_txt = htmllib.unescape(re.sub(r"<[^>]+>", " ", no_svg))
    lint_hits = []
    for pat, msg in BANNED_PATTERNS:
        m = re.search(pat, lint_txt)
        if m:
            lint_hits.append(f"{m.group(0)}: {msg}")

    for blk in re.findall(r'<pre class="r8-cmd-walkthrough"><code>([\s\S]*?)</code></pre>', html):
        if re.search(r"(^|\n)\s*#", blk):
            lint_hits.append("walkthrough内に # コメントがあります。折り畳み行解説へ移してください。")
            break

    for tbl in re.findall(r"<table\b[^>]*>", html, flags=re.I):
        if "r8-compact-table" not in tbl and "edu-table" not in tbl:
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


def check_html_integrity(html: str, label: str) -> list[str]:
    errs: list[str] = []
    for tag in ("details", "pre"):
        opens = len(re.findall(rf"<{tag}\b", html, flags=re.I))
        closes = len(re.findall(rf"</{tag}\s*>", html, flags=re.I))
        if opens != closes:
            errs.append(f"{label}: <{tag}> タグの開閉数が不一致です (open={opens}, close={closes})")
    for i, svg in enumerate(re.findall(r"<svg\b[\s\S]*?</svg>", html, flags=re.I), 1):
        try:
            ET.fromstring(svg)
        except Exception as exc:
            errs.append(f"{label} SVG#{i} XML invalid: {exc}")
    # Duplicate data-reviewed-term inside the same section
    terms = re.findall(r'data-reviewed-term="([^"]+)"', html)
    seen = set()
    dups = []
    for t in terms:
        if t in seen and t not in dups:
            dups.append(t)
        seen.add(t)
    if dups:
        errs.append(f"{label}: data-reviewed-term 重複: {', '.join(dups)}")
    return errs


def load_old_additions_pp() -> dict[str, int]:
    totals: dict[str, int] = {}
    for fn in ADDITION_FILES:
        p = REC / fn
        if not p.exists():
            continue
        data = json.loads(p.read_text(encoding="utf-8"))
        for sid, val in data.items():
            h = val.get("html", val.get("body", "")) if isinstance(val, dict) else str(val)
            totals[sid] = totals.get(sid, 0) + measure(h)["pure_prose"]
    return totals


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--entries", nargs="*", help="Lint specific legacy addition stable_ids")
    ap.add_argument("--strict-all", action="store_true", help="Lint all legacy addition entries")
    args = ap.parse_args()

    contract = json.loads(CONTRACT_PATH.read_text(encoding="utf-8"))
    files_cache: dict[str, dict] = {}
    hard_fails: list[tuple[str, str, list[str], dict]] = []
    target_set = set(args.entries) if args.entries else None
    found_targets = set()
    checked = 0

    # Skip legacy addition entries that are superseded by unified part1-c*-body.json
    unified_sids: set[str] = set()
    base_path = REC / "part1-c05-c16-baselines.json"
    if base_path.exists():
        for cid in json.loads(base_path.read_text(encoding="utf-8"))["chapters"]:
            bp = REC / f"part1-{cid.lower()}-body.json"
            if bp.exists():
                unified_sids.update(json.loads(bp.read_text(encoding="utf-8")).keys())

    for item in contract["entries"]:
        sid = item["sid"]
        fn = item["file"]
        if fn not in files_cache:
            files_cache[fn] = json.loads((REC / fn).read_text(encoding="utf-8"))
        data = files_cache[fn]
        if sid not in data:
            hard_fails.append((sid, fn, [f"{fn} にエントリ {sid} が見つかりません"], {}))
            continue
        if target_set is not None:
            if sid not in target_set:
                continue
            found_targets.add(sid)
        elif sid in unified_sids:
            continue
        checked += 1
        m = measure(data[sid]["html"])
        # Only real lint/defect checks (no mechanical length/paragraph gating)
        errs = list(m["lint_hits"])
        errs.extend(check_html_integrity(data[sid]["html"], f"{fn}:{sid}"))
        if errs:
            hard_fails.append((sid, fn, errs, m))

    if target_set is not None:
        for sid in sorted(target_set - found_targets):
            hard_fails.append((sid, "?", [f"contract に {sid} が未登録です"], {}))

    unified_errs = check_unified_chapters()
    if unified_errs:
        hard_fails.append(("C05-C16-unified", "part1-c*-body.json", unified_errs, {}))

    if hard_fails:
        print(f"FAIL ({len(hard_fails)} entries have real lint/HTML/SVG defects):")
        for sid, fn, errs, m in hard_fails:
            meta = f"pp={m.get('pure_prose', '?')} p={m.get('paragraphs', '?')}" if m else ""
            print(f"  [FAIL] {sid:24s} ({fn}) {meta}")
            for e in errs:
                print(f"         - {e}")
        return 1

    print(f"PASS Part I lint/integrity check: {checked} addition entries clean (length gating disabled; counts are informational only)")
    return 0


def check_unified_chapters() -> list[str]:
    base_path = REC / "part1-c05-c16-baselines.json"
    if not base_path.exists():
        return []
    baselines = json.loads(base_path.read_text(encoding="utf-8"))["chapters"]
    old_adds = load_old_additions_pp()
    errs: list[str] = []
    present = 0
    total_base = 0
    total_real_old = 0
    total_new = 0
    total_svgs = 0
    info_lines: list[str] = []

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
            errs.extend(check_html_integrity(h, f"{cid}.{sid}"))
            ch_pp += m["pure_prose"]
            ch_svg += m["svgs"]

        ch_add = sum(old_adds.get(sid, 0) for sid in spec.get("sections", {}))
        ch_real_old = spec["base_total"] + ch_add
        total_base += spec["base_total"]
        total_real_old += ch_real_old
        total_new += ch_pp
        total_svgs += ch_svg
        ratio_real = ch_pp / max(1, ch_real_old)
        info_lines.append(
            f"     {cid}: base_only={spec['base_total']:5d} + old_add={ch_add:5d} = old_REAL={ch_real_old:5d} -> now={ch_pp:5d} ({ratio_real:.2f}x) | svgs={ch_svg}"
        )

    if present:
        print(
            f"Unified C05-C16 info (no length gate): {present}/12 chapters | "
            f"old_REAL={total_real_old} (base_only={total_base} + old_add={total_real_old - total_base}) -> "
            f"now={total_new} ({total_new/max(1,total_real_old):.2f}x) | svgs={total_svgs} | lint_errs={len(errs)}"
        )
        for line in info_lines:
            print(line)
    return errs


if __name__ == "__main__":
    raise SystemExit(main())
