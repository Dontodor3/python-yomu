# R8 引き継ぎ資料（現在地・クラウド Remote Agents 移行手順含む・2026-12-25）
正本ブランチ：`rebuild/r8`（直近プッシュ済みコミット `d25c8cc`）。
最優先方針：[part1-improvement-plan.md](docs/education/r8/recovery/part1-improvement-plan.md) ／ 4スキル正本：[docs/education/r8/recovery/antigravity-skills/](docs/education/r8/recovery/antigravity-skills/)。
**運用ペース**：**案B（通常1回＝1章まるごと、`audit_part2_depth.py` 赤点0件必須）**。
**許可範囲（ロック不変）**：第Ⅰ部Python本編＋第Ⅱ部 `B01〜B06` のみ。
**禁止維持**：第Ⅱ部 `B07〜B14` 本文改訂（明示承認前）・独立情報数学・`main` 統合・`gh-pages` 更新・正式公開・独立AI審査。

---

## 1. 現在の進捗（第Ⅰ部 完成維持 ／ 第Ⅱ部 B01・B02・B03・B05 が100点PASS）
- **第Ⅰ部（16章・70ページ・129節・658問）**：構築・非退行テスト通過済み。
- **第Ⅱ部 許可6章（`B01〜B06`）の最新スコアカード（`audit_part2_depth.py` 実測）**：

| 章 | 判定 | 点 | サイズ | 節 | 追加字数 | SVG | 操作 | コード | 新語 | 出典 | 4択問 | 補足字数 | web比 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| **B01** | **PASS** | **100** | **51,871B** | **2** | **3,302** | **4**（+補足1） | **4** | **2** | **8** | **3** | **6/6** | **3,669** | **64.2%** |
| **B02** | **PASS** | **100** | **68,569B** | **4** | **6,331** | **6**（+補足1） | **7** | **5** | **9** | **3** | **6/6** | **3,954** | **50.5%** |
| **B03** | **PASS** | **100** | **80,820B** | **4** | **9,407** | **6**（+補足1） | **4** | **14** | **12** | **4** | **6/6** | **4,360** | **59.5%** |
| B04 | FAIL（残作業） | 12 | 21,015B | 6 | 842 | 1 | 1 | 0 | 0 | 0 | 0/6 | 747 | 11.0% |
| **B05** | **PASS** | **100** | **50,167B** | **1** | **3,534** | **2**（+補足1） | **3** | **4** | **9** | **5** | **6/6** | **4,648** | **94.2%** |
| B06 | FAIL（残作業） | 20 | 18,105B | 3 | 480 | 1 | 2 | 0 | 0 | 0 | 0/6 | 821 | 16.7% |

- **辞書総数**：**800語**（固定R7 762語 ＋ 第Ⅱ部新規2層登録 **38語**）。

---

## 2. 重要な設計判断・残作業・既知課題
- **品質判断基準**：第Ⅱ部の各章は「一次資料確認（`unit.references >= 2`）→ 独自SVG・操作ラボ・実コマンド比較 → 新2層用語6語以上 → 現実的4択6問（ボケ選択肢禁止）→ 独立補足4テーマ 3,500字超 → `audit_part2_depth.py` 赤点0件」で完成判定する。
- **残作業（許可範囲 `B01〜B06` の完了まで）**：
  1. **`B06`（テスト・デバッグ・品質：3節＋pytest実コマンド）** の100点引き上げ
  2. **`B04`（要求・仕様・設計判断：6節）** の100点引き上げ
  3. **`SUP-B05` 軽微修正**：PEP 8 英語引用 `(A Foolish Consistency is the Hobgoblin of Little Minds)` 内の英単語 `is` がPythonの `is` 演算子に自動リンクされる点を次回ビルド時に修正
  4. **未実施確認**：外部CDN（Pyodide 0.27.7）経由の実ブラウザ生Python実行、利用者ご自身による試読（`B05`・今後の章）
- **進行方針に関する補足**：利用者より「次は2章まとめて（`B06`＋`B04`）やりたい」との希望あり。`AGENTS.md` の上限「案B（1回＝1章）」を維持して順に進めるか、次回指示で明示的に特例解除（`B06` 完成後に連続して `B04` 制作・思考レベル「高」）するかを再開時の最初の指示で確定する。

---

## 3. Antigravity Remote Agents（クラウド環境）での再現・作業再開手順
ローカルPC（Windows）とクラウド環境（Linux サンドボックス）では次の違いがあるため、クラウド起動時は必ず確認する。

