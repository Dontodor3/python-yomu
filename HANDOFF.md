# R8 第Ⅱ部 B03（Git・GitHub）お手本章 完成・audit 100点 PASS（2026-12-25）
正本 `rebuild/r8`（前コミット `b39c052`）。最優先方針：[part1-improvement-plan.md](docs/education/r8/recovery/part1-improvement-plan.md)。
4スキル正本：[docs/education/r8/recovery/antigravity-skills/](docs/education/r8/recovery/antigravity-skills/)。
**許可範囲（ロック不変）**：第Ⅰ部Python本編＋第Ⅱ部 `B01〜B06` のみ。
**禁止維持**：第Ⅱ部 `B07〜B14` 本文改訂（明示承認前）・独立情報数学・`main`統合・`gh-pages`更新・正式公開・独立AI審査。

## 1. 今回の実施内容（`B03` 完成：`3.3`・`3.4`・4択6問・補足4,360字）
- **`3.3 env-check`（環境と履歴の診断）**：独自SVG（4段階トラブル切り分けフロー）、Windows/Mac健康診断コマンド集（実出力付き）、症状別早見表5行、**実践ラボ `env-diag-sim`（3事例の読み取り専用コマンド証拠収集＋原因選択）**。
- **`3.4 review-diff`（差分の読み解き・AI変更の監査）**：独自SVG（統一差分の解剖図：`---`/`+++`/`@@`/`-`/`+`/文脈行）、`git diff` 4種比較表、AI変更4つの罠、**実践ラボ `diff-audit-sim`（色分け統一差分3件の採用/差し戻し判定）**。
- **`B03-check`（章末演習・現実的4択6問）**：ボケ選択肢完全削除（`B03-Q5`含む全6問を4択化）、全誤答に具体的な誤解と固有解説（25字超）、回答保持付き復習往復確認済み。
- **`SUP-B03`（独立詳細補足4テーマ・合計4,360字）**：`git-four-areas`（`git status -s` `MM`/`??` 実例）、`safe-undo`（`restore`/`stash`/`revert`/`reset`/`reflog` 救出手順）、`gitignore-secrets`（定番パターン・`check-ignore`・push済キー再発行）、`diff-review`（`@@` ヘッダSVG・PRレビュー手順表）。

## 2. `B03` 完成スコアカード（`audit_part2_depth.py --chapters B03` → **exit 0**）
| 章 | 判定 | 点 | サイズ | 節 | 追加字数 | SVG | 操作 | コード | 新語 | 出典 | 4択問 | 補足字数 | web比 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| B03（改修前） | FAIL | 32 | 26,898B | 4 | 1,685 | 2 | 2 | 0 | 0 | 0 | 0/6 | 939 | 19.8% |
| **B03（今回）** | **PASS** | **100** | **80,820B** | **4** | **9,407** | **6**（+補足1） | **4** | **14** | **12** | **4** | **6/6** | **4,360** | **59.5%** |

※ 残り5章（`B01`・`B02`・`B04`・`B05`・`B06`）は未引き上げのため FAIL のまま（次工程で1章ずつ `B03` 水準へ引き上げる）。

## 3. 完了状態の4区分（混同禁止）
1. **制作保存**：`rebuild/r8` に保存（コミットIDは直後の `git push` 出力参照）。
2. **ビルド**：`build_remix.py` 成功（`4,297,823` 文字、SHA256 `0fb24ffd9cd45ecd92078a617194a6220390308a6102e21411550e4e726c7f40`）。`audit_part2_depth.py --chapters B03` **PASS 100点（exit 0）**。
3. **学習体験・検査**：
   - `test_part2_glossary.py`：合格（`B03 3.1`: 39、`3.2`: 36、`SUP-B03`: 45リンク、`.gitignore` 2層タブ切替確認、`節(clause)` 誤リンク解消済み）
   - `test_part2_b02_b03.py`：合格（4実践ラボ全動作、4択6問・`B03-Q5` 復習往復、PC 1280px・スマホ 393px 横はみ出しゼロ、`nav.r8-detail-toc` `position: static`）
   - `test_remix.py`：合格（第Ⅰ部16章70ページ・129ID・658問非退行）
   - 目視確認：`b03-1280-diag-lab.png`, `b03-1280-diff-lab.png`, `b03-1280-check.png`, `b03-1280-supp.png`, `b03-393-diag.png`, `b03-393-diff.png` 確認済み。
   - **未検証**：外部CDN（Pyodide 0.27.7）経由の実ブラウザ生Python実行、利用者ご自身による試読。
4. **利用者に届く版**：
   - 私的試読HTML（最新版）：会話アーティファクト内 `scratch/preview/index.html`（SHA256 `0fb24ffd...`）。
   - `gh-pages`（`https://dontodor3.github.io/python-yomu/r8-part1/`）は**未更新（旧版のまま）**。

## 4. 次工程（推奨：`B02` 端末・仮想環境・パッケージを `B03` 水準へ引き上げ）
- 現在のスコア：B01(55) / **B02(41)** / **B03(100 PASS)** / B04(12) / B05(29) / B06(20)。
- 次は MIT Missing Semester・PyPA 公式に基づき **`B02` 前半（`2.1 terminal`・`2.2 env`＋新2層用語＋実践ラボ強化）** → 後半（`2.3 packages`・`2.4 install`・4択6問・補足3,500字超）の2回で `PASS 100点` へ引き上げる。
- **推奨思考レベル**：高（OS差・PATH・仮想環境の実コマンド実況と操作ラボ、2層用語辞典を丁寧に設計するため）。
