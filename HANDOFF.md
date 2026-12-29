# R8 引き継ぎ資料（2026-12-29 圧縮版）
正本ブランチ：`rebuild/r8` ／ 確認用ページ：**https://dontodor3.github.io/python-yomu/**（`gh-pages` `0d6bac6`）

---

## 1. 現在の到達点（確実に動いていること）
- **第Ⅰ部 全16章（`C01`〜`C16`・70ページ＋補足67項目）新基準整備完了**：
  - **第16章 総合実践（`C16`：`16.1`〜`16.2`）大幅拡充完了（今回）**：`docs/education/r8/recovery/part1-c16-additions.json` に、複数ファイル構成図（`図16-1`）・`__main__` からの5段階読解手順（`図16-2`）・CSV読込→検証→集計→安全なJSON保存（`.tmp`→`replace`）通し実例と異常行分岐（`図16-3`）・通常/空/異常行の3ケース Python 3.12.16 実測出力・折り畳み行解説・4観点チェック図（`図16-4`）・2列モバイル安全検査表を実装。
  - **第15章（`C15`：`15.1`〜`15.5`）完了済み（`7209d79`）**：全10節詳解・SVG 10枚（`図15-1`〜`図15-10`）。
  - **第14章（`C14`：`14.1`〜`14.3`）完了済み（`691373e`）**：全8項目刷新・SVG 9枚（`図14-1`〜`図14-9`）。
  - **教育知見（`python_learning_feedback.md`）優先1〜5 全反映済み（`06b9970`）**：`PYTHON_YOMU_EDITORIAL_GUIDE.md` 第10節＋`part1-feedback-guides.json`（14ガイド）＋`part1-oop-additions.json`（`C09`/`C14`）＋`part1-feedback-fixes.json`（36件）。全129節で **`旧教材=0`・`可変(?!長)|不可変=0`** 達成済み。
- **第Ⅱ部**：`B01`〜`B03` 新基準改訂済み（`B03` 3.1〜3.6 完了・SVG 24枚・演習35問）。**`B04`〜`B08` は旧基準のまま保存（次回以降の残タスク）**。
- **直近ビルド＆全検査 PASS**：`/tmp/r8-build/python-yomu-remix.html`（`5,688,330` 字 / `8,879,897` バイト / SHA256 `70173c5f20869b384a7d1554a462234c3f1ce2cc9dfec7d4d1176f86c422b8f4`）。`r8_verify.py --mode part1` 全 PASS（`Mutability terminology: PASS`、`check_openings: 0/110`）、`16.1`/`16.2` PC 1280px・スマホ 393px 横はみ出し **0px**・JSエラー0件・全4 SVG & スマホ2列表示を目視確認済み。
- **未実施**：Pyodide（外部CDN）での実コード実行、利用者本人による最新版の試読確認。
- **承認待ち**：`/learn` 提案の `learning_proposal.md`（スキル3点微調整案）は未反映。

---

## 2. 確定した仕様と重要な判断理由（覆してはいけない前提）
- **文体・用語**：落ち着いた「です・ます」調（`〜なの？`/`〜しよう`/`！`/無理なたとえ/`付箋`/`ホワイトボード`/`道具`/`部品`/`取り込む` 禁止）。`ミュータブル`/`イミュータブル` 統一（`可変長`/`不変条件` は保護）。`旧教材` 参照禁止。
- **編集の安全ルール**：同一ファイルへ `replace_file_content` を並列実行しないこと。f-string 内の集合/辞書リテラルは `{{...}}` と二重化する。更新前は必ず `git fetch origin rebuild/r8` / `gh-pages`。
- **レイアウト・検証**：`<pre class="r8-cmd-walkthrough">`（`#` 解説コメント禁止）＋実出力 `<pre class="r8-cmd-output">` ＋折り畳み `<details class="line-guide r8-line-guide">`。表は `table.r8-compact-table`（スマホ393pxは2列・必要に応じて `th` に幅指定）。
- **保護**：巨大JSON全文読込・独立AI審査・凍結範囲（`B09〜B14`・情報数学・`main`・`.agents/skills/`・`RECOVERY-LOCK.json`・`part2-frozen.json`・`prototype/`）改変は禁止。

---

## 3. 変更した主要ファイルパス一覧
- **今回更新（第Ⅰ部 C16）**：
  - `docs/education/r8/recovery/part1-c16-additions.json`（`multi-file-check`・`automation-mini` の2ガイド・SVG 4枚）
  - `docs/education/r8/recovery/build_remix.py`（`part1-c16-additions.json` の最小ローダーを追加）
  - `HANDOFF.md`（本資料）
- **先行完了済み**：`part1-c15-additions.json` / `part1-oop-additions.json` / `part1-feedback-guides.json` / `part1-feedback-fixes.json` / `part1-details.json` / `part1-supplements-v2.json` / `PYTHON_YOMU_EDITORIAL_GUIDE.md`（第10節）/ `part2-b01`〜`b03.json`

---

## 4. 次にやるべき残タスク（最優先の1手目）
1. **最優先の1手目**：**第Ⅱ部 `B04`（要求・仕様・設計判断：6節）** を `B01`〜`B03` および第Ⅰ部の新基準で拡充する（`audit_consistency.py` の `thin prose` 警告対象：`B04` avg `1252/sec`、`legacy_banned=2`）。着手前に現行 `part2-b04.json` と `RECOVERY-LOCK.json` を確認する。
2. **以降の残タスク**：第Ⅱ部 **`B05` → `B06` → `B07` → `B08`** の順次改訂・検証（`B09`〜`B14` と `main` は触らない）。
