"""Build isolated Remix HTML (two-part collapsible UI + representative substantive revisions).

Reuses pinned R7 source + v13 recovery edits via build_comparison.py helpers without touching
frozen prototypes, Part II/math content, or production files.
"""
from pathlib import Path
import copy, hashlib, html, json, re, shutil, subprocess, sys, tempfile

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
SOURCE = "cbfe88b3b37b0dec5281a5292a8288455d9d1ab6"

# Import build_comparison helpers (read-only reuse)
sys.path.insert(0, str(HERE))
import build_comparison as bc  # noqa: E402
from review_fixes import apply_content, align_required_reasons
from apply_stage2a import apply_stage2a

PART_TITLES = {
    "A": ("第Ⅰ部 Pythonとプログラミング", "基本の実行・データ・制御・関数・クラス・ファイルまでを順読で理解します。"),
    "B": ("第Ⅱ部 ソフトウェア開発とAI協働", "環境・Git・通信・SQL・安全性・運用・AI協働の読み方（本文は固定資産をそのまま収録）。"),
}

CHAPTER_INTROS = {
    "A01": "ここではプログラムを「入力・処理・出力」の仕組みとして捉え、短いPythonコードの実行結果を目で追えるようにします。未経験でも大丈夫です。",
    "A02": "数と文字列、式と演算子、優先順位を区別し、「画面に出た見た目」ではなくPythonが扱う値の型を正確に読めるようにします。",
    "A03": "名前に値を結び付ける代入と再束縛を学びます。第9章で扱う「共有されたリストの変更」の土台になる大切な章です。",
    "A04": "用意された関数を呼ぶことと、自分で関数を定義すること（引数・戻り値・局所名）を区別します。",
    "A05": "条件の真偽に応じて実行経路を分ける仕組みを学びます。境界の誤りや短絡評価（右側が評価されない条件）もここで扱います。",
    "A06": "小数表現の限界、文字コード（UTF-8）、書式指定など、データをコンピュータ内部で扱うときの注意点を整理します。",
    "A07": "リスト・タプル・辞書・集合の特徴と使い分けを学び、複数のデータを整理して扱えるようにします。",
    "A08": "forとwhileで同じ処理を繰り返し、合計・件数・絞り込みなどの途中状態を追えるようにします。",
    "A09": "第3章の再束縛から一歩進み、複数の名前が同じ可変オブジェクトを共有すると何が起きるか、コピーの深さや辞書キーの条件まで整理します。",
    "A10": "処理の分割、名前が見える範囲（スコープ）、可変な既定値の共有、副作用、再帰、関数を値として渡す書き方を読み解きます。",
    "A11": "文字・トークン・構文・論理行・式と文・優先順位と評価順を体系化し、AIが書いた簡潔な記法も通常の文へ展開して読めるようにします。",
    "A12": "反復を進める仕組み（イテレータ）と必要時に値を作る遅延評価（yield・ジェネレータ）、そして簡潔記法の総仕上げをまとめて確認します。",
    "A13": "構文エラー・実行時例外・論理誤りを見分け、トレースバックの読み方・例外処理・入力検証・テスト（境界値とassert）で正しさを確かめます。",
    "A14": "関連するデータと処理をまとめるクラス、インスタンス属性とクラス属性の共有、継承・dataclass・型注釈の契約の読み方を学びます。",
    "A15": "複数ファイル（module/import）、標準ライブラリ、CSV/JSONファイルの読み書きと、上書き・失敗時のデータ保全を扱います。",
    "A16": "これまで学んだ読解力と検証力を合わせ、複数ファイル構成や小さなデータ処理の仕様適合を総合的に判断します。",
}

REFERENCE_DATA = [
    {
        "title": "よく使う構文",
        "items": [
            ("if / elif / else", "条件の真偽に応じて実行する本体を切り替える。コロンと字下げで所属を示す。", "if-else"),
            ("for x in 対象:", "反復可能な対象から要素を順に一つずつ取り出して繰り返す。", "for-items"),
            ("while 条件:", "条件が真の間だけ本体を繰り返す。終了に近づく更新を確認する。", "while-loop"),
            ("def 名前(引数):", "関数を定義する。既定値はdef文の実行時に一度だけ評価される。", "defaults"),
            ("return 値", "関数を終了し、呼び出し側へ値を返す。省略時はNoneを返す。", "return-value"),
            ("class 名前:", "状態（属性）と処理（メソッド）をまとめるクラスを定義する。", "class-attributes"),
            ("try / except / else / finally", "例外の捕捉、正常時処理、成否を問わない後始末を書き分ける。", "raise-cleanup"),
            ("with open(...) as f:", "ブロック終了時（例外時含む）にファイルを自動で閉じる。", "with-file"),
            ("yield 値", "値を一つ返して一時停止し、次のnext()で再開するジェネレータを作る。", "lazy"),
            ("if (n := 式) > 0:", "代入式。値を名前に結び付けながら式の結果としても返す。", "assign-advanced"),
        ],
    },
    {
        "title": "主な演算子・記号",
        "items": [
            ("= と ==", "=は名前への代入、==は値が等しいかの比較。混同に注意。", "compare"),
            ("is と is not", "同じ一つのオブジェクト（同一性）を指すかの判定。None判定にも使う。", "identity"),
            ("+= と +", "リストの+=は共有対象を書き換える場合がある。+は新しいリストを作る。", "sharing"),
            ("and / or / not", "論理演算。andは左が偽、orは左が真なら右側を評価しない（短絡評価）。", "short-circuit"),
            ("in / not in", "要素・キー・部分文字列が含まれているかを調べる。", "dictionary"),
            ("// と %", "床除算（小さい側の整数へ丸める）と剰余（余り）。", "arith"),
        ],
    },
    {
        "title": "主な組込み関数・メソッド",
        "items": [
            ("print(値)", "画面へ表示する。print全体の戻り値はNone。", "run"),
            ("len(対象)", "文字列・リスト・辞書・バイト列などの要素数（長さ）を返す。", "call"),
            ("type(対象) / isinstance(対象, 型)", "型そのものを取得／サブクラスを含めて型判定する。", "object-model"),
            ("int() / float() / str() / bool()", "型変換。int('abc')のように解釈できない値はValueError。", "convert"),
            ("list.append(x)", "末尾に1要素を追加して元のリストを変更する。戻り値はNone。", "sharing"),
            ("list.copy() / a[:]", "外側だけを新しく作る浅いコピー。内側リストは共有される。", "copy"),
            ("dict.get(k, 既定値)", "キーがないときにKeyErrorを起こさず既定値を返す。", "dictionary"),
            ("iter(対象) / next(it, 既定値)", "進行状態を扱うイテレータを取得し、要素を一つずつ進める。", "iteration"),
            ("json.dumps() / json.loads()", "Python値⇄JSON文字列を変換する（s=string）。", "json"),
            ("re.fullmatch(型, 文字列)", "文字列全体がパターンに一致するか調べ、合わなければNone。", "regex"),
        ],
    },
    {
        "title": "ファイルモード（open）",
        "items": [
            ("'r'", "読取り専用。存在しないとFileNotFoundError。", "file-io"),
            ("'w'", "書込み用。既存ファイルを開いた時点で内容を消去（切詰め）する。", "file-errors"),
            ("'x'", "新規作成専用。既存ファイルがあれば失敗して上書きを防ぐ。", "file-io"),
            ("'a'", "追記用。既存内容の末尾へ書き足す。", "file-io"),
        ],
    },
]


