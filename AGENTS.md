## 最優先の現行運用契約（2026-12-25整理）
正本は `rebuild/r8`。再開時は `HANDOFF.md` と対象章ファイルのみ読み、巨大JSON（`MIGRATION.json` / `ROUTE-DESIGN.json` / `PROGRESS.json`）や旧履歴は全文読込しない。

- **スキルと段階的参照**：スキル正本は `docs/education/r8/recovery/antigravity-skills/` の4スキル（`python-yomu-author` / `interactive` / `preserve` / `resume`）。必要時のみ該当スキルを読み、編集時のみ [編集判断ガイド](docs/education/r8/recovery/PYTHON_YOMU_EDITORIAL_GUIDE.md) の該当箇所を参照する。
- **文体・品質の基準**：
  - 全編を **第Ⅰ部と同じ落ち着いた「です・ます」調** に統一する（`〜なの？`・`〜しよう`・`新しい言葉①`・過剰な `！`・無理なたとえ話の連発を禁止）。未定義語を初出で短く定義し、必要な説明は本編に書く（補足投げ・旧教材リンク禁止）。
  - 問題数・分量は機械的な一律数値で増減させず、重複の有無と学習価値でバランスよく決める。型の性質としての「可変／不可変」は `ミュータブル`／`イミュータブル` に統一（「可変長」「不変条件」は保護）。
- **絶対禁止・凍結保護**：
  - 独立AI審査（別AI・別チャット審査・代理審査・定例依頼書）は全面禁止。著者点検・機械検査・実画面目視のみ行う。
  - `RECOVERY-LOCK.json` が凍結とする範囲（`B09〜B14` 本文改訂・独立情報数学）、正式公開、`main` 統合、追加課金、`.agents/skills/` 変更、固定R7閲覧版 `00e94a2` 原文・既存ID・`recovery/part2-frozen.json` の破壊は禁止。
  - **確認用ページ（利用者明示合意）**：作業完了のたびに `gh-pages`（https://dontodor3.github.io/python-yomu/）を自動更新する（毎回の許可確認は不要）。
- **省消費検証（単一ランナー）**：
  - 逐次・簡潔出力の `docs/education/r8/recovery/r8_verify.py --mode <docs|part1|part2|full>` を使う（文書変更のみなら `--mode docs`）。アドホックな長大ワンライナーや一時ファイルのコミットは避ける。
- **第Ⅰ部の品質検査・統合方針（2026-12-30更新）**：
  - `docs/education/r8/recovery/audit_part1_depth.py` では **文字数・段落数・「1.5倍」のような機械的な分量ゲートを廃止**し、禁止表現・f-string事故（`{{`・`json.dumps((` 等）・表クラス欠落・SVG XML破損・`<details>`/`<pre>`開閉不一致・重複 `data-reviewed-term`・二階建て `詳解：` 残存といった **実不具合の検査のみ** を行う（文字数は参考値として、`base_only` だけでなく `old_add` を含めた `old_REAL` を併記する）。
  - 既存追加ガイド（`part1-oop-additions` / `part1-c15-additions` / `part1-c16-additions` / `part1-feedback-guides`）の内容を削って別枠を消すのではなく、**解説・具体例・失敗例・図解を削らずに本編へ統合**する。
- **終了報告・`HANDOFF.md`**：非プログラマに分かる平易な日本語で **①制作保存 ②ビルド（実測数値・SHA256） ③学習体験（実施／未実施項目） ④利用者に届く版** の4区分に分け、推奨思考レベルと続行指示を添える。
