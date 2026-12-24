# R8 第Ⅰ部｜Antigravity移行・4スキル整備・工程A実施・工程B着手（2026-12-25）
正本 `rebuild/r8`（基点 `7b2a855`）。最優先方針は [part1-improvement-plan.md](docs/education/r8/recovery/part1-improvement-plan.md)。
独立AI審査・`main`統合・`gh-pages`更新・正式公開・第Ⅱ部/独立情報数学の制作・ロック変更は引き続き禁止。

## 1. 制作環境（Antigravity 4スキル）
- **正本（ロック許可範囲 `recovery/` 内）**：`docs/education/r8/recovery/antigravity-skills/`
  - `python-yomu-author`（教材執筆・縦断改訂・補足・演習）
  - `python-yomu-interactive`（図解・操作・Pyodide実Python・UI）
  - `python-yomu-preserve`（全世代資産の保全・退行防止）
  - `python-yomu-resume`（自律再開・省消費・検査・保存引き継ぎ）
- **ローカル自動登録**：`python docs/education/r8/recovery/antigravity-skills/setup_local_skills.py`
  - `.agents/skills/` や `check_lock.py` には触れず、`~/.gemini/config/skills.json` へ正本ディレクトリを登録・検証済み（`PASS local registration verified`）。
  - Antigravityが新規会話でもこの4スキルを自動検出できる構成。ChatGPTからは同じ4本の `SKILL.md` を参照すれば同一方針で再開可能。

## 2. 今回の実施内容（工程A＋工程B先行分）
- **基点CI失敗の解消**：`part1-context-fixes.json` の `class-method` 冒頭を「目的・概念 → 2つのカウンタの具体例」へ修正（`check_openings.py --max-flagged 0` が `0/110` で合格）。
- **第Ⅰ部全体の実行要件抽出**：`audit_runtime_requirements.py` を新規作成して全129小節・444旧実行例＋本文 `<pre><code>` をAST走査。
  - 標準モジュール（`math`, `csv`, `json`, `copy`, `io`, `dataclasses`, `decimal`, `sys`, `re`, `pathlib`, `tempfile`）と `open()`・`try`/`raise`/`with`/`yield`/`while` はPyodide範囲内。
  - 本文に `input()` 例が1件（`input-convert`）あるのに実行例が0件かつ未対応エラーだったギャップを特定。
- **共通Python実行環境の強化**（`worker_upgrade.js` / `part1-runner-upgrades.json` / `build_remix.py` / `remix_ui.css`）：
  - `input(prompt='')` を**事前入力欄（`#live-stdin`）**で実動作化（逐次対話待ちではないことをUIに明記、プロンプト出力・空行`''`と`EOFError`の区別・副作用非重複）。
  - 実行ごとの一時仮想フォルダ（`TemporaryDirectory`）を標準適用し、端末の実ファイルに触れず `open()` / `import` を実行可能化。生成ファイル一覧（`#live-files`）と `sys.modules` 掃除、エラー該当行（`source_line`）表示を追加。
  - `input-convert` に `input()` 実行例2件、`file-io` に直接 `open('memo.txt', 'x')` 例1件を追加（計129小節 / 447例）。
  - `test_worker_harness.py` で `worker_upgrade.js` から抽出した実PythonハーネスをCPython 3.12で検証（10/10ケース合格）。
- **第1章の図解復元と操作図解の初期展開**（`remix-rep-revisions.json` / `remix_ui.js`）：
  - `run`（1.1）へアプリ・OS・ハードウェア（CPU/RAM/SSD/入出力）の関係SVGを復元、`data-flow`（1.1）へ室温差の入力→処理→出力SVGを追加、`expect`（1.3）へ独立期待結果（480）vs 電卓再計算反例（124）比較SVGを追加。
  - 第1章・`number-model` の操作図解（`firstKinds`: `photo`/`flow`/`fixedflow`/`bits`/`radix`）を折りたたまず初期展開（`box.open = true`）へ変更。
- **工程B先行：薄い第9〜16章詳細補足10件の深化**（`part1-stage2c.json`）：
  - `C09/reference-path`, `C09/copy-boundary`, `C10/scope-search`, `C10/side-effect-contract`, `C11/lexing-layers`, `C12/unicode-bytes`, `C13/traceback-reading`, `C14/class-contract`, `C15/module-namespace`, `C16/integration-cases` に独自SVG・比較表・反例・実行結果を追加。

## 3. 完了状態の4区分（混同禁止）
1. **制作保存**：`rebuild/r8` に保存（最新コミットは直後の `git push` 出力参照）。
2. **ビルド**：`build_remix.py` 成功（4,073,226文字、SHA256 `7c5ce7693d28d2be18e98763b4b3588db03782d489ddf51203a9871234b40151`）。`check_lock.py` 合格、第Ⅱ部・情報数学凍結一致。
3. **学習体験・検査**：
   - `test_worker_harness.py`（CPython 3.12実実行、モックなし）：10/10合格
   - `check_openings.py --max-flagged 0`：0/110合格
   - `test_review_fixes.py`：合格
   - `test_remix.py`（PC 1280px・スマホ 393px、第1章SVG・初期展開・`#live-stdin` UI・第9〜16章補足SVG確認含む）：合格
   - 目視確認：`master-1280-p1-1.png`・`master-393-c10.png` を確認済み（SVG配置・スマホ幅とも崩れなし）
   - **未検証**：外部CDN（Pyodide 0.27.7）を使った実ブラウザ上での生Python実行確認（通信なし環境のため未実施）、および人間による第Ⅰ部全体の試読。
4. **利用者に届く版**：
   - 私的試読HTML（最新版）：会話アーティファクト内 `scratch/preview/index.html`（SHA256 `7c5ce769...`）。
   - `gh-pages`（`https://dontodor3.github.io/python-yomu/r8-part1/`）は**規約により未更新（旧版のまま）**。

## 4. 残存する具体的な課題と次工程（工程B）
- 工程Bで未強化のまま残る薄い補足トピック：`C10/argument-contract`（334字）、`C10/recursive-boundary`（412字）、`C11/evaluation-order-detail`（373字）、`C11/iterator-state`（337字）、`C13/exception-boundary`（383字）、`C13/test-table`（441字）、`C14/self-and-state`（393字）、`C14/attribute-storage`（479字）、`C15/file-modes`（623字）、`C15/serialization-contract`（645字）、`C16/integration-spec`（771字）。
- `archive/v13.23` 等と比べた第1章以外の操作図解の初期展開要否（学習動線上の自然な配置確認）と、C05〜C08 の薄い補足（`iteration-names` 408字、`loop-exits` 471字、`tuple-record` 503字、`arguments` 493字 等）の縦断補強。
- **推奨思考レベル**：中（残りの補足・本文・図解の局所改訂が中心で方針と共通実行基盤は確定済み。複雑な実装変更が出た場合のみ高）。
- **次回の再開指示**：「R8を再開してください」
  > R8を再開してください。最新HANDOFF.mdと4スキル（`docs/education/r8/recovery/antigravity-skills/`）に従い、工程Bとして残りの薄い詳細補足（C10〜C16の残り11件およびC04〜C08の特に薄い項目）と対応節の本文・図解・操作配置を縦断改訂してください。`check_lock.py`・`test_worker_harness.py`・`build_remix.py`・`check_openings.py --max-flagged 0`・`test_remix.py` で確認後に `rebuild/r8` へ保存し、私的試読HTMLと `HANDOFF.md` を更新してください。独立AI審査、`gh-pages`更新、`main`統合、第Ⅱ部・情報数学の制作、ロック変更は禁止です。