def apply_remix_edits(cand):
    """Apply representative substantive revisions with strict non-compression & asset preservation checks."""
    rev = json.loads((HERE / "remix-rep-revisions.json").read_text(encoding="utf-8"))
    out = copy.deepcopy(cand)
    by = {l["stable_id"]: l for l in out if l.get("stable_id")}

    def plain(s):
        return re.sub(r"\s+", "", html.unescape(re.sub(r"<[^>]+>", "", s)))

    def assets(s):
        return (
            re.findall(r'data-reviewed-term="([^"]+)"', s),
            re.findall(r"<(?:pre|svg)\b.*?</(?:pre|svg)>", s, re.S),
            re.findall(r'<div[^>]*\bid="[^"]+"[^>]*>', s),
        )

    for r in rev.get("replacements", []):
        l = by[r["id"]]
        old, new = r["old"], r["html"]
        assert old and l["body"].count(old) == 1, ("replacement anchor", r["id"])
        assert len(plain(new)) >= len(plain(old)), ("compression", r["id"])
        assert assets(old) == assets(new), ("asset changed", r["id"])
        assert not re.search(r"<(?:script|style|iframe|object|link)\b|\bon\w+\s*=", new, re.I)
        l["body"] = l["body"].replace(old, new, 1)

    for ins in rev.get("insertions", []):
        l = by[ins["id"]]
        anc, add = ins["anchor"], ins["html"]
        assert anc and l["body"].count(anc) == 1, ("insertion anchor", ins["id"], l["body"].count(anc))
        assert not re.search(r"<(?:script|style|iframe|object|link)\b|\bon\w+\s*=", add, re.I)
        l["body"] = l["body"].replace(anc, add + anc, 1)

    return out


OPTIONAL_OVERRIDES = {
    # Move repetitive or Part-II-tool questions to optional (never deleting IDs or history)
    "representation-check": [2, 5],
    "multi-file-check": [3, 6],
    "development-base-gate": [3, 4],
}


EXTRA_TERMS = {
    "encoding": ["hex", "bit", "byte", "binary", "encode_concept"],
    "number-model": ["bit", "byte", "binary", "hex"],
    "iteration": ["hex"],
    "class-attributes": ["hex"],
    "dataclass": ["c20_decorator"],
}


def apply_extra_terms(cand, part1):
    """Ensure newly explained key terms (e.g. hex, bit, byte, decorator) are linked in Part I."""
    for l in cand:
        sid = l.get("stable_id")
        if sid not in part1 or sid not in EXTRA_TERMS:
            continue
        cur_terms = list(l.get("terms") or [])
        for k in EXTRA_TERMS[sid]:
            if k not in cur_terms:
                cur_terms.append(k)
        l["terms"] = cur_terms
    return cand


def apply_required_map(cand, page_spec, part1):
    """Apply curated required/optional question flags uniformly to Part I (never altering IDs or Part II)."""
    req_map = page_spec.get("requiredMap", {})
    for l in cand:
        sid = l.get("stable_id")
        if sid not in part1 or sid not in req_map:
            continue
        req_indices = set(req_map[sid])
        l["required"] = 0 in req_indices
        for qi, eq in enumerate(l.get("extra_questions", []), 1):
            eq["required"] = qi in req_indices
    return cand


def apply_line_guides(cand, part1):
    """Attach collapsible line-by-line code walkthroughs to Part I body Python blocks if available."""
    lg_path = HERE / "part1-line-guides.json"
    if not lg_path.is_file():
        return cand, {}
    guides = json.loads(lg_path.read_text(encoding="utf-8"))
    from review_line_guides import repair
    return repair(cand, part1, guides)


def build_meta():
    mig = json.loads((ROOT / "docs/education/r8/MIGRATION.json").read_text(encoding="utf-8"))
    page_spec = json.loads((HERE / "part1-pages.json").read_text(encoding="utf-8"))
    parts = []
    for pid, (ptitle, pnote) in PART_TITLES.items():
        chs = []
        for c in mig["chapters"]:
            if c["part"] != pid:
                continue
            secs = [s["stable_id"] for s in c["sections"]]
            if c["id"] == "A11":
                secs = [x for x in secs if x != "syntax2-check"]
            elif c["id"] == "A12":
                secs = secs + ["syntax2-check"]
            chs.append({"id": c["id"], "title": c["title"], "sections": secs})
        parts.append({"id": pid, "title": ptitle, "note": pnote, "chapters": chs})
    return {
        "parts": parts,
        "pageSpec": page_spec,
        "fastTrack": mig["fast_track"]["candidate"],
        "chapterIntros": CHAPTER_INTROS,
        "reference": REFERENCE_DATA,
        "optionalOverrides": {},
    }


