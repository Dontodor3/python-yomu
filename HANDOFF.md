# R8 第Ⅰ部｜工程B完了＋補足目次重なりバグ修正・JS評価検証済（2026-12-25）
正本 `rebuild/r8`（前コミット `b64c04e`）。最優先方針は [part1-improvement-plan.md](docs/education/r8/recovery/part1-improvement-plan.md)。
4スキル正本：[docs/education/r8/recovery/antigravity-skills/](docs/education/r8/recovery/antigravity-skills/)（Antigravityローカル登録済み、`setup_local_skills.py` で再現可）。
独立AI審査・`main`統合・`gh-pages`更新・正式公開・第Ⅱ部/独立情報数学の制作・ロック変更は禁止。

## 1. 今回の追加修正・実検証（前コミット `b64c04e` からの差分）
- **実画面バグ修正（`remix_ui.css`）**：ベースR7の素の `nav { position: sticky; top: 76px }` が補足ページの `<nav class="r8-detail-toc">` にも効き、全章の補足ページで目次が本文の見出し・先頭段落に透明で重なる表示崩れをスクリーンショットで発見。`body.remix-enabled main nav.r8-detail-toc` で `position: static`＋カード背景へ修正し、PC（1280px）・スマホ（393px）の実画像で解消を確認。
- **回帰検査追加（`test_remix.py`）**：補足ページの `nav.r8-detail-toc` が `position: static` であることを自動検証。
- **JS評価済みハーネス一致確認**：ChromiumのJSエンジンに埋め込み `worker-source` の `harness` 文字列を実際に評価させ、CPython 3.12で `input()`・空行/`EOFError`・仮想ファイル・ローカルモジュール`import`の4ケースが一致することを確認。

## 2. 完了状態の4区分（混同禁止）
1. **制作保存**：`rebuild/r8` に保存（最新コミットIDは直後の `git push` 出力参照）。
2. **ビルド**：`build_remix.py` 成功（4,095,043文字、SHA256 `9e313289b7227a916a8db1885b9388ff595caedd57298ef05a3f32025d562fe6`）。`check_lock.py` 合格、第Ⅱ部・情報数学凍結一致。
3. **学習体験・検査**：
   - `test_worker_harness.py`（CPython 3.12実実行）：10/10合格
   - Chromium JS評価済みハーネス検証：4/4合格
   - `check_openings.py --max-flagged 0`：0/110合格
   - `test_review_fixes.py`：合格
   - `test_remix.py`（PC 1280px・スマホ 393px、`nav.r8-detail-toc` `position: static`・9補足SVG含む）：合格
   - 目視確認：`stageb-1280-reference-path.png`・`stageb-393-copy-boundary.png` で重なり解消・SVG/表/コード表示とも正常を確認。
   - **未検証**：外部CDN（Pyodide 0.27.7）経由の実ブラウザ生Python実行確認（通信なし環境のため未実施）、および人間による第Ⅰ部全体の通し試読。
4. **利用者に届く版**：
   - 私的試読HTML（最新版）：会話アーティファクト内 `scratch/preview/index.html`（SHA256 `9e313289...`）。
   - `gh-pages`（`https://dontodor3.github.io/python-yomu/r8-part1/`）は**規約により未更新（旧版のまま）**。

## 3. 次の作業（人間試読待ち）
- 機械整備・工程A・工程B（全67補足深化・第1章SVG復元・実行環境強化）は一通り完了。
- 次に行うべき確認：
  1. 利用者が私的試読HTML（または別途明示承認後に更新した `gh-pages`）でネット接続ありのPC/スマホから `input-convert` の `input()` や `file-io` の `open()` を実Pyodideで実行し、気になる箇所（表現・操作・レイアウト）をまとめてメモする。
  2. 必要に応じて `gh-pages` 反映の明示承認を行う（承認があるまで `gh-pages` は触らない）。
- **推奨思考レベル**：低〜中（次は試読フィードバックの反映または `gh-pages` 承認後の配備が中心。大きな設計変更が不要な限り中で十分）。
- **次回の再開指示**：「R8を再開してください」
  > R8を再開してください。最新HANDOFF.mdに従い、私の試読フィードバック（または外部CDNでの実Pyodide動作確認結果）をもとに必要な局所修正を行い、`check_lock.py`・`test_worker_harness.py`・`build_remix.py`・`check_openings.py --max-flagged 0`・`test_remix.py` で確認後に `rebuild/r8` へ保存してください。独立AI審査、`gh-pages`更新（別途明示承認がない限り）、`main`統合、第Ⅱ部・情報数学の制作、ロック変更は禁止です。
