# R8 引き継ぎ資料（2026-12-30 C15・C16 深さゲート完遂）
正本ブランチ：`rebuild/r8` ／ 確認用ページ：**https://dontodor3.github.io/python-yomu/**（`gh-pages` `5c58cac`）

---

## 1. 現在の到達点（確実に動いていること）
- **再発防止の機械ゲート稼働中**：`audit_part1_depth.py` ＋ `part1-depth-contract.json`（全39項目）が `r8_verify.py --mode part1` に接続済み。`AGENTS.md` にも **「深さゲート必須化・1回＝1〜2節・実測表で報告」** を記載済み。
- **現在の契約進捗：`20 passed / 19 debt`**（**`C14` 8節 ＋ `C15` 全10節 ＋ `C16` 全2節がすべて `passes: true`、`C15`・`C16` の負債は 0 件**）。
- **今回完了した 6節（内部3段階・2節ずつゲート合格確認・既存SVG 8枚完全保全）**：
  - `file-errors`（15.3）：純地の文 `72 → 1,318字`（`11段落`・平均`119字`・最長`148字`・SVG 1・lint 0）
  - `csv`（15.4）：純地の文 `142 → 1,091字`（`9段落`・平均`121字`・最長`138字`・SVG 1・lint 0）
  - `json`（15.4）：純地の文 `72 → 1,292字`（`10段落`・平均`129字`・最長`157字`・SVG 1・lint 0）
  - `regex`（15.5）：純地の文 `142 → 1,114字`（`9段落`・平均`123字`・最長`144字`・SVG 1・lint 0）
  - `multi-file-check`（16.1）：純地の文 `275 → 1,910字`（`15段落`・平均`127字`・最長`160字`・SVG 2・lint 0）
  - `automation-mini`（16.2）：純地の文 `268 → 1,892字`（`14段落`・平均`135字`・最長`218字`・SVG 2・lint 0）
- **未達リスト（`[DEBT]` 計19件、`C15`・`C16` 以外の既存負債）**：
  - **`C09` 全5節**（目標600字・4段落以上）：`object-model`(597), `identity`(225), `sharing`(277), `args-object`(86), `typing`(209)
  - **`part1-feedback-guides.json` 全14節**（目標600字・4段落以上）：`tuple`, `assign-advanced`, `define`, `arguments`, `function-values`, `sequence`, `range`, `dict-walk`, `iteration`, `expr`, `operator`, `precedence`, `slice`, `conditional-expression`
- **直近ビルド＆全検査 PASS**：`/tmp/r8-build/python-yomu-remix.html`（`5,732,252` 字 / `8,954,803` バイト / SHA256 `a68d32a9165c5d10b4573ae2c4fd84b5dc7c7df06855dfd822919af004d0b300`）。`r8_verify.py --mode part1` 全 PASS、`15.3`〜`16.2` の PC 1280px・スマホ 393px 横はみ出し **0px**・表はみ出し **0px**・JSエラー0件・目視確認済み。
- **未実施**：Pyodide（外部CDN）での実コード実行、利用者本人による最新版の試読確認。
- **承認待ち**：`/learn` 提案の `learning_proposal.md`（スキル3点微調整案）は未反映。

---

## 2. 確定した仕様と重要な判断理由（覆してはいけない前提）
- **必ず `audit_part1_depth.py --entries <sid...>` が exit 0 を返してから `passes: true` へ上げる**。まとめて進める場合も内部で2節ずつ検証する。
- **完了報告は `raw` ではなく純地の文で報告する**：SVG・`<pre>`・`<details>`・`<table>`・見出しを除いた実測値と段落数・合否を必ず表で示す。
- **文体・用語・保護**：落ち着いた「です・ます」調、`ミュータブル`/`イミュータブル`、`旧教材=0`、同一ファイルへ `replace_file_content` を並列実行しない、f-string 内の集合/辞書は `{{...}}`、`<pre class="r8-cmd-output">` でもネスト辞書末尾の `}}` が起きないよう整形出力にする。凍結範囲（`B09〜B14`・情報数学・`main`・`.agents/skills/`・`RECOVERY-LOCK.json`・`part2-frozen.json`・`prototype/`）改変は禁止。

---

## 3. 変更した主要ファイルパス一覧
- **今回更新（C15 残り4節・C16 全2節 全面書き直し）**：
  - `docs/education/r8/recovery/part1-c15-additions.json`（`file-errors`・`csv`・`json`・`regex` を全面改稿）
  - `docs/education/r8/recovery/part1-c16-additions.json`（`multi-file-check`・`automation-mini` を全面改稿）
  - `docs/education/r8/recovery/part1-depth-contract.json`（上記6節を `passes: true` へ更新、計 `20/39`）
  - `HANDOFF.md`（本資料）
- **基盤**：`AGENTS.md` / `docs/education/r8/recovery/audit_part1_depth.py` / `docs/education/r8/recovery/r8_verify.py`

---

## 4. 次にやるべき残タスク（最優先の1手目）
1. **最優先の選択肢（利用者判断待ち）**：
   - **A案（第Ⅰ部の残り負債を消化）**：`C09`（`object-model`, `identity`, `sharing`, `args-object`, `typing`）または `part1-feedback-guides.json`（14節）を 2節ずつ厚くして第Ⅰ部の深さ負債をゼロにする。
   - **B案（第Ⅱ部の書き直しへ進む）**：`B04`〜`B08` の薄くなっている章を同じ基準で仕上げる。
2. **確認用**：まずは https://dontodor3.github.io/python-yomu/ で第15章 `15.3`〜`15.5` と第16章 `16.1`・`16.2` を試読し、違和感があればお知らせください。
