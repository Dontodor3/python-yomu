# Pythonを読む — 最新引き継ぎ
更新日: 2026-12-15。リポジトリ Dontodor3/python-yomu、作業ブランチ rebuild/r7。対象原稿・検査済みコミット `0a98a69ede92e2858b084885e7af3b18d0b674c8`。本引き継ぎの追加コミットは文書のみ。開始時はリモートHEADと差分を確認。

## 現状
- R7第1章6節・第2回改稿と著者点検済み。全202節のうち27節に原稿あり。情報数学17節・旧Python96節保全。独立教育審査0/219節、人間試読0。
- 第1章：旧21例・29問を保持し2問追加、用語カード124箇所、候補判定156組。修正・効率測定は docs/education/r7/reviews/chapter1-round2.md。
- CI 49421650266 は対象原稿コミットで completed/success。Python3.12/3.14、ブラウザ、実行、数学、旧版回帰の各結果は https://github.com/Dontodor3/python-yomu/actions/runs/49421650266 に保存。最新HEADで原稿・依存が変わっていないか確認する。
- 章単位審査JSONは同一原稿比較で655.1→279.5 KiB（57.3%削減）。実際の利用枠/トークン消費は未計測。独立審査の検出力比較は未完。
- 旧版・main・公開は変更しない。GitHub外のローカル変更の有無はこの環境から完全には確認できない。

## 次の作業（第1章・独立教育審査）
新規の独立セッションで docs/education/r7/reviews/chapter1-review-request.md に従い、src/redesign-r3/chapter1.json の全6節・例・図・設問、assets/chapter1.md、関連する旧実文と辞典を確認する。章パケットは python scripts/r7_pipeline.py prepare --chapter 1 で生成可能。著者の評価を根拠とせず欠陥を特定し、現行fingerprintに対応する chapter1-independent.json を実際に審査した場合のみ保存。判定記録の検証後に編集担当が欠陥修正・差分再検査を行う。同一セッションで代用しない。独立セッションに移るまで承認保留。
次段階はR7評価（欠陥検出、利用量・作業量、手戻り）、続いて第2章。第1章の重大欠陥を残したまま依存章を承認しない。

## 制作統括・役割分担
制作統括専用チャットの運用、独立審査の後にR7の実効性を評価する基準、基本読解ルートを優先する方針を CONTINUITY.md の「制作統括・教育設計の担当」に保存。統括による確認時点のHEADは ac9a15ad471d、原稿検査コミットとの差分はAGENTS/HANDOFF/CONTINUITYの文書のみ。CI 49421650266 の全工程成功を確認。独立審査は未実施のまま。次工程は変更しない。

## 読む場所
AGENTS.md → docs/education/r7/WORKFLOW.md・CONTINUITY.md・PROGRESS.json → 対象章の資産索引と原稿。必要時のみ旧版や研究原典。以前のR6/R5運用をそのまま復活させない。説明資産と具体例を守り、用語の技術的初出カードを省略しない。正式公開は別承認。利用者は個別校正・ファイル操作を担当しない。