### A. ローカル環境固有の設定とクラウドでの再現方法
1. **リポジトリと対象ブランチ**：GitHub `Dontodor3/python-yomu` の **`rebuild/r8`** をアタッチして開く（`main`・`gh-pages` には触らない）。
2. **Git履歴（浅いクローン／単一ブランチ対策）**：
   - `check_lock.py` は凍結基準コミット `b979de39bee7a3f4ac1e85701dacf6288e5c549b` との差分を見る。
   - `build_remix.py` / `build_comparison.py` は固定R7基準 **`cbfe88b3b37b0dec5281a5292a8288455d9d1ab6`**（別ブランチ `origin/archive/r8-r7-preview-source-00e94a2` 上）から `git worktree` を作る。
   - `.agents/environment.json` に初回自動セットアップ（`git fetch --unshallow`・`archive/r8-r7-preview-source-00e94a2` 取得・`playwright`+Chromium 導入・`setup_local_skills.py` 登録）を設定済み。手動で実行する場合のみ次を使う：
     ```bash
     git fetch --unshallow 2>/dev/null || true
     git fetch origin archive/r8-r7-preview-source-00e94a2
     ```
     （※ `build_remix.py` / `build_comparison.py` 側にも `cbfe88b` 未取得時の自動 `fetch` を組み込み済み。）
3. **4スキルの有効化**（Windows では `~\.gemini\config\skills.json` がローカル登録していたため、クラウド側で再登録が必要）：
   ```bash
   python docs/education/r8/recovery/antigravity-skills/setup_local_skills.py
   ```
   - `AGENTS.md` はルートにあるためクラウドでも自動読込される。
4. **ブラウザ検査用依存の導入（Chromium + Playwright）**：
   - ビルド（`build_remix.py`）・深さ監査（`audit_part2_depth.py`）・ロック検査（`check_lock.py`）は Python 標準ライブラリのみで動作する。
   - 実ブラウザテスト（`test_remix.py`, `test_part2_*.py`）を実行するには次を導入する：
     ```bash
     pip install -r requirements-test.txt
     python -m playwright install --with-deps chromium
     ```
5. **出力先と不要ファイルの誤コミット防止**：
   - ローカルの `scratch/preview/index.html` や姉妹リポジトリ `web-yomu` はクラウドに存在しない（`python-yomu` のビルド・検査は自己完結しており `web-yomu` への直接参照は不要）。
   - クラウドでのビルド先・スクショ出力先は **`/tmp/r8-build`**（リポジトリ外）を指定し、作業ツリーに `debug.log` や `*.png`、一時HTMLを残さない。

### B. クラウドでの一連の検証コマンド（すべてLinux上で逐次または一括実行可）
```bash
python docs/education/r8/recovery/check_lock.py
python docs/education/r8/recovery/build_remix.py /tmp/r8-build
python docs/education/r8/recovery/audit_part2_depth.py /tmp/r8-build/python-yomu-remix.html --chapters B01 B02 B03 B05
python docs/education/r8/recovery/check_openings.py --max-flagged 0 /tmp/r8-build/python-yomu-remix.html
python docs/education/r8/recovery/test_part2_glossary.py /tmp/r8-build
python docs/education/r8/recovery/test_part2_b04_b06.py /tmp/r8-build
python docs/education/r8/recovery/test_remix.py /tmp/r8-build
```

---

## 4. 完了状態の4区分（`d25c8cc` 時点）
1. **制作保存**：`rebuild/r8` コミット `d25c8cc`（現在のローカル準備差分は送信前確認待ち）。
2. **ビルド**：`remix-v17`（`4,403,738` 文字、SHA256 `16ba3ea493792a5761f56650bb692cfe48b9bb8c2ad5765702f31f1998d90c1f`）。`B01`・`B02`・`B03`・`B05` すべて `PASS 100`。
3. **学習体験・検査**：`check_lock.py`, `check_openings.py`, `test_part2_glossary.py`, `test_part2_b04_b06.py`, `test_remix.py` 合格、`B05` 実画面目視済み。外部CDN Pyodide実実行・人間試読は未実施。
4. **利用者に届く版**：ローカル私的試読HTML `scratch/preview/index.html`（SHA256 `16ba3ea4...`）。`gh-pages`（`https://dontodor3.github.io/python-yomu/r8-part1/`）は**未更新**。
