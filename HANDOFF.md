# R8 引き継ぎ資料（2026-12-30 深さゲート運用中）
正本ブランチ：`rebuild/r8` ／ 確認用ページ：**https://dontodor3.github.io/python-yomu/**（`gh-pages` `d95ddd1`）

---

## 1. 現在の到達点（確実に動いていること）
- **再発防止の機械ゲート稼働中**：`audit_part1_depth.py` ＋ `part1-depth-contract.json`（全39項目）が `r8_verify.py --mode part1` に接続済み。`AGENTS.md` にも **「深さゲート必須化・1回＝1〜2節・実測表で報告」** を追記済み。
- **現在の契約進捗：`14 passed / 25 debt`**（`C14` 8節 ＋ `C15` `15.1` 2節 ＋ `C15` `15.2` 2節 ＋ `C15` `15.3` 2節が `passes: true`）。
- **第Ⅰ部 `C15` `15.3` の2節を全面書き直し完了（今回）**：
  - `file-io`：純地の文 `190 → 1,082字`（`10段落`・平均`108字`・最長`136字`・SVG 1・lint 0）— バイト列・エンコード/デコード、`UTF-8` vs `cp932` 実測 `UnicodeDecodeError`、`"w"` が開いた瞬間に空にする実証、`FileExistsError`（`"x"`）、相対パス基準と3層の区別。
  - `with-file`：純地の文 `153 → 1,181字`（`10段落`・平均`118字`・最長`154字`・SVG 1・lint 0）— 手動 `close()` の閉じ忘れ理由、`with` が例外時でも閉じること・例外は消さないこと、閉じた後 `read()` の実測 `ValueError`、バッファリングと保存成功の区別。
- **未達リスト（`[DEBT]` 計25件）**：
  - **`C15` 残り4節**（目標1,000字・6段落以上）：`file-errors`(72), `csv`(142), `json`(72), `regex`(142)
  - **`C16` 全2節**（目標1,800字・10段落以上）：`multi-file-check`(275), `automation-mini`(268)
  - **`C09` 全5節**（目標600字・4段落以上）：`object-model`(597), `identity`(225), `sharing`(277), `args-object`(86), `typing`(209)
  - **`part1-feedback-guides.json` 全14節**（目標600字・4段落以上）
- **直近ビルド＆全検査 PASS**：`/tmp/r8-build/python-yomu-remix.html`（`5,707,903` 字 / `8,914,948` バイト / SHA256 `e00a540ac478dd1124accb056903c61fa141a04020d61819051899e72b2d3eeb`）。`r8_verify.py --mode part1` 全 PASS、`15.3` PC 1280px・スマホ 393px 横はみ出し **0px**・JSエラー0件・目視確認済み。
- **未実施**：Pyodide（外部CDN）での実コード実行、利用者本人による最新版の試読確認。
- **承認待ち**：`/learn` 提案の `learning_proposal.md`（スキル3点微調整案）は未反映。

---

## 2. 確定した仕様と重要な判断理由（覆してはいけない前提）
- **1回＝1〜2節だけ書き直す**：必ず `audit_part1_depth.py --entries <sid...>` が exit 0 を返してから `passes: true` へ上げる。
- **完了報告は `raw` ではなく純地の文で報告する**：SVG・`<pre>`・`<details>`・`<table>`・見出しを除いた実測値と段落数・合否を必ず表で示す。
- **文体・用語・保護**：落ち着いた「です・ます」調、`ミュータブル`/`イミュータブル`、`旧教材=0`、同一ファイルへ `replace_file_content` を並列実行しない、f-string 内の集合/辞書は `{{...}}`。凍結範囲（`B09〜B14`・情報数学・`main`・`.agents/skills/`・`RECOVERY-LOCK.json`・`part2-frozen.json`・`prototype/`）改変は禁止。

---

## 3. 変更した主要ファイルパス一覧
- **今回更新（C15 15.3 file-io・with-file 書き直し）**：
  - `docs/education/r8/recovery/part1-c15-additions.json`（`file-io`・`with-file` の2節のみ全面改稿）
  - `docs/education/r8/recovery/part1-depth-contract.json`（`file-io`・`with-file` を `passes: true` へ更新）
  - `HANDOFF.md`（本資料）
- **基盤**：`AGENTS.md` / `docs/education/r8/recovery/audit_part1_depth.py` / `docs/education/r8/recovery/r8_verify.py`

---

## 4. 次にやるべき残タスク（最優先の1手目）
1. **最優先の1手目（1回＝2節）**：**`C15` `file-errors`（15.3後半）＋ `csv`（15.4前半）** を同じ厚み（各 `1,100〜1,600` 純地の文・10段落前後・Python 3.12.16実出力・折り畳み行解説・`passes: true` 昇格）で書き直す。
2. **以降の順番（すべて 1回＝1〜2節ずつ）**：
   - `C15` `json`（15.4後半）＋ `regex`（15.5）
   - `C16` `multi-file-check`（16.1）→ `automation-mini`（16.2）
   - その後、`C09` / `part1-feedback-guides.json` の未達分と第Ⅱ部 `B04`〜`B08` へ進む。
