# R8 引き継ぎ資料（2026-12-29 深さゲート導入版）
正本ブランチ：`rebuild/r8` ／ 確認用ページ：**https://dontodor3.github.io/python-yomu/**（`gh-pages` `9918b62`）

---

## 1. 現在の到達点（確実に動いていること）
- **再発防止の機械ゲート導入完了（今回）**：
  - `docs/education/r8/recovery/audit_part1_depth.py`（純地の文・段落数・平均長・最長段落・禁止語・f-string事故を検査し、違反は終了コード1で停止）＋受け入れ契約 `docs/education/r8/recovery/part1-depth-contract.json`（全39項目）を作成。
  - `docs/education/r8/recovery/r8_verify.py` の `--mode part1` / `full` に接続済み。`AGENTS.md` にも **「深さゲート必須化・1回＝1〜2節・実測表で報告」** を恒久ルールとして追記済み。
  - **現在の契約進捗：`10 passed / 29 debt`**（`C14` 8節 ＋ `C15` `15.1` 2節が `passes: true`）。
- **第Ⅰ部 `C15` `15.1` の2節を本物の厚みで書き直し完了（今回）**：
  - `module`：純地の文 `80 → 2,037字`（`16段落`・平均`127字`・最長`169字`・SVG 1・lint 0）— `import` 3形式と `NameError`、`from *`/`as`、`sys.modules`/`sys.path`、自作 `json.py` の循環インポート実測。
  - `import-execution`：純地の文 `241 → 1,513字`（`11段落`・平均`137字`・最長`173字`・SVG 1・lint 0）— 初期化の意味、`__name__`、`sys.modules` 再利用実測、`if __name__ == "__main__":` の境界、AIコード安全確認。
- **未達リスト（`[DEBT]` 計29件・正直に管理中）**：
  - **`C15` 残り8節**（目標1,000字・6段落以上）：`docs-api`(89), `standard-tools`(140), `file-io`(190), `with-file`(153), `file-errors`(72), `csv`(142), `json`(72), `regex`(142)
  - **`C16` 全2節**（目標1,800字・10段落以上）：`multi-file-check`(275), `automation-mini`(268)
  - **`C09` 全5節**（目標600字・4段落以上）：`object-model`(597), `identity`(225), `sharing`(277), `args-object`(86), `typing`(209)
  - **`part1-feedback-guides.json` 全14節**（目標600字・4段落以上）：`tuple`(408)〜`conditional-expression`(72)
- **直近ビルド＆全検査 PASS**：`/tmp/r8-build/python-yomu-remix.html`（`5,695,294` 字 / `8,892,971` バイト / SHA256 `0da921d17982ea1093cebf31a0fb0a8e5846599a3dd106e5119cd231c2eb39d9`）。`r8_verify.py --mode part1` 全 PASS、`15.1` PC 1280px・スマホ 393px 横はみ出し **0px**・JSエラー0件・目視確認済み。
- **未実施**：Pyodide（外部CDN）での実コード実行、利用者本人による最新版の試読確認。
- **承認待ち**：`/learn` 提案の `learning_proposal.md`（スキル3点微調整案）は未反映。

---

## 2. 確定した仕様と重要な判断理由（覆してはいけない前提）
- **1回＝1〜2節だけ書き直す**：10節一括生成すると要約化・薄肉化する。必ず `audit_part1_depth.py --entries <sid...>` が exit 0 を返してから `passes: true` へ上げる。
- **完了報告は `raw` ではなく純地の文で報告する**：SVG・`<pre>`・`<details>`・`<table>`・見出しを除いた実測値と段落数・合否を必ず表で示す。
- **文体・用語・保護**：落ち着いた「です・ます」調、`ミュータブル`/`イミュータブル`、`旧教材=0`、同一ファイルへ `replace_file_content` を並列実行しない、f-string 内の集合/辞書は `{{...}}`。凍結範囲（`B09〜B14`・情報数学・`main`・`.agents/skills/`・`RECOVERY-LOCK.json`・`part2-frozen.json`・`prototype/`）改変は禁止。

---

## 3. 変更した主要ファイルパス一覧
- **今回更新（機械ゲート＋ルール＋15.1書き直し）**：
  - `AGENTS.md`（第Ⅰ部追加ガイドの深さゲート必須化・1回＝1〜2節ルール追記）
  - `docs/education/r8/recovery/audit_part1_depth.py`（新規・決定論的深さ＆品質ゲート）
  - `docs/education/r8/recovery/part1-depth-contract.json`（新規・全39項目の受け入れ契約）
  - `docs/education/r8/recovery/r8_verify.py`（`--mode part1`/`full` にゲート接続）
  - `docs/education/r8/recovery/part1-c15-additions.json`（`module`・`import-execution` の2節のみ全面改稿）
  - `HANDOFF.md`（本資料）

---

## 4. 次にやるべき残タスク（最優先の1手目）
1. **最優先の1手目（1回＝2節）**：**`C15` `15.2`（`docs-api`・`standard-tools`）** を `15.1` と同じ厚み（各 `1,200〜1,800` 純地の文・10段落前後・Python 3.12.16実出力・折り畳み行解説・`passes: true` 昇格）で書き直す。
2. **以降の順番（すべて 1回＝1〜2節ずつ）**：
   - `C15` `15.3`（`file-io`・`with-file`）→ `file-errors`
   - `C15` `15.4`（`csv`・`json`）→ `15.5`（`regex`）
   - `C16` `16.1`（`multi-file-check`）→ `16.2`（`automation-mini`）
   - その後、`C09` / `part1-feedback-guides.json` の未達分と第Ⅱ部 `B04`〜`B08` へ進む。
