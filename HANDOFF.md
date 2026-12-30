# R8 引き継ぎ資料（2026-12-29 深さゲート運用中）
正本ブランチ：`rebuild/r8` ／ 確認用ページ：**https://dontodor3.github.io/python-yomu/**（`gh-pages` `d565ca9`）

---

## 1. 現在の到達点（確実に動いていること）
- **再発防止の機械ゲート稼働中**：`audit_part1_depth.py` ＋ `part1-depth-contract.json`（全39項目）が `r8_verify.py --mode part1` に接続済み。`AGENTS.md` にも **「深さゲート必須化・1回＝1〜2節・実測表で報告」** を追記済み。
- **現在の契約進捗：`12 passed / 27 debt`**（`C14` 8節 ＋ `C15` `15.1` 2節 ＋ `C15` `15.2` 2節が `passes: true`）。
- **第Ⅰ部 `C15` `15.2` の2節を全面書き直し完了（今回）**：
  - `docs-api`：純地の文 `89 → 1,517字`（`13段落`・平均`116字`・最長`174字`・SVG 1・lint 0）— 公式シグネチャ（`/`・`*`・既定値）、`sorted()` 違反時の実測 `TypeError` 2種、`sorted()` vs `list.sort()` の副作用、`math.sqrt` 例外・ライセンス確認。
  - `standard-tools`：純地の文 `140 → 1,260字`（`10段落`・平均`126字`・最長`165字`・SVG 1・lint 0）— `pathlib.Path`（`/`・属性・`with_suffix`・存在しないパス）、`Counter`/`datetime` 実測、`random` vs `secrets`・`math.isclose`・`copy.deepcopy` 注意。
- **未達リスト（`[DEBT]` 計27件）**：
  - **`C15` 残り6節**（目標1,000字・6段落以上）：`file-io`(190), `with-file`(153), `file-errors`(72), `csv`(142), `json`(72), `regex`(142)
  - **`C16` 全2節**（目標1,800字・10段落以上）：`multi-file-check`(275), `automation-mini`(268)
  - **`C09` 全5節**（目標600字・4段落以上）：`object-model`(597), `identity`(225), `sharing`(277), `args-object`(86), `typing`(209)
  - **`part1-feedback-guides.json` 全14節**（目標600字・4段落以上）
- **直近ビルド＆全検査 PASS**：`/tmp/r8-build/python-yomu-remix.html`（`5,702,561` 字 / `8,905,536` バイト / SHA256 `72880b58e937097037b243dabd3252fadbb907e4c3c855a82f4c167e0e667fbc`）。`r8_verify.py --mode part1` 全 PASS、`15.2` PC 1280px・スマホ 393px 横はみ出し **0px**・JSエラー0件・目視確認済み。
- **未実施**：Pyodide（外部CDN）での実コード実行、利用者本人による最新版の試読確認。
- **承認待ち**：`/learn` 提案の `learning_proposal.md`（スキル3点微調整案）は未反映。

---

## 2. 確定した仕様と重要な判断理由（覆してはいけない前提）
- **1回＝1〜2節だけ書き直す**：必ず `audit_part1_depth.py --entries <sid...>` が exit 0 を返してから `passes: true` へ上げる。
- **完了報告は `raw` ではなく純地の文で報告する**：SVG・`<pre>`・`<details>`・`<table>`・見出しを除いた実測値と段落数・合否を必ず表で示す。
- **文体・用語・保護**：落ち着いた「です・ます」調、`ミュータブル`/`イミュータブル`、`旧教材=0`、同一ファイルへ `replace_file_content` を並列実行しない、f-string 内の集合/辞書は `{{...}}`。凍結範囲（`B09〜B14`・情報数学・`main`・`.agents/skills/`・`RECOVERY-LOCK.json`・`part2-frozen.json`・`prototype/`）改変は禁止。

---

## 3. 変更した主要ファイルパス一覧
- **今回更新（C15 15.2 書き直し）**：
  - `docs/education/r8/recovery/part1-c15-additions.json`（`docs-api`・`standard-tools` の2節のみ全面改稿）
  - `docs/education/r8/recovery/part1-depth-contract.json`（`docs-api`・`standard-tools` を `passes: true` へ更新）
  - `HANDOFF.md`（本資料）
- **基盤**：`AGENTS.md` / `docs/education/r8/recovery/audit_part1_depth.py` / `docs/education/r8/recovery/r8_verify.py`

---

## 4. 次にやるべき残タスク（最優先の1手目）
1. **最優先の1手目（1回＝2節）**：**`C15` `15.3`（`file-io`・`with-file`）** を同じ厚み（各 `1,200〜1,800` 純地の文・10段落前後・Python 3.12.16実出力・折り畳み行解説・`passes: true` 昇格）で書き直す。
2. **以降の順番（すべて 1回＝1〜2節ずつ）**：
   - `C15` `15.3`（`file-errors`）＋ `15.4`（`csv` または `json`）
   - `C15` `15.4`（残り）→ `15.5`（`regex`）
   - `C16` `16.1`（`multi-file-check`）→ `16.2`（`automation-mini`）
   - その後、`C09` / `part1-feedback-guides.json` の未達分と第Ⅱ部 `B04`〜`B08` へ進む。
