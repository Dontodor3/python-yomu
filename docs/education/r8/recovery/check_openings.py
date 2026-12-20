"""Lightweight regression check for abrupt scenario-first openings in Part I.

Flags regular Part I sections whose first paragraph jumps straight into a scenario
(e.g. '〜とします。', '〜考えます。') without first framing what/why or connecting
to prior sections. Heuristic only: always pair with human-oriented reading check.

Usage:
    python docs/education/r8/recovery/check_openings.py <path/to/python-yomu-remix.html>
    python docs/education/r8/recovery/check_openings.py --max-flagged 46 <html_path>
"""
import argparse, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PART1_IDS = ROOT / "docs/education/r8/recovery/part1-ids.json"

BRIDGE_WORDS = (
    "この節では", "これまで", "前節", "前の節", "ここまでは", "ここでは", "ここからは",
    "この章", "なぜ", "ため", "理由", "困", "整理", "区別", "比べ",
    "実際の", "防ぐ", "防ぎ", "必要", "違い", "変わ", "読みやす", "混乱", "見分け",
)
SCENARIO_CUES = (
    "とします", "考えます", "したいと", "作ります", "記録した", "記録します", "求めます",
    "必要だと", "割って", "割り、", "以上なら", "以下なら", "円", "個", "人", "kg", "℃",
    "表せます", "場合と", "違います", "入力しました", "探します", "表示します", "代入します",
    "まとめます", "比較します", "表します", "在庫リスト", "地図上", "二日間", "ある店",
    "二つの店舗", "午前と午後", "税抜価格", "注文の金額", "2と3", "3 + 4", "2 + 3",
)


def scan(html_path: Path):
    text = html_path.read_text(encoding="utf-8")
    m = re.search(r'<script[^>]*id="data[^"]*"[^>]*>(.*?)</script>', text, re.S)
    if not m:
        raise SystemExit("ERROR: embedded lessons JSON not found")
    lessons = json.loads(m.group(1))
    p1 = set(json.loads(PART1_IDS.read_text(encoding="utf-8")))

    flagged = []
    total = 0
    for l in lessons:
        sid = l.get("stable_id")
        if sid not in p1 or sid.endswith("-check") or sid.endswith("-gate"):
            continue
        total += 1
        ps = re.findall(r"<p>(.*?)</p>", l["body"], re.S)
        fp = re.sub(r"<[^>]+>", "", ps[0]).strip() if ps else ""
        first_sent = fp.split("。")[0] + "。" if "。" in fp else fp
        has_bridge = any(k in first_sent for k in BRIDGE_WORDS)
        has_scenario = any(k in first_sent for k in SCENARIO_CUES)
        if not has_bridge and has_scenario:
            flagged.append((sid, l["id"], l["title"], first_sent))
    return total, flagged


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html", type=Path)
    ap.add_argument("--max-flagged", type=int, default=None)
    args = ap.parse_args()

    total, flagged = scan(args.html)
    print(f"Openings scan: {len(flagged)}/{total} regular Part I sections flagged as likely abrupt")
    for sid, lid, title, fs in flagged:
        print(f"  - {sid:22s} ({lid:7s}) {title}: {fs[:80]}")
    if args.max_flagged is not None and len(flagged) > args.max_flagged:
        print(f"FAIL: flagged {len(flagged)} > allowed {args.max_flagged}")
        sys.exit(1)


if __name__ == "__main__":
    main()
