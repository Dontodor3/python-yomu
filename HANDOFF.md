# R8 第Ⅰ部完成維持＋第Ⅱ部 B01〜B06（基盤・設計・品質6章・3段構成）実装済（2026-12-25）
正本 `rebuild/r8`（前コミット `a072cf8`）。最優先方針：[part1-improvement-plan.md](docs/education/r8/recovery/part1-improvement-plan.md)。
4スキル正本：[docs/education/r8/recovery/antigravity-skills/](docs/education/r8/recovery/antigravity-skills/)。
**許可範囲（最小ロック更新済）**：第Ⅰ部Python本編＋**第Ⅱ部 `B01〜B06`（6章）のみ**（`RECOVERY-LOCK.json` / `check_lock.py` 更新済み）。
**禁止維持**：第Ⅱ部 `B07〜B14` 本文改訂（明示承認前）・独立情報数学・`main`統合・`gh-pages`更新・正式公開・独立AI審査。

## 1. 今回の実施内容（`B04`・`B05`・`B06` 3段構成縦断制作）
- **`B04` 要求・仕様・設計判断**（`part2-b04.json`）
  - ①各節ページ（`requirements`, `acceptance`, `design-model`, `tradeoffs`, `plan`, `design-review`）：R7原文・確認問題保全＋独自SVG図＋操作シミュレータ（`tradeoff-sim`：CSV/JSON/SQLite比較）＋補足ジャンプカード。
  - ②独立章末演習 `B04-check`（統合6問・誤答別理由・回答保持付き復習往復）。
  - ③独立詳細補足 `SUP-B04`（`nav.r8-detail-toc` `position: static`＋4テーマ：`req-vs-solution`, `acceptance-table`, `data-model-keys`, `tradeoff-matrix`）。
- **`B05` ソフトウェア構造と保守**（`part2-b05.json`：1節集中＋深掘り）
  - ①各節ページ（`refactor`）：R7原文保全＋機能変更との比較表＋独自SVG図＋操作シミュレータ（`refactor-sim`：リファクタリング4段階ステップ）＋実Python境界テスト例＋補足ジャンプカード。
  - ②独立章末演習 `B05-check`（統合6問・誤答別理由・復習往復）。
  - ③独立詳細補足 `SUP-B05`（`nav.r8-detail-toc` `position: static`＋4テーマ：`safe-refactor-steps`, `over-abstraction`, `code-smells`, `cohesion-coupling`）。
- **`B06` テスト・デバッグ・品質**（`part2-b06.json`）
  - ①各節ページ（`test-level`, `test-quality`, `pytest-use`）：R7原文保全＋テストピラミッドSVG＋操作シミュレータ（`test-oracle-sim`：甘いテスト vs 境界テスト）＋実Python簡易テスト実行例＋補足ジャンプカード。
  - ②独立章末演習 `B06-check`（統合6問・`B06-Q6` 復習往復）。
  - ③独立詳細補足 `SUP-B06`（`nav.r8-detail-toc` `position: static`＋4テーマ：`test-levels-table`, `coverage-limits`, `pytest-basics`, `ai-test-audit`）。
- **回帰検査・UI更新**：`build_remix.py`（`PART2_UNITS` に `B04〜B06` 追加）、`remix_ui.js`（サイドバー表示 `B01〜06制作済 / B07〜14固定`＋3シミュレータ追加）、`test_remix.py`（第Ⅱ部85ページ・`B07` `algorithm` 凍結確認）、`test_part2_b04_b06.py` 新規作成。

## 2. 完了状態の4区分（混同禁止）
1. **制作保存**：`rebuild/r8` に保存（最新コミットIDは直後の `git push` 出力参照）。
2. **ビルド**：`build_remix.py` 成功（4,212,789文字、SHA256 `d57c38b570a107ef06afa725224f41e6d80a801377088b5d0dca0f171008cd95`）。`check_lock.py` 合格、`B07〜B14`・情報数学凍結一致、`B01〜B06` 全アンカー・SVGエスケープ・6問チェック・4テーマ補足検証合格。
3. **学習体験・検査**：
   - `test_worker_harness.py`（CPython 3.12実実行）：10/10合格
   - `check_openings.py --max-flagged 0`：0/110合格
   - `test_review_fixes.py`：合格
   - `test_remix.py`（PC 1280px・スマホ 393px）：合格（第Ⅰ部16章70ページ・129ID・658問非退行、第Ⅱ部85ページ、`B01〜06制作済 / B07〜14固定`、`algorithm` 凍結案内確認）
   - `test_part2_b01.py` / `test_part2_b02_b03.py` / `test_part2_b04_b06.py`（PC 1280px・スマホ 393px）：全合格（操作シミュレータ・6問×6章章末演習・復習往復・補足 `nav.r8-detail-toc` `position: static`・横はみ出しゼロ）
   - 目視確認：`b04-1280-tradeoffs.png`, `b05-1280-refactor.png`, `b06-1280-test-quality.png`, `b05-393-refactor.png`, `b06-393-test-quality.png`, `b06-393-supp.png` 確認済み（重なり・はみ出しなし、右上バッジ正確、補足目次カード静的配置確認）。
   - **未検証**：外部CDN（Pyodide 0.27.7）経由の実ブラウザ生Python実行確認、および利用者ご自身による試読。
4. **利用者に届く版**：
   - 私的試読HTML（最新版）：会話アーティファクト内 `scratch/preview/index.html`（SHA256 `d57c38b5...`）。
   - `gh-pages`（`https://dontodor3.github.io/python-yomu/r8-part1/`）は規約により**未更新（旧版のまま）**。

## 3. 次工程（承認待ち）
- 第Ⅱ部の基盤・設計・品質6章（`B01〜B06`）完了。次は基礎CS・外部連携群：**`B07`（アルゴリズム・計算量・性能）・`B08`（通信・Web・API）**。
- **推奨思考レベル**：高（計算量・HTTP/APIの図解、操作シミュレータ、章末監査問題を2章まとめて組むため）。
