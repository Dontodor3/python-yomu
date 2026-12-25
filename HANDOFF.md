# R8 第Ⅱ部 再発防止メカニズム整備完了＋現行B01〜B06赤点スコアカード記録済（2026-12-25）
正本 `rebuild/r8`（前コミット `dec5ff4`）。最優先方針：[part1-improvement-plan.md](docs/education/r8/recovery/part1-improvement-plan.md)。
4スキル正本：[docs/education/r8/recovery/antigravity-skills/](docs/education/r8/recovery/antigravity-skills/)。
**許可範囲（ロック不変）**：第Ⅰ部Python本編＋第Ⅱ部 `B01〜B06` のみ。
**禁止維持**：第Ⅱ部 `B07〜B14` 本文改訂（明示承認前）・独立情報数学・`main`統合・`gh-pages`更新・正式公開・独立AI審査。

## 1. 今回の実施内容（仕組みの整備・本文一括書き直しは未実施）
1. **第Ⅱ部の2層用語辞典＋初出リンク配線**
   - `part2-terms.json` 新設（動作確認用に既存762語と非重複の3語を2層形式で登録：`p2_git_conflict`, `p2_gitignore`, `p2_git_head` → 辞書総数765語）。
   - `build_comparison.py` / `build_remix.py`：`shared_cards(s, part2_bundle=...)` で第Ⅱ部用語を衝突チェック・`brief` / `detail` 別文面チェック付きで統合。
   - `remix_ui.js`：`renderB01LessonPage`・`renderB01SupplementPage` から `applyPageGlossaryLinks(page, main)` を呼ぶよう改修（第Ⅱ部本文・補足ページに20〜31語のクリック可能リンクが表示され、`.gitignore` 等で2層タブ切替が動作することを確認）。
   - **検証で見つけた軽微課題**：`clause`（文法の「節」）が本文の `前の節`・`この節` にも誤リンクされるため、次回 `B03` 改訂時に `applyPageGlossaryLinks` の除外条件で是正する。
2. **薄い第Ⅱ部章を機械的にFAILさせる監査ゲート新設**
   - `audit_part2_depth.py`（exit 1 で赤点検出）：各節の追加字数（通常`>=900字`・1節章`>=2,400字`）、固有SVG/操作/実行例、実コードブロック、比較表・誤解/反例、新2層用語（`>=6語/章`）、一次出典（`>=2件`）、4択演習（誤答理由`>=25字`・ボケ選択肢検出）、補足（`>=4テーマ`・各`>=750字`・合計`>=3,500字`）を `web-yomu Ch.1` 基準と併せて採点。
3. **3スキル基準更新**
   - `python-yomu-author` / `python-yomu-interactive` / `python-yomu-resume` を更新（第Ⅱ部対応・一次資料調査必須・1回1〜2節上限・`audit_part2_depth.py` 必須化）。
4. **回帰検査新設**：`test_part2_glossary.py`（本文・補足の用語リンク数、見出し漏れ0、`.gitignore` 2層タブ切替、`b03-glossary-modal.png` 保存）。

## 2. 現行 B01〜B06 監査スコアカード（`audit_part2_depth.py` 実測・**全章FAIL**）
| 章 | 判定 | 点 | サイズ | 節 | 追加字数 | SVG | 操作 | コード | 新語 | 出典 | 4択問 | 補足字数 | web比 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B01 | **FAIL** | 55 | 35,321B | 2 | 2,008 | 2 | 4 | 1 | 0 | 0 | 0/6 | 1,862 | 43.7% |
| B02 | **FAIL** | 41 | 30,808B | 4 | 2,128 | 2 | 5 | 0 | 0 | 0 | 0/6 | 1,385 | 22.7% |
| B03 | **FAIL** | 32 | 26,898B | 4 | 1,685 | 2 | 2 | 0 | 0 | 0 | 0/6 | 939 | 19.8% |
| B04 | **FAIL** | 12 | 21,015B | 6 | 842 | 1 | 1 | 0 | 0 | 0 | 0/6 | 747 | 11.0% |
| B05 | **FAIL** | 29 | 18,648B | 1 | 490 | 1 | 2 | 0 | 0 | 0 | 0/6 | 725 | 35.0% |
| B06 | **FAIL** | 20 | 18,105B | 3 | 480 | 1 | 2 | 0 | 0 | 0 | 0/6 | 821 | 16.7% |

※ 主な赤点：`B03-Q5` のボケ選択肢、`B04` の `plan`/`design-review` ほぼ空、`B02/B03/B06` の実コード不足、全章で4択・新語6語・出典2件・補足3,500字未達。

## 3. 完了状態の4区分（混同禁止）
1. **制作保存**：`rebuild/r8` に仕組み・検査・スキル更新を保存（コミットIDは直後の `git push` 出力参照）。
2. **ビルド**：`build_remix.py` 成功（`4,217,116` 文字、SHA256 `1378490d8aca2176cc4993426315392038025fd2e8551d5b493edeca656c6535`）。`audit_part2_depth.py` は想定どおり **exit 1（全6章FAIL）**。
3. **学習体験・検査**：
   - `test_part2_glossary.py`：合格（`B01 1.1`: 30、`B02 2.1`: 31、`B03 3.1`: 25、`B03 3.2`: 23、`B05 5.1`: 28、`B06 6.2`: 20、`SUP-B03`: 20リンク、`.gitignore` 2層タブ切替、`b03-glossary-modal.png` 目視済み）
   - `test_remix.py` / `test_part2_b01.py` / `test_part2_b02_b03.py` / `test_part2_b04_b06.py`：全合格
   - **未検証**：外部CDN（Pyodide 0.27.7）経由の実ブラウザ生Python実行確認、利用者試読、`B01〜B06` 本体の再制作。
4. **利用者に届く版**：
   - 私的試読HTML（仕組み反映済み）：会話アーティファクト内 `scratch/preview/index.html`（SHA256 `1378490d...`）。
   - `gh-pages`（`https://dontodor3.github.io/python-yomu/r8-part1/`）は**未更新（旧版のまま）**。

## 4. 次工程（推奨：`B03` をお手本水準で再制作）
- Pro Git（日本語公式）・Learn Git Branching・Software Carpentry を根拠に、`B03`（Git・GitHub）を **`audit_part2_depth.py --chapters B03` 赤点0件**・1〜2節ずつ分割して徹底再制作する。同時に `節(clause)` 誤リンクも修正する。
- **推奨思考レベル**：高（コマンド実況・コンフリクト解消ラボ・diff監査ラボ・新語2層辞典・補足3,500字以上を丁寧に設計するため）。