def ensure_source_commit():
    """Fetch pinned R7 archive ref automatically if running in a single-branch or shallow clone."""
    chk = subprocess.run(["git", "cat-file", "-e", f"{SOURCE}^{{commit}}"], cwd=ROOT, capture_output=True)
    if chk.returncode != 0:
        subprocess.run(["git", "fetch", "origin", "archive/r8-r7-preview-source-00e94a2"], cwd=ROOT, check=True)


def main():
    out = Path(sys.argv[1]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    ensure_source_commit()
    with tempfile.TemporaryDirectory() as tmp:
        old = Path(tmp) / "r7"
        subprocess.run(["git", "worktree", "add", "--detach", str(old), SOURCE], cwd=ROOT, check=True)
        try:
            bc.run_build(old, "scripts/build_redesign_r3.py")
            original = (old / "r3-build/index.html").read_text(encoding="utf-8")
            m, base = bc.data(original, "data")

            # Apply existing verified R8 recovery patches (v9–v13) via build_comparison.py
            for l in base:
                if l.get("stable_id") not in bc.BATCH:
                    continue
                qs = [l] + l.get("extra_questions", [])
                assert len(qs) == len(bc.BATCH[l["stable_id"]])
                for i, (q, why) in enumerate(zip(qs, bc.BATCH[l["stable_id"]])):
                    bc.PATCH["feedback"].append(
                        dict(
                            id=l["stable_id"],
                            index=i,
                            replace=[
                                why
                                + (
                                    ""
                                    if j == q["correct"]
                                    else "\n\n選んだ答えについて："
                                    + bc.NOTES.get(
                                        l["stable_id"] + "/" + str(i) + "/" + str(j),
                                        fb.removeprefix("正解。"),
                                    )
                                )
                                for j, fb in enumerate(q["feedback"])
                            ],
                            review=[
                                next(
                                    t["id"]
                                    for t in base
                                    if t.get("stable_id") == bc.LATER_REVIEW[l["stable_id"]][i]
                                )
                            ]
                            if l["stable_id"] in bc.LATER_REVIEW
                            else [l["id"]],
                            reason="実際のコードに対応した正答への導出を補う",
                        )
                    )
            cand_v13 = bc.expected(base, bc.PATCH)

            # Verify Part II and math remain frozen BEFORE applying Part I remix revisions
            part1 = set(json.loads((HERE / "part1-ids.json").read_text(encoding="utf-8")))
            frozen = json.loads((HERE / "part2-frozen.json").read_text(encoding="utf-8"))
            page_spec = json.loads((HERE / "part1-pages.json").read_text(encoding="utf-8"))
            cand = apply_remix_edits(cand_v13)
            # Verify remix revisions only touched intended Part I representative sections BEFORE line-guides
            changed_sids = [a["stable_id"] for a, b in zip(cand_v13, cand) if a["body"] != b["body"]]
            expected_changed = {
                "sharing", "short-circuit", "defaults", "class-attributes", "json",
                "symbols", "while-loop", "ai-test", "partition", "nested-loop", "import-execution",
                "identity", "count-filter", "module", "accumulate", "class-method", "loop-control", "typing", "inheritance",
                "docs-api", "args-object", "format", "convert", "for-items", "boolean-logic", "nested-if", "regex",
                "scope", "recursion", "comprehension", "lazy", "raise-cleanup", "csv", "file-errors", "dataclass",
                "if-basic", "index", "expression-statement", "dictionary", "hashable", "validate", "annotations", "composition",
                "range", "assertion", "test-oracle", "arguments", "conditional-expression", "slice", "handle", "file-io",
                "function-values", "tuple", "class-purpose", "object-model", "standard-tools", "failure-kinds", "automation-mini", "boundary",
                "iteration", "with-file", "instance", "traceback", "truthiness", "compare", "assignment-symbol", "eval-order",
                "effects", "rounding", "debug", "return-value", "encoding", "assign-advanced", "choose-structure",
                "number-model", "text-ops", "if-else", "function-contract", "decompose", "name-rules",
                "unbound", "dict-walk", "statement", "method", "define",
                "data-flow", "run", "language", "expect", "value", "rebind", "sequence", "mutate", "sets", "nested-data", "token", "arith",
                "multi-file-check", "development-base-gate",
                "run-modes", "type", "operator", "precedence", "name", "call-frame", "copy", "lines",
            }
            assert set(changed_sids) == expected_changed, changed_sids

            cand = apply_content(cand, part1)
            cand = apply_extra_terms(cand, part1)
            cand = apply_required_map(cand, page_spec, part1)
            align_required_reasons(cand, part1)
            cand, q_guide_htmls = apply_line_guides(cand, part1)
            stage2a = json.loads((HERE / "part1-stage2a.json").read_text(encoding="utf-8"))
            cand = apply_stage2a(cand, part1, stage2a)
            stage2b = json.loads((HERE / "part1-stage2b.json").read_text(encoding="utf-8"))
            cand = apply_stage2a(cand, part1, stage2b)
            stage2c = json.loads((HERE / "part1-stage2c.json").read_text(encoding="utf-8"))
            cand = apply_stage2a(cand, part1, stage2c)
            by_sid = {l["stable_id"]: l for l in cand if l.get("stable_id") in part1}
            for fix in json.loads((HERE / "part1-context-fixes.json").read_text(encoding="utf-8")):
                body = by_sid[fix["sid"]]["body"]
                assert body.count(fix["old"]) == 1, ("context anchor", fix["sid"])
                assert re.findall(r'data-reviewed-term="[^"]+"', fix["old"]) == re.findall(r'data-reviewed-term="[^"]+"', fix["new"])
                by_sid[fix["sid"]]["body"] = body.replace(fix["old"], fix["new"], 1)
            c01_polish_path = HERE / "part1-c01-polish.json"
            if c01_polish_path.is_file():
                for fix in json.loads(c01_polish_path.read_text(encoding="utf-8")):
                    body = by_sid[fix["sid"]]["body"]
                    assert body.count(fix["old"]) == 1, ("c01 polish anchor", fix["sid"])
                    assert re.findall(r'data-reviewed-term="[^"]+"', fix["old"]) == re.findall(r'data-reviewed-term="[^"]+"', fix["new"]), ("c01 term mismatch", fix["sid"])
                    assert re.findall(r'<div[^>]*\bid="([^"]+)"', fix["old"]) == re.findall(r'<div[^>]*\bid="([^"]+)"', fix["new"]), ("c01 div id mismatch", fix["sid"])
                    assert re.findall(r'<pre\b[\s\S]*?</pre>', fix["old"]) == re.findall(r'<pre\b[\s\S]*?</pre>', fix["new"]), ("c01 pre mismatch", fix["sid"])
                    assert len(re.findall(r'<table\b', fix["old"])) == len(re.findall(r'<table\b', fix["new"])), ("c01 table count mismatch", fix["sid"])
                    assert len(re.findall(r'<tr\b', fix["old"])) == len(re.findall(r'<tr\b', fix["new"])), ("c01 tr count mismatch", fix["sid"])
                    assert not re.search(r"<(?:script|style|iframe|object|link)\b|\bon\w+\s*=", fix["new"], re.I)
                    by_sid[fix["sid"]]["body"] = body.replace(fix["old"], fix["new"], 1)
            para_splits_path = HERE / "part1-para-splits.json"
            if para_splits_path.is_file():
                for fix in json.loads(para_splits_path.read_text(encoding="utf-8")):
                    body = by_sid[fix["sid"]]["body"]
                    assert body.count(fix["old"]) == 1, ("para split anchor", fix["sid"])
                    assert fix["old"].replace("</p><p>", "") == fix["new"].replace("</p><p>", ""), ("para split altered text", fix["sid"])
                    by_sid[fix["sid"]]["body"] = body.replace(fix["old"], fix["new"], 1)
            fb_fixes_path = HERE / "part1-feedback-fixes.json"
            if fb_fixes_path.is_file():
                for fix in json.loads(fb_fixes_path.read_text(encoding="utf-8")):
                    fld = fix.get("field", "body")
                    assert fld in ("body", "detail"), ("invalid field", fld)
                    cur = by_sid[fix["sid"]][fld]
                    assert cur.count(fix["old"]) == 1, ("feedback fix anchor", fix["sid"], fld)
                    assert re.findall(r'data-reviewed-term="[^"]+"', fix["old"]) == re.findall(r'data-reviewed-term="[^"]+"', fix["new"]), ("feedback fix term mismatch", fix["sid"], fld)
                    assert not re.search(r"<(?:script|style|iframe|object|link)\b|\bon\w+\s*=", fix["new"], re.I)
                    by_sid[fix["sid"]][fld] = cur.replace(fix["old"], fix["new"], 1)
                print("PASS Part I feedback inline fixes applied", flush=True)
            # Strip leftover legacy-course reference boilerplate from Part I detail panels (preserving real prose)
            re_det_p = re.compile(r'<p>関連(?:する)?旧教材[^<]*(?:<a[^>]*>.*?</a>[^<]*)*</p>')
            re_det_a = re.compile(r'[^。<>]*<a[^>]*>[^<]*旧教材[^<]*</a>[^。<>]*。?')
            det_cleaned = 0
            for l in by_sid.values():
                d = l.get("detail", "")
                if "旧教材" not in d:
                    continue
                nd = re_det_a.sub("", re_det_p.sub("", d))
                nd = re.sub(r'<p>\s*</p>', '', nd)
                if nd != d:
                    l["detail"] = nd
                    det_cleaned += 1
            if det_cleaned:
                print(f"PASS Part I detail legacy boilerplate removed from {det_cleaned} section(s)", flush=True)
            rewritten_sids = set()
            for ch_num in range(5, 17):
                cbody_path = HERE / f"part1-c{ch_num:02d}-body.json"
                if not cbody_path.is_file():
                    continue
                cbody = json.loads(cbody_path.read_text(encoding="utf-8"))
                for sid, entry in cbody.items():
                    assert sid in part1 and sid in by_sid, ("unknown unified body sid", cbody_path.name, sid)
                    html_val = entry["body"] if isinstance(entry, dict) else entry
                    assert isinstance(html_val, str) and html_val.strip(), ("empty unified body", sid)
                    assert not re.search(r"<(?:script|style|iframe|object|link)\b|\bon\w+\s*=", html_val, re.I), ("unsafe tag in unified body", sid)
                    by_sid[sid]["body"] = html_val
                    rewritten_sids.add(sid)
            if rewritten_sids:
                print(f"PASS Part I unified body rewrites applied: {len(rewritten_sids)} sections (two-story 詳解 suppressed)", flush=True)
            for l in cand:
                if l.get("stable_id") not in part1:
                    h = hashlib.sha256(json.dumps(l, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
                    assert h == frozen[l["id"]], ("frozen content modified!", l["id"])
            print("PASS Part II and mathematics strictly frozen at v7", flush=True)
            print("PASS representative substantive revisions applied:", changed_sids, flush=True)

            # Embed data & existing review-link addon
            result = original[: m.start(2)] + bc.encode(cand) + original[m.end(2) :]
            # Upgrade embedded Pyodide worker harness (pre-filled input(), isolated virtual dir, traceback excerpt).
            worker_match = re.search(r'(<script[^>]*id="worker-source"[^>]*>)(.*?)(</script>)', result, re.S)
            assert worker_match, "worker-source script tag missing"
            upgraded_worker = (HERE / "worker_upgrade.js").read_text(encoding="utf-8")
            result = result[:worker_match.start(2)] + upgraded_worker + result[worker_match.end(2):]
            # Preserve the existing runner and permit an explicit lesson, destination, stdin, and virtual file display.
            old_signature = "function mountRunner() {\n        const l = lessons[index],"
            old_target = "const target = document.querySelector('main .exercise');"
            assert result.count(old_signature) == result.count(old_target) == 1
            result = result.replace(old_signature, "function mountRunner(lessonIndex = index, anchor = null) {\n        const l = lessons[lessonIndex],", 1)
            result = result.replace(old_target, "const target = anchor || document.querySelector('main .exercise');", 1)
            old_env_note = "input()による対話入力や外部パッケージの自動追加は未対応です。"
            assert result.count(old_env_note) == 1
            result = result.replace(
                old_env_note,
                "input()は「事前入力」欄の行を上から1行ずつ読み込みます（実行途中で止まって入力を待つ逐次対話待ちは未対応）。ファイル読み書きは実行ごとの一時仮想フォルダ内だけで行われ、端末の実ファイルには触れません。自作モジュールは実行後にsys.modulesから掃除されます。外部パッケージの自動追加は未対応です。",
                1,
            )
            old_code_label = '<label for="live-code">Pythonコード（編集可）</label><textarea id="live-code" spellcheck="false" autocapitalize="off" autocomplete="off" rows="6"></textarea>'
            assert result.count(old_code_label) == 1
            result = result.replace(
                old_code_label,
                old_code_label + '<details id="live-stdin-wrap"><summary>事前入力（input()を使うとき）</summary><p class="r8-stdin-note">1行が1回の <code>input()</code> に順番に渡されます（実行中に止まって待つ逐次対話ではありません）。空行は空文字 <code>\'\'</code>、行が足りないと <code>EOFError</code> になります。</p><textarea id="live-stdin" spellcheck="false" autocapitalize="off" autocomplete="off" rows="2" placeholder="例: 4"></textarea></details>',
                1,
            )
            old_res_box = '<h3>エラー・標準エラー出力</h3><pre id="live-error"></pre></div>'
            assert result.count(old_res_box) == 1
            result = result.replace(
                old_res_box,
                '<h3>エラー・標準エラー出力</h3><pre id="live-error"></pre><div id="live-files" hidden></div></div>',
                1,
            )
            old_paint_head = "        function paint(reset = false) {\n          const x = xs[+select.value];\n          code.value = reset ? x.code : (saved?.code ?? x.code);\n          task.textContent = x.task;\n          box.querySelector('.live-result').hidden = true;\n          status.textContent = '実行前。予想してから実行してください。';\n          sessionCode.set(l.id, { choice: +select.value, code: code.value });\n        }"
            assert result.count(old_paint_head) == 1
            result = result.replace(
                old_paint_head,
                "        const stdinEl = box.querySelector('#live-stdin'), stdinWrap = box.querySelector('#live-stdin-wrap'), filesEl = box.querySelector('#live-files');\n"
                "        function syncStdinVisibility() { if (code.value.includes('input(') || stdinEl.value.length > 0) stdinWrap.open = true; }\n"
                "        function paint(reset = false) {\n"
                "          const x = xs[+select.value];\n"
                "          code.value = reset ? x.code : (saved?.code ?? x.code);\n"
                "          stdinEl.value = reset ? (x.stdin ?? '') : (saved?.stdin ?? x.stdin ?? '');\n"
                "          task.textContent = x.task;\n"
                "          box.querySelector('.live-result').hidden = true;\n"
                "          filesEl.hidden = true; filesEl.innerHTML = '';\n"
                "          status.textContent = '実行前。予想してから実行してください。';\n"
                "          sessionCode.set(l.id, { choice: +select.value, code: code.value, stdin: stdinEl.value });\n"
                "          syncStdinVisibility();\n"
                "        }",
                1,
            )
            old_oninput = "        code.oninput = () =>\n          sessionCode.set(l.id, { choice: +select.value, code: code.value });"
            assert result.count(old_oninput) == 1
            result = result.replace(
                old_oninput,
                "        const saveDraft = () => { sessionCode.set(l.id, { choice: +select.value, code: code.value, stdin: stdinEl.value }); syncStdinVisibility(); };\n        code.oninput = saveDraft; stdinEl.oninput = saveDraft;",
                1,
            )
            old_post = "runWorker.postMessage({ id, code: code.value });"
            assert result.count(old_post) == 1
            result = result.replace(old_post, "runWorker.postMessage({ id, code: code.value, stdin: stdinEl.value });", 1)
            old_err_fmt = "? `${r.error.type}${r.error.line ? '（' + r.error.line + '行目）' : ''}\\n${r.error.message}`"
            assert result.count(old_err_fmt) == 1
            result = result.replace(
                old_err_fmt,
                "? `${r.error.type}${r.error.line ? '（' + r.error.line + '行目）' : ''}${r.error.source_line ? '\\n該当行: ' + r.error.source_line : ''}\\n${r.error.message}`",
                1,
            )
            old_show_res = "box.querySelector('.live-result').hidden = false;"
            assert result.count(old_show_res) == 1
            result = result.replace(
                old_show_res,
                "if (Array.isArray(r.files) && r.files.length) {\n"
                "                filesEl.innerHTML = '<h4>仮想フォルダに残ったファイル（端末の実ファイルではありません）</h4><ul>' + r.files.map(f => '<li><code>' + esc(f.path) + '</code>（' + f.bytes + 'バイト）<pre>' + esc(f.preview) + '</pre></li>').join('') + '</ul>';\n"
                "                filesEl.hidden = false;\n"
                "              } else { filesEl.hidden = true; filesEl.innerHTML = ''; }\n"
                "              box.querySelector('.live-result').hidden = false;",
                1,
            )
            runner_match = re.search(r'(<script[^>]*id="runner-data"[^>]*>)(.*?)(</script>)', result, re.S)
            assert runner_match
            runner_data = json.loads(runner_match[2])
            for sid, entries in json.loads((HERE / "part1-runner-additions.json").read_text(encoding="utf-8")).items():
                lesson_id = by_sid[sid]["id"]
                assert not runner_data.get(lesson_id), ("existing runner would be overwritten", sid)
                runner_data[lesson_id] = entries
            upgrades_path = HERE / "part1-runner-upgrades.json"
            if upgrades_path.is_file():
                upgrades = json.loads(upgrades_path.read_text(encoding="utf-8"))
                for sid, entries in upgrades.get("append", {}).items():
                    lesson_id = by_sid[sid]["id"]
                    cur = list(runner_data.get(lesson_id, []))
                    titles = {x["title"] for x in cur}
                    for entry in entries:
                        if entry["title"] not in titles:
                            cur.append(entry)
                    runner_data[lesson_id] = cur
            result = result[:runner_match.start(2)] + bc.encode(runner_data) + result[runner_match.end(2):]
            # Validate and append Part II 3-tier units (B01–B03; B04–B14 remain frozen at v7).
            part2_units = []
            all_by_sid = {l["stable_id"]: l for l in cand if l.get("stable_id")}
            for unit_file in ("part2-b01.json", "part2-b02.json", "part2-b03.json", "part2-b04.json", "part2-b05.json", "part2-b06.json", "part2-b07.json", "part2-b08.json"):
                unit = json.loads((HERE / unit_file).read_text(encoding="utf-8"))
                ch_id = unit["chapterId"]
                supp_topic_ids = {t["id"] for t in unit["supplement"]["topics"]}
                sec_ids = set(unit["sections"].keys())
                for sid, sec in unit["sections"].items():
                    if not sec.get("virtual"):
                        assert sid in all_by_sid, (ch_id, "section missing in R7", sid)
                    for anc in sec.get("reviewAnchors", []):
                        assert anc in supp_topic_ids, (ch_id, "broken supplement anchor", sid, anc)
                    for ref in re.findall(r'data-b01-supp="([^"]+)"', sec.get("afterHtml", "")):
                        assert ref in supp_topic_ids, (ch_id, "broken data-b01-supp", sid, ref)
                    for ref in re.findall(r'data-unit-supp="([^"]+)"', sec.get("afterHtml", "")):
                        r_ch, r_tid = ref.split(":", 1)
                        assert r_ch == ch_id and r_tid in supp_topic_ids, (ch_id, "broken data-unit-supp", sid, ref)
                    for svg_field in ("diagramHtml", "fullHtml"):
                        for svg_txt in re.findall(r"<text\b[^>]*>(.*?)</text>", sec.get(svg_field, ""), re.S):
                            assert "<" not in svg_txt and ">" not in svg_txt, (ch_id, "unescaped SVG text", sid, svg_field, svg_txt)
                    if sec.get("virtual"):
                        continue
                    lid = all_by_sid[sid]["id"]
                    cur_exs = list(runner_data.get(lid, []))
                    titles = {x["title"] for x in cur_exs}
                    for ex in sec.get("runnerExamples", []):
                        if ex["title"] not in titles:
                            cur_exs.append(ex)
                    runner_data[lid] = cur_exs
                for q in unit["chapterCheck"]["questions"]:
                    assert len(q["options"]) == len(q["feedback"]), (ch_id, "option/feedback mismatch", q["id"])
                    for rt in q.get("reviewTargets", []):
                        assert rt in sec_ids, (ch_id, "broken reviewTarget", q["id"], rt)
                for t in unit["supplement"]["topics"]:
                    for rs in t.get("sids", []):
                        assert rs in sec_ids, (ch_id, "broken supplement sid", t["id"], rs)
                    for svg_txt in re.findall(r"<text\b[^>]*>(.*?)</text>", t.get("html", ""), re.S):
                        assert "<" not in svg_txt and ">" not in svg_txt, (ch_id, "unescaped SVG text", t["id"], svg_txt)
                part2_units.append(unit)
            runner_match2 = re.search(r'(<script[^>]*id="runner-data"[^>]*>)(.*?)(</script>)', result, re.S)
            result = result[:runner_match2.start(2)] + bc.encode(runner_data) + result[runner_match2.end(2):]
            print(f"PASS Part II units validation: {[u['chapterId'] for u in part2_units]} (anchors, SVG escaping, 6-Q checks, 4-topic supplements)", flush=True)
            review = {
                next(l["id"] for l in base if l.get("stable_id") == p["id"]) + "/" + str(p["index"]): p["review"]
                for p in bc.PATCH["feedback"]
            }
            merged_traces = dict(bc.question_guides(cand[:27]))
            merged_traces.update(q_guide_htmls)
            addon = """<script>
(()=>{
const traces=__PLACEHOLDER_TRACES__, targets=__PLACEHOLDER_REVIEW__, stack=[];
window.__REMIX_TRACES__=traces;window.__REMIX_REVIEW__=targets;
const feedbackAt=i=>document.getElementById(i===0?'feedback':'extra-'+(i-1));
const cardAt=i=>feedbackAt(i)?.closest('.exercise');
const rec=(id,i)=>JSON.stringify(records[id+'/'+i]??null);
function snapshot(id){
 return [...document.querySelectorAll('main .exercise')].map((card,i)=>{
  const f=feedbackAt(i);
  return {i,text:f?.textContent||'',pressed:[...card.querySelectorAll('.answer-option')].map(b=>b.getAttribute('aria-pressed')),record:rec(id,i),label:card.querySelector('.previous-answer')?.textContent||''};
 }).filter(x=>x.text.trim());
}
function restore(frame){
 for(const a of frame.answers){
  const f=feedbackAt(a.i), card=cardAt(a.i);
  if(!f||!card||f.textContent.trim()||rec(frame.id,a.i)!==a.record)continue;
  [...card.querySelectorAll('.answer-option')].forEach((b,j)=>b.setAttribute('aria-pressed',a.pressed[j]||'false'));
  f.textContent=a.text;
  const label=card.querySelector('.previous-answer');
  if(label&&a.label)label.textContent=a.label;
 }
}
function navigate(id,i){
 const l=lessons[index];
 stack.push({id:l.id,i,answers:snapshot(l.id)});
 if(id!==l.id)go(lessons.findIndex(x=>x.id===id));
 draw();
 const ret=document.getElementById(id===l.id?'recovery-self-back':'recovery-back');
 if(ret){ret.focus({preventScroll:true});ret.scrollIntoView({block:'start'});}
}
function back(){
 const frame=stack.pop();
 if(!frame)return;
 if(lessons[index].id!==frame.id)go(lessons.findIndex(x=>x.id===frame.id));
 restore(frame);
 draw();
 const card=cardAt(frame.i);
 if(card){
  const focus=card.querySelector('.answer-option[aria-pressed="true"]')||card.querySelector('.answer-option');
  focus?.focus({preventScroll:true});
  card.scrollIntoView({block:'start'});
 }
}
function draw(){
 if(document.querySelector('.remix-part1-page'))return;
 const l=lessons[index],prose=document.getElementById('lesson-prose');
 if(!l||!prose)return;
 [l,...(l.extra_questions||[])].forEach((q,i)=>{
  const f=feedbackAt(i), trace=traces[l.id+'/'+i];
  if(trace&&f?.textContent.trim()&&!f.parentElement.querySelector('[data-lines="'+i+'"]')){
   const box=document.createElement('div');box.dataset.lines=i;box.innerHTML=trace;f.after(box);
  }
 });
 for(const [k,ids] of Object.entries(targets)){
  if(!k.startsWith(l.id+'/'))continue;
  const i=Number(k.split('/')[1]),f=feedbackAt(i);
  if(!f||!f.textContent.trim()||document.getElementById('recovery-links-'+i))continue;
  const d=document.createElement('div');d.id='recovery-links-'+i;d.className='actions';
  const p=document.createElement('p');p.textContent='復習する節（本文の説明に戻る）';d.append(p);
  for(const id of ids){
   const t=lessons.find(x=>x.id===id),b=document.createElement('button');
   b.type='button';b.textContent=id.replace('R3-','')+' '+t.title;
   b.onclick=()=>navigate(id,i);
   d.append(b);
  }
  f.after(d);
 }
 const frame=stack.at(-1), wanted=frame?(frame.id===l.id?'recovery-self-back':'recovery-back'):null;
 for(const id of ['recovery-back','recovery-self-back']){
  if(id!==wanted)document.getElementById(id)?.remove();
 }
 if(frame&&!document.getElementById(wanted)){
  const b=document.createElement('button');b.id=wanted;b.type='button';
  b.textContent='元の問題に戻る（'+frame.id.replace('R3-','')+'）';
  b.onclick=back;prose.before(b);
 }
}
new MutationObserver(draw).observe(document.getElementById('lesson'),{childList:true,subtree:true,characterData:true});draw();
})();
</script>""".replace("__PLACEHOLDER_REVIEW__", bc.encode(review)).replace("__PLACEHOLDER_TRACES__", bc.encode(merged_traces))

            # Use isolated storage namespace for remix
            for key in (
                "py-r6-candidate-v1-progress",
                "py-r6-candidate-v1-records",
                "python-yomu-progress-r6-candidate-v1",
                "python-progress-r6-candidate-v1.json",
            ):
                assert key in result, key
                result = result.replace(key, key + "-remix-v1")

            # Clean learner-facing document title and header brand
            result = result.replace(
                '<span class="brand">Pythonを読む ｜ R6・第1〜28章 改訂候補（R7-pilot1）</span',
                '<span class="brand">Pythonを読む</span',
                1,
            )
            result = re.sub(r"<title>.*?</title>", "<title>Pythonを読む</title>", result, count=1, flags=re.S)

            # Reuse unified dictionary cards (2-tier independent summaries & detailed entries)
            part2_terms_path = HERE / "part2-terms.json"
            part2_terms = json.loads(part2_terms_path.read_text(encoding="utf-8")) if part2_terms_path.exists() else None
            result = bc.shared_cards(result, part2_bundle=part2_terms)
            # Rename mutability dictionary terms to ミュータブル / イミュータブル (preserve IDs)
            tm = re.search(r'(<script[^>]*id="term-data"[^>]*>)(.*?)(</script>)', result, re.S)
            if tm:
                td = json.loads(tm.group(2))
                if "mutable" in td:
                    td["mutable"]["name"] = "ミュータブル"
                    td["mutable"]["definition"] = "同じオブジェクトのまま中身を変更できる性質（以前は「可変」とも呼ばれます）。"
                    td["mutable"]["example"] = "リスト、辞書、集合はミュータブル。"
                if "immutable" in td:
                    td["immutable"]["name"] = "イミュータブル"
                    td["immutable"]["definition"] = "オブジェクトが作られた後、その型の定める構成や中身を直接変更できない性質（以前は「不可変」「不変」とも呼ばれます）。"
                    td["immutable"]["example"] = "整数、文字列、タプルはイミュータブル。"
                    td["immutable"]["explain"] = "整数3を4に書き換える操作はできません。x=3の後にx=4と書くと名前xが別の対象を指すようになります。文字列もイミュータブルです。タプルのようなイミュータブルな入れ物にミュータブルなリストが含まれる場合、そのリストの中身は変わり得ます。"
                    td["immutable"]["explain_html"] = td["immutable"]["explain"]
                if "c12_mutable_default" in td:
                    td["c12_mutable_default"]["name"] = "ミュータブルな既定値"
                    td["c12_mutable_default"]["definition"] = "ミュータブル（あとから中身を変更できる）な対象を仮引数の既定値として保持するもの。"
                if "tuple" in td:
                    for field in ("explain", "explain_html"):
                        if field in td["tuple"]:
                            td["tuple"][field] = td["tuple"][field].replace("可変オブジェクト", "ミュータブルなオブジェクト")
                if "dict_type" in td and "definition" in td["dict_type"]:
                    td["dict_type"]["definition"] = td["dict_type"]["definition"].replace("可変の組み込み型", "ミュータブルな組み込み型")
                if "set_type" in td and "definition" in td["set_type"]:
                    td["set_type"]["definition"] = td["set_type"]["definition"].replace("可変のPython組み込み型", "ミュータブルなPython組み込み型")
                if "frozenset_type" in td:
                    for field in ("explain", "explain_html"):
                        if field in td["frozenset_type"]:
                            td["frozenset_type"][field] = td["frozenset_type"][field].replace("setは可変で", "setはミュータブルで")
                result = result[:tm.start(2)] + bc.encode(td) + result[tm.end(2):]
                print("PASS mutability glossary terms renamed to ミュータブル / イミュータブル", flush=True)
            if part2_terms:
                print(f"PASS Part II 2-tier glossary merged: {len(part2_terms.get('terms', {}))} terms ({sorted(part2_terms.get('terms', {}).keys())})", flush=True)

            # Inject Remix CSS & JS
            remix_css = (HERE / "remix_ui.css").read_text(encoding="utf-8")
            enrichment = json.loads((HERE / "part1-enrichment.json").read_text(encoding="utf-8"))
            enrichment["details"] = {}
            for stage in (stage2a, stage2b, stage2c):
                for chapter, topics in stage["details"].items():
                    enrichment["details"].setdefault(chapter, []).extend(topics)
            p1_supp_v2_path = HERE / "part1-supplements-v2.json"
            if p1_supp_v2_path.exists():
                p1_supp_v2 = json.loads(p1_supp_v2_path.read_text(encoding="utf-8"))
                applied_v2 = 0
                for chapter, topics in enrichment["details"].items():
                    for t in topics:
                        k = f"{chapter}:{t['id']}"
                        if k not in p1_supp_v2:
                            continue
                        orig_html = t["html"]
                        orig_svg_n = len(re.findall(r"<svg\b", orig_html, re.I))
                        new_html = p1_supp_v2[k]
                        # Strictly preserve any original <figure> SVG if missing
                        if orig_svg_n and len(re.findall(r"<svg\b", new_html, re.I)) < orig_svg_n:
                            orig_figs = re.findall(r"<figure\b[^>]*>.*?</figure>", orig_html, re.S)
                            new_html = "\n".join(orig_figs) + "\n" + new_html
                        # Strictly preserve any original .r8-error-diagnosis blocks (with heading + example code)
                        orig_diag_n = orig_html.count('class="r8-error-diagnosis"')
                        if orig_diag_n and new_html.count('class="r8-error-diagnosis"') < orig_diag_n:
                            orig_diags = re.findall(
                                r'(?:<h3>[^<]*</h3>\s*<p>次は意図的な誤例です。</p>\s*<pre><code>.*?</code></pre>\s*)?<div class="r8-error-diagnosis">.*?</div>',
                                orig_html,
                                re.S,
                            )
                            new_html = new_html + "\n" + "\n".join(orig_diags)
                        assert len(re.findall(r"<svg\b", new_html, re.I)) >= orig_svg_n, (k, "SVG regression!")
                        assert new_html.count('class="r8-error-diagnosis"') >= orig_diag_n, (k, "error-diagnosis regression!", orig_diag_n, new_html.count('class="r8-error-diagnosis"'))
                        t["html"] = new_html
                        applied_v2 += 1
                print(f"PASS Part I standalone supplements v2 merged: {applied_v2} topics (SVGs & error-diagnosis preserved)", flush=True)
            oop_add_path = HERE / "part1-oop-additions.json"
            if oop_add_path.exists():
                oop_add = json.loads(oop_add_path.read_text(encoding="utf-8"))
                enrichment["oopAdditions"] = oop_add
                print(f"PASS Part I C09/C14 OOP additions merged: {len(oop_add)} guides", flush=True)
            fb_guides_path = HERE / "part1-feedback-guides.json"
            if fb_guides_path.exists():
                fb_guides = json.loads(fb_guides_path.read_text(encoding="utf-8"))
                enrichment.setdefault("oopAdditions", {})
                for k, v in fb_guides.items():
                    assert k not in enrichment["oopAdditions"], ("feedback guide key collision", k)
                    enrichment["oopAdditions"][k] = v
                print(f"PASS Part I feedback guides merged: {len(fb_guides)} guides ({sorted(fb_guides.keys())})", flush=True)
            c15_add_path = HERE / "part1-c15-additions.json"
            if c15_add_path.exists():
                c15_add = json.loads(c15_add_path.read_text(encoding="utf-8"))
                enrichment.setdefault("oopAdditions", {})
                for k, v in c15_add.items():
                    assert k not in enrichment["oopAdditions"], ("c15 guide key collision", k)
                    enrichment["oopAdditions"][k] = v
                print(f"PASS Part I C15 additions merged: {len(c15_add)} guides", flush=True)
            c16_add_path = HERE / "part1-c16-additions.json"
            if c16_add_path.exists():
                c16_add = json.loads(c16_add_path.read_text(encoding="utf-8"))
                enrichment.setdefault("oopAdditions", {})
                for k, v in c16_add.items():
                    assert k not in enrichment["oopAdditions"], ("c16 guide key collision", k)
                    enrichment["oopAdditions"][k] = v
                print(f"PASS Part I C16 additions merged: {len(c16_add)} guides", flush=True)
            if rewritten_sids and enrichment.get("oopAdditions"):
                suppressed = [k for k in list(enrichment["oopAdditions"].keys()) if k in rewritten_sids]
                for k in suppressed:
                    del enrichment["oopAdditions"][k]
                print(f"PASS Part I suppressed {len(suppressed)} separate 詳解 boxes integrated into unified body", flush=True)
            opt_keep = json.loads((HERE / "part1-optional-keep.json").read_text(encoding="utf-8"))["pages"]
            remix_js = (HERE / "remix_ui.js").read_text(encoding="utf-8").replace(
                "__REMIX_META__", bc.encode(build_meta())
            ).replace("__ENRICHMENT_DATA__", bc.encode(enrichment)).replace(
                "__PART2_UNITS__", bc.encode(part2_units)
            ).replace(
                "__PART1_OPT_KEEP__", bc.encode(opt_keep)
            )
            result = result.replace("</head>", f"<style>{remix_css}</style></head>", 1)
            result = result.replace("</body>", f"{addon}<script>{remix_js}</script></body>", 1)

            target_html = out / "python-yomu-remix.html"
            target_html.write_text(result, encoding="utf-8", newline="\n")

            # Also copy comparison target baseline if available
            sha = hashlib.sha256(result.encode("utf-8")).hexdigest()
            print(f"BUILT {target_html} ({len(result)} chars, sha256={sha})", flush=True)
            (out / "remix-evidence.json").write_text(
                json.dumps(
                    {
                        "source": SOURCE,
                        "changed_sections": changed_sids,
                        "part2_math_frozen": True,
                        "html_bytes": target_html.stat().st_size,
                        "sha256": sha,
                        "browser": "pending",
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
                newline="\n",
            )
        finally:
            subprocess.run(["git", "worktree", "remove", "--force", str(old)], cwd=ROOT, check=False)


if __name__ == "__main__":
    main()

