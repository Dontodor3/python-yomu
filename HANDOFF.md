# R8 引き継ぎ資料（2026-12-29 圧縮版）
正本ブランチ：`rebuild/r8` ／ 確認用ページ：**https://dontodor3.github.io/python-yomu/**（`gh-pages` `c930823`）

---

## 1. 現在の到達点（確実に動いていること）
- **第Ⅰ部 第15章 モジュールとファイル（`C15`：`15.1`〜`15.5`）大幅拡充完了（今回）**：
  - `docs/education/r8/recovery/part1-c15-additions.json` に全10節の詳解ガイド・新規SVG **10枚（`図15-1`〜`図15-10`）**・Python 3.12.16実出力・折り畳み行解説・2列モバイル安全表を実装。
  - `15.1`（`import` 3形式・`sys.path` 隠蔽事故、`__name__ == "__main__"`）、`15.2`（`sorted` 公式シグネチャ `/`/`*`/既定値、`pathlib.Path`）、`15.3`（UTF-8 vs cp932 バイト差、`with` の例外時自動クローズ、`FileNotFoundError`/`UnicodeDecodeError`）、`15.4`（`csv.reader`/`DictReader`・`newline=""`・全項目 `str`、JSON 型対応・`ensure_ascii=False`・`JSONDecodeError`/`TypeError`）、`15.5`（raw 文字列 `r'...'`・`match`/`search`/`fullmatch`）。
- **教育知見（`python_learning_feedback.md`）第Ⅰ部 全優先1〜5 反映済み**（`06b9970`）：
  - `PYTHON_YOMU_EDITORIAL_GUIDE.md` 第10節＋`part1-feedback-guides.json`（14ガイド）＋`part1-oop-additions.json`（`C09`/`C14`）＋`part1-feedback-fixes.json`（36件）。
  - 第Ⅰ部 全129節で **`旧教材=0`・`可変(?!長)|不可変=0`** 達成済み。
- **直近ビルド＆全検査 PASS**：`/tmp/r8-build/python-yomu-remix.html`（`5,668,748` 字 / `8,856,541` バイト / SHA256 `9ff20fb5ff49c409ac978a842f02b9d1ad65498f8d570aafcb98213f13435949`）。`r8_verify.py --mode part1` 全 PASS（`Mutability terminology: PASS`、`check_openings: 0/110`）、`15.1`〜`15.5` PC 1280px・スマホ 393px 横はみ出し **0px**・JSエラー0件・全10 SVG & スマホ表を目視確認済み（`json.dumps({1, 2})` の f-string 漏れを修正・再検証済み）。
- **未実施**：Pyodide（外部CDN）での実コード実行、利用者本人による最新版の試読確認。
- **承認待ち**：`/learn` 提案の `learning_proposal.md`（スキル3点微調整案）は未反映。

---

## 2. 確定した仕様と重要な判断理由（覆してはいけない前提）
- **文体・用語**：落ち着いた「です・ます」調（`〜なの？`/`〜しよう`/`！`/無理なたとえ/`付箋`/`ホワイトボード`/`道具`/`部品`/`取り込む` 禁止）。`ミュータブル`/`イミュータブル` 統一（`可変長`/`不変条件` は保護）。`旧教材` 参照禁止。
- **編集の安全ルール**：**同一ファイルへ `replace_file_content` を並列実行しないこと**。f-string 内で `{1, 2}` のような集合リテラル・辞書リテラルを書くときは必ず `{{...}}` と二重化する。更新前は必ず `git fetch origin rebuild/r8` / `gh-pages`。
- **レイアウト・検証**：`<pre class="r8-cmd-walkthrough">`（`#` 解説コメント禁止）＋実出力 `<pre class="r8-cmd-output">` ＋折り畳み `<details class="line-guide r8-line-guide">`。表は `table.r8-compact-table`（スマホ393pxは2列・必要に応じて `th` に幅指定）。
- **保護**：巨大JSON全文読込・独立AI審査・凍結範囲（`B09〜B14`・情報数学・`main`・`.agents/skills/`・`RECOVERY-LOCK.json`・`part2-frozen.json`・`prototype/`）改変は禁止。

---

## 3. 変更した主要ファイルパス一覧
- **今回更新（第Ⅰ部 C15）**：
  - `docs/education/r8/recovery/part1-c15-additions.json`（全10節の詳解ガイド・SVG 10枚）
  - `docs/education/r8/recovery/build_remix.py`（`part1-c15-additions.json` の最小ローダーを追加）
  - `HANDOFF.md`（本資料）
- **先行完了済み**：`PYTHON_YOMU_EDITORIAL_GUIDE.md`（第10節）/ `part1-oop-additions.json` / `part1-feedback-guides.json` / `part1-feedback-fixes.json` / `part1-details.json` / `part1-supplements-v2.json` / `part2-b01`〜`b03.json`

---

## 4. 次にやるべき残タスク（最優先の1手目）
1. **最優先の1手目（1回＝1章）**：**第Ⅰ部 第16章 総合実践（`C16`：`16.1`〜`16.2`）** を第14・15章と同基準で大幅拡充する（複数ファイル構成図・`__main__` からの読解手順・CSV読込→検証→集計→JSON出力の通し実例・`main` / データ構造 / 例外処理 / テストの設計検証・`part1-c16-additions.json`＋SVG＋Python 3.12.16実出力＋折り畳み行解説）。
2. **以降の残タスク**：第Ⅱ部 **`B04`〜`B08`** の構成確認・順次改訂へ戻る。
