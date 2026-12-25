# R8 第Ⅱ部 B01・B02・B03（基盤3章すべて100点PASS）完成／案B運用（2026-12-25）
正本 `rebuild/r8`（前コミット `42c8779`）。最優先方針：[part1-improvement-plan.md](docs/education/r8/recovery/part1-improvement-plan.md)。
4スキル正本：[docs/education/r8/recovery/antigravity-skills/](docs/education/r8/recovery/antigravity-skills/)。
**運用ペース**：**案B（1回＝1章まるごと、`audit_part2_depth.py` 赤点0件必須）**。
**許可範囲（ロック不変）**：第Ⅰ部Python本編＋第Ⅱ部 `B01〜B06` のみ。
**禁止維持**：第Ⅱ部 `B07〜B14` 本文改訂（明示承認前）・独立情報数学・`main`統合・`gh-pages`更新・正式公開・独立AI審査。

## 1. 今回の実施内容（`B01` 完成 → `PASS 100点`）
- **一次資料確認・記録**（`part2-b01.json` `references` 3件）：Python公式 `pathlib`、`os`/UTF-8モード、Operating Systems: Three Easy Pieces (OSTEP)。
- **2層用語辞典拡充**（`part2-terms.json` 新8語追加 → 計**29語**・辞書総数**791語**）：`p2_virtual_memory`, `p2_kernel`, `p2_filesystem`, `p2_pathlib`, `p2_line_ending`, `p2_path_traversal`, `p2_permission`, `p2_process_id`。
- **`1.1 computer-system`**：独自SVG2図（ストレージ/RAM/OSカーネル分離図＋RAM揮発 vs SSD永続比較図）、PRIMM実行例（`write_text` との対比）、4概念比較表、誤解/反例、**実践ラボ `process-sim`**（PID 1042/2088・`data.txt` 永続化・再起動比較）。
- **`1.2 paths`**：独自SVG2図（`cwd` と相対パス解決図＋`open()` 依存 vs `Path(__file__).resolve().parent` 比較図）、`pathlib.Path`＋`is_relative_to()` 実コード、Windows/Mac比較表5行、3事故と対処、**実践ラボ `path-sim`**（`cwd` vs `__file__` 切替＆`../../secret.txt` パストラバーサル警告体験）。
- **`B01-check`**：現実的4択6問（ボケ選択肢ゼロ・全誤答固有解説・回答保持付き復習往復確認済み）。
- **`SUP-B01`（独立補足4テーマ・3,669字）**：`memory-hierarchy`（スラッシング含む）, `process-isolation`（一時ファイル→`replace()`・`'x'`モード）, `os-paths-encoding`（cp932/UTF-8・CRLF/LF・ロック）, `ai-path-audit`（5関所SVG・`is_relative_to()`・境界テスト表）。

## 2. 第Ⅱ部 B01〜B06 進捗スコアカード（`audit_part2_depth.py` 実測）
| 章 | 判定 | 点 | サイズ | 節 | 追加字数 | SVG | 操作 | コード | 新語 | 出典 | 4択問 | 補足字数 | web比 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| **B01** | **PASS** | **100** | **51,871B** | **2** | **3,302** | **4**（+補足1） | **4** | **2** | **8** | **3** | **6/6** | **3,669** | **64.2%** |
| **B02** | **PASS** | **100** | **68,569B** | **4** | **6,331** | **6**（+補足1） | **7** | **5** | **9** | **3** | **6/6** | **3,954** | **50.5%** |
| **B03** | **PASS** | **100** | **80,820B** | **4** | **9,407** | **6**（+補足1） | **4** | **14** | **12** | **4** | **6/6** | **4,360** | **59.5%** |
| B04 | FAIL（未引き上げ） | 12 | 21,015B | 6 | 842 | 1 | 1 | 0 | 0 | 0 | 0/6 | 747 | 11.0% |
| B05 | FAIL（未引き上げ） | 29 | 18,648B | 1 | 490 | 1 | 2 | 0 | 0 | 0 | 0/6 | 725 | 35.0% |
| B06 | FAIL（未引き上げ） | 20 | 18,105B | 3 | 480 | 1 | 2 | 0 | 0 | 0 | 0/6 | 821 | 16.7% |

## 3. 完了状態の4区分（混同禁止）
1. **制作保存**：`rebuild/r8` に保存（コミットIDは直後の `git push` 出力参照）。
2. **ビルド**：`build_remix.py` 成功（`4,370,169` 文字、SHA256 `2315d5f4c923be94388026504de6780108a427560ebf1ad9dc35030766b74d8c`）。`audit_part2_depth.py --chapters B01 B02 B03` **3章すべて PASS 100点（exit 0）**。
3. **学習体験・検査**：
   - `test_part2_glossary.py`：合格（`B01 1.1`: 39リンク、`B02`・`B03` 非退行）
   - `test_part2_b01.py` / `test_part2_b02_b03.py`：合格（`B01`・`B02`・`B03` 全ラボ、4択6問×3章、復習往復、PC 1280px・スマホ 393px 横はみ出しゼロ、補足目次 `position: static`）
   - `test_remix.py`：合格（第Ⅰ部16章70ページ・129ID・658問非退行）
   - 目視確認：`b01-1280-lesson.png`, `b01-1280-check.png`, `b01-1280-supp.png`, `b01-393-paths.png`, `b01-393-supp.png` 確認済み。
   - **未検証**：外部CDN（Pyodide 0.27.7）経由の実ブラウザ生Python実行、利用者ご自身による試読。
4. **利用者に届く版**：
   - 私的試読HTML（最新版）：会話アーティファクト内 `scratch/preview/index.html`（SHA256 `2315d5f4...`）。
   - `gh-pages`（`https://dontodor3.github.io/python-yomu/r8-part1/`）は**未更新（旧版のまま）**。

## 4. 次工程（案B：残り3章 `B05` → `B06` → `B04`）
- 次は **`B05`（ソフトウェア構造と保守：1節集中深掘り章）を1回で `PASS 100点` へ引き上げる**（変更容易性・凝集度/結合度・技術的負債・安全リファクタリング手順の実コード＋ライブ比較ラボ＋新2層用語6語以上＋4択6問＋補足3,500字超）。
- **推奨思考レベル**：高（1節深掘り `>=2,400字`＋新2層用語＋4択6問＋補足3,500字超を1回で100点に仕上げるため）。
