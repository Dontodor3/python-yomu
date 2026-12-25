# R8 第Ⅱ部 B03前半（3.1・3.2）お手本水準再制作済（2026-12-25）
正本 `rebuild/r8`（前コミット `390dc09`）。最優先方針：[part1-improvement-plan.md](docs/education/r8/recovery/part1-improvement-plan.md)。
4スキル正本：[docs/education/r8/recovery/antigravity-skills/](docs/education/r8/recovery/antigravity-skills/)。
**許可範囲（ロック不変）**：第Ⅰ部Python本編＋第Ⅱ部 `B01〜B06` のみ。
**禁止維持**：第Ⅱ部 `B07〜B14` 本文改訂（明示承認前）・独立情報数学・`main`統合・`gh-pages`更新・正式公開・独立AI審査。

## 1. 今回の実施内容（`B03` 前半：`3.1 git-basics` / `3.2 git-branch` 徹底再制作）
- **一次資料確認・記録**（`part2-b03.json` `references` 4件）：Pro Git 日本語版 v2（第2章・第3章）、Learn Git Branching 日本語版、Software Carpentry `git-novice`。
- **2層用語辞典拡充**（`part2-terms.json` 計12語・辞書総数774語）：`p2_git_clone`, `p2_git_pull`, `p2_git_rebase`, `p2_git_stash`, `p2_git_switch`, `p2_git_reset`, `p2_git_fast_forward`, `p2_git_untracked`, `p2_git_snapshot` を追加（既登録の `p2_git_conflict`, `p2_gitignore`, `p2_git_head` と計12語）。
- **誤リンク修正**（`remix_ui.js`）：`applyPageGlossaryLinks` で `clause`（文法の「節」）が本文の `前の節`・`この節` 等（および第Ⅱ部全般）に誤リンクされる問題を修正。
- **`3.1 git-basics`**：Windows PowerShell / macOS・Linux の見た目差、ステップ0〜4の実コマンド実況（実出力付き）、独自SVG2図（4領域フロー＋Pro Git 4状態ライフサイクル）、迷いやすい操作比較表5行、初心者の4エラーと復旧手順、**4領域コマンド実行＆秘密情報ガード体験ラボ**（コマンド手入力対応・2課題ミッション・`.env` 除外体験）。
- **`3.2 git-branch`**：ブランチと `HEAD` ポインタの解説、独自SVG2図（Fast-forward vs 3-wayマージ比較＋コンフリクトマーカー構造）、`git switch` からのコンフリクト解消4手順、統合3方式比較表、安全なやり直しコマンド6種早見表（AI提案監査基準）、**ライブSVGコミットグラフ＆コンフリクト解消体験ラボ**（早送り・3-way衝突・印消し忘れ `SyntaxError` 体験・`merge --abort`・`stash`・`revert`）。

## 2. `B03` 途中スコアカード（`audit_part2_depth.py --chapters B03`）
| 項目 | 改修前 | 今回（3.1・3.2のみ） | 目標基準 |
|---|---:|---:|---:|
| 総合スコア | 32点 (FAIL) | **70点** (後半待ち) | 100点近傍 (PASS) |
| ファイルサイズ | 26,898 B | **53,793 B** | — |
| 追加字数（章合計） | 1,685 字 | **7,506 字（約4.5倍）** | 各節 >= 900字 |
| 独自SVG | 2 | **4** (3.1×2, 3.2×2) | >= 3（**達成**） |
| 実コード実況ブロック | 0 | **10** | >= 2（**達成**） |
| 新2層用語 | 0 | **12** | >= 6（**達成**） |
| 一次出典 | 0 | **4** | >= 2（**達成**） |
| 4択演習 | 0/6 | 0/6（次回後半で制作） | 6/6 |
| 補足文字数 | 939 字 | 939 字（次回後半で制作） | >= 3,500字 |

※ `3.1 git-basics`・`3.2 git-branch` の**個別赤点は0件**。残る赤点11件はすべて次回予定の後半（`3.3 env-check`・`3.4 review-diff`・章末4択6問・`B03-Q5` ボケ選択肢削除・補足3,500字以上）です。

## 3. 完了状態の4区分（混同禁止）
1. **制作保存**：`rebuild/r8` に保存（コミットIDは直後の `git push` 出力参照）。
2. **ビルド**：`build_remix.py` 成功（`4,269,026` 文字、SHA256 `e16e4b0f76107d4d0fa7f2523159abeb4377e87f97909cdf9332b5fed5f210e1`）。第Ⅱ部2層用語12語マージ・全アンカー・SVGエスケープ検証合格。
3. **学習体験・検査**：
   - `test_part2_glossary.py`：合格（`B03 3.1`: 39リンク、`B03 3.2`: 36リンク、`SUP-B03`: 20リンク、`節(clause)` 誤リンク解消済み）
   - `test_part2_b02_b03.py`：合格（両ラボの実コマンド/ミッション達成/コンフリクト `SyntaxError`/解消 `MC` コミット、PC 1280px・スマホ 393px はみ出しゼロ）
   - `test_remix.py`：合格（第Ⅰ部非退行）
   - 目視確認：`b03-1280-basics-svg.png`, `b03-1280-stage-lab.png`, `b03-1280-branch-conflict.png`, `b03-393-basics.png`, `b03-393-branch.png` 確認済み。
   - **未検証**：外部CDN（Pyodide 0.27.7）経由の実ブラウザ生Python実行、利用者試読、`B03` 後半（`3.3`・`3.4`・4択・補足）。
4. **利用者に届く版**：
   - 私的試読HTML（最新版）：会話アーティファクト内 `scratch/preview/index.html`（SHA256 `e16e4b0f...`）。
   - `gh-pages`（`https://dontodor3.github.io/python-yomu/r8-part1/`）は**未更新（旧版のまま）**。

## 4. 次工程（`B03` 後半：完成させて赤点0件にする）
- **`3.3 env-check`・`3.4 review-diff`** の徹底本文・固有SVG各1〜2図・**差分監査＆診断ラボ**＋**章末4択6問（`B03-Q5` ボケ選択肢削除・現実的誤答と25字超固有理由）**＋**独立補足4テーマ合計3,500〜4,500字超** を制作し、`audit_part2_depth.py --chapters B03` を **exit 0（赤点0件）** にする。
- **推奨思考レベル**：高（差分の実践監査ラボ・現実的4択問題・3,500字以上の独立補足を一貫品質で仕上げるため）。
