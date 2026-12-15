# Pythonを読む — R7 最新引き継ぎ
F25〜F27横断独立審査の全10欠陥に対する修正候補と著者点検を保存。教材原稿 e37e4dc2aaaca6072c8a4863a6f64e5ea86e0385、技術修正候補 7697aef311cb84a97cc319979fb8cd742b925b4a。42節239問（必須150・任意89、既存237問のID/順序保全、2問追加、既存16問を任意→必須）。旧審査正本 docs/education/r7/reviews/assessment-f25-f27-independent.json、厳密差分・目標対応 docs/education/r7/reviews/assessment-f25-f27-corrections.json、限定再審査資料 docs/education/r7/reviews/assessment-f25-f27-corrections-evidence.json。
旧CI 49539431118：構造・実行・両Pythonビルド・4画面幅の本文/設問検査は成功、案内画面起動時に旧回答移行の永続保存テスト失敗、後続検査未実施。原因を特定し候補ビルダーの起動時保存と回帰検査のみ修正。教材は変更なし。42fingerprintは旧CIログから実測・3ファイル照合保存。新CIで一致を再確認するまで最終確定保留。
新CI 49541844108（in_progress/未確定、14/23工程成功確認）。r7-preview-html artifact 16880486699
次：CI 49541844108 の全工程と42fingerprintの一致を確認。失敗時は修正・再検査。全合格まで独立再審査開始不可。 再審査対象は7節の変更本文、変更・追加設問、全150必須の目標対応・分類、6章の共通UI/記録処理（起動時移行保存を含む）、具体的な依存影響。非影響部分は前回独立審査証拠再利用。新版第1〜6章の内部承認まで第7・8章制作禁止。Codex休止、人間試読・実機未実施、正式公開・mainマージ禁止。
