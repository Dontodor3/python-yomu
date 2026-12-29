# R8 引き継ぎ資料（2026-12-29 圧縮版）
正本ブランチ：`rebuild/r8` ／ 確認用ページ：**https://dontodor3.github.io/python-yomu/**（`gh-pages` `4f97a43`）

---

## 1. 現在の到達点（確実に動いていること）
- **教育知見（`python_learning_feedback.md`）第Ⅰ部 全優先1〜5 反映完了**：
  - `docs/education/r8/recovery/PYTHON_YOMU_EDITORIAL_GUIDE.md` 第10節へ共通原則を正本化済み。
  - **優先1・2（`a075242`＋ローダー復旧）**：`8.1 tuple`（`図8-1`）・`11.3 assign-advanced`（`図11-1`/`図11-2`）・`4.2 define`（`図4-1`）・`10.2 arguments`（`図10-1`）。
  - **優先3・4（`eccafab`）**：`9.1 object-model`（`図9-1`・旧たとえ撤去）・`9.2 sharing`（`図9-2`＋既存SVG保全）・`10.4 function-values`（`図10-2`）・`6.1 sequence`（`図6-1`）・`7.1 range`（`図7-1`）・`8.2 dict-walk`（`図8-2`）・`11.4 iteration`（`図11-3`）。
  - **優先5（今回）**：`2.2 expr`（`図2-1`）・`2.2 operator`（`図2-2`）・`2.3 precedence`（`図2-3`）・`6.2 slice`（`図6-2`）・`11.3 conditional-expression`（`図11-4`）。
- **第Ⅰ部 全129節の `旧教材`・`可変/不可変` 残存ゼロ達成（今回）**：
  - 本文残り `旧教材` 4節（`syntax`, `eval-order`, `conditional-expression`, `instance`）と `detail` 欄 `関連旧教材` 全62節（本文説明は保全）を除去。
  - 本文・`detail`・SVGラベル・`part1-details.json` の残存 `可変`/`不可変`（`可変長`・`不変条件` 保護）をすべて `ミュータブル`/`イミュータブル` へ統一。
  - 最終スキャン実測：**`FINAL PART I SCAN (129 lessons): 旧教材=0, 可変(?!長)|不可変=0`**。
- **直近ビルド＆全検査 PASS**：`/tmp/r8-build/python-yomu-remix.html`（`5,622,561` 字 / `8,802,032` バイト / SHA256 `37db86713eb4e18fa5ba56c82963743d1a23f5dbb6620248aeb308353e1cf8a0`）。`r8_verify.py --mode part1` 全 PASS（`Mutability terminology: PASS`、`check_openings: 0/110`）、`2.2`/`2.3`/`6.2`/`11.1`/`11.3`/`14.1` PC 1280px・スマホ 393px 横はみ出し **0px**・JSエラー0件・全5新規SVGとスマホ2列表示を目視確認済み。
- **未実施**：Pyodide（外部CDN）での実コード実行、利用者本人による最新版の試読確認。
- **承認待ち**：`/learn` 提案の `learning_proposal.md`（スキル3点微調整案）は未反映。

---

## 2. 確定した仕様と重要な判断理由（覆してはいけない前提）
- **文体・用語**：落ち着いた「です・ます」調（`〜なの？`/`〜しよう`/`！`/無理なたとえ/`付箋`/`ホワイトボード`/`道具`/`部品`/`取り込む` 禁止）。`ミュータブル`/`イミュータブル` 統一（`可変長`/`不変条件` は保護）。`旧教材` 参照禁止。
- **編集の安全ルール**：**同一ファイルへ `replace_file_content` を並列実行しないこと**。更新前は必ず `git fetch origin rebuild/r8` / `gh-pages`。
- **レイアウト・検証**：`<pre class="r8-cmd-walkthrough">`（`#` 解説コメント禁止）＋実出力 `<pre class="r8-cmd-output">` ＋折り畳み `<details class="line-guide r8-line-guide">`。表は `table.r8-compact-table`（スマホ393pxは2列・必要に応じて `th` に幅指定）。
- **保護**：巨大JSON全文読込・独立AI審査・凍結範囲（`B09〜B14`・情報数学・`main`・`.agents/skills/`・`RECOVERY-LOCK.json`・`part2-frozen.json`・`prototype/`）改変は禁止。

---

## 3. 変更した主要ファイルパス一覧
- **今回更新（優先5＋全129節クリーンアップ）**：
  - `docs/education/r8/recovery/build_remix.py`（Part I `detail` 欄の `関連旧教材` 定型句除去を追加）
  - `docs/education/r8/recovery/part1-feedback-fixes.json`（全36件：本文 `旧教材`・プレーン `detail` `旧教材`・残存 `可変` 全件）
  - `docs/education/r8/recovery/part1-feedback-guides.json`（計14ガイド・計16枚相当＋`part1-oop-additions.json` `C09`/`C14`）
  - `HANDOFF.md`（本資料）
- **先行完了済み**：`PYTHON_YOMU_EDITORIAL_GUIDE.md`（第10節）/ `part1-oop-additions.json` / `part1-details.json` / `part1-supplements-v2.json` / `part2-b01`〜`b03.json`

---

## 4. 次にやるべき残タスク（最優先の1手目）
1. **最優先の1手目（1回＝1章）**：**第Ⅰ部 第15章 モジュールとファイル（`C15`：`15.1`〜`15.5`）** を第14章（`C14`）と同基準で大幅拡充する（モジュール検索と `__name__`、公式ドキュメント読解・`pathlib.Path`、`with`・UTF-8/`cp932`・`FileNotFoundError`/`UnicodeDecodeError`、CSV `newline=""`/`DictReader`、JSON 型対応/`ensure_ascii=False`/`JSONDecodeError`、正規表現 `r'...'`/`match` vs `search` vs `fullmatch` を実Python出力＋複数SVG＋折り畳み行解説で詳解）。
2. **以降の残タスク**：
   - 第Ⅰ部 **第16章 総合実践（`C16`：`16.1`〜`16.2`）** の大幅拡充（複数ファイル構成図・読解手順・CSV→JSON設計検証）
   - 第Ⅱ部 **`B04`〜`B08`** の構成確認・順次改訂
