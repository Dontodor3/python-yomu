# R8 引き継ぎ資料（第Ⅱ部 第1章・第2章 口調・不要なたとえ整理完了・2026-12-26）
正本ブランチ：`rebuild/r8` ／ 確認用ページ：**https://dontodor3.github.io/python-yomu/**（まとまった区切りのみ自動更新）。

## 必ず守る方針（要点のみ・詳細は `AGENTS.md` と4スキル正本）
1. **文体**：第Ⅰ部と同じ落ち着いた丁寧な「です・ます」調（話し言葉・煽り・無理なたとえの連発禁止）。
2. **バランス**：問題数・分量は機械的な一律数値ではなく中身で判断する。確認用ページは「まとまった1章・区切り完了時」だけ自動更新し、細かい調整時は省略（必要時は即更新）。
3. **禁止・保護**：`B09〜B14` 本文・独立情報数学・`main` 統合・`.agents/skills/` 直接変更・独立AI審査・巨大ファイル全文読込（`MIGRATION.json` / `ROUTE-DESIGN.json` / `PROGRESS.json` / ビルドHTML全文）を禁止。
4. **省消費検証**：`python3 docs/education/r8/recovery/r8_verify.py --mode <docs|part1|part2|full>` を使う。

---

## 1. 今回の完了内容（第Ⅱ部 第1章 B01・第2章 B02 口調・不要なたとえ整理）
- **第1章（`B01`）**：`tone_hits 86 → 0`（`tone=clean`）。`partIntroHtml`・`chapterIntroHtml`・本文・SVGラベル・補足・問題解説から「本棚・作業机・キッチン・レシピ本・料理人・厨房長・道具箱」「新しい言葉①」「と思いますよね」「！」等を除去し、ストレージ／メモリ／プロセス／OS／Python処理系の仕組みをそのまま丁寧に説明する文体へ統一。
- **第2章（`B02`）**：`tone_hits 73 → 0`（`tone=clean`）。`pages[0].pageIntro`・`chapterIntroHtml`・本文・2.2.1比較表（「日常のたとえ」列→「主な用途」列）・補足・問題解説から「〜なの？」「〜いいの？」「新しい言葉①」「道具箱」「配達」「キッチン」「！」等を除去し、落ち着いた「です・ます」調へ統一。
- **検査強化**：[audit_consistency.py](docs/education/r8/recovery/audit_consistency.py) の走査対象に `partIntroHtml` と `pages[].pageIntro` を追加（今回の目視で見つけた漏れを再発防止）。

### 前回までに完了済み（`abafde0`）
- Rules/Skills最適化（4スキル登録・矛盾解消・`-23%` スリム化・`r8_verify.py`/`audit_consistency.py` 追加）、第Ⅰ部 任意問題バランス選定（必須166＋任意270問）、C09/C14増量図解13点、`ミュータブル`/`イミュータブル` 統一、第Ⅰ部補足67項目拡充、第Ⅱ部 `B03`・`B04` まとまり構成化（**口調・たとえ整理は未着手**）。

---

## 2. 最新の4区分ステータス
1. **制作保存**：`rebuild/r8`（`part2-b01.json` / `part2-b02.json` / `audit_consistency.py` / `HANDOFF.md` をコミット・プッシュ。正確なコミットIDは終了報告と `git log -1` を参照）。
2. **ビルド**：`/tmp/r8-build/python-yomu-remix.html`（`4,884,980` 文字 / `7,785,890` バイト、SHA256 `71f33309d87391339328ced01abcf1f451bd23303d742cddd2a8246d622f8a6e`）。
   - `r8_verify.py --mode part2 --chapters B01 B02 --strict-tone`：**全工程 PASS**（`B01`: 100点・13,559字+補足4,926字、`B02`: 100点・21,749字+補足4,246字、辞書836語）。
3. **学習体験・検査**：
   - 実施済み：`check_lock` PASS、`audit_consistency` PASS（`B01`/`B02` とも `tone=clean`）、`audit_part2_depth` PASS 100、`test_part2_glossary` PASS、`test_remix` PASS（PC 1280px・スマホ393px）、変更3ページ（`1.1` / `2.1` / `2.2`）のスクショ目視確認（`b01-calm-v2` / `b02-p1-calm-v2` / `b02-p2-calm-v2`）。
   - 未実施：外部CDN（Pyodide）経由の実ブラウザPython実行、利用者ご自身による試読確認。
   - **次の候補**：第Ⅱ部 第3章・第4章（`B03=43` / `B04=16`）の口調・不要なたとえ整理。
4. **利用者に届く版**：**https://dontodor3.github.io/python-yomu/**（`gh-pages` コミット **`5d47eab`** へ自動更新済み）。`main` は未更新。

---

## 3. 推奨思考レベルと続行指示全文
- **推奨思考レベル**：`B03`・`B04` の口調・不要なたとえ整理なら **中**。
- **状況別A（第1〜2章の口調がOKで、次は第3〜4章も同じ調子へ整えたいとき）**：
  > 第1〜2章と同じ基準で、第Ⅱ部 第3章（`B03`）と第4章（`B04`）の不自然な話し言葉と不要なたとえ（アルバム・仮置きトレイ・付箋・しおり・新しい言葉①など）を取り除き、落ち着いた「です・ます」調へ整えてください。`r8_verify.py --mode part2 --chapters B03 B04 --strict-tone` と目視確認を通し、確認用ページ更新・`rebuild/r8` 保存まで行ってください。
- **状況別B（第1〜2章を読んでさらに直したい所があるとき）**：
  > 確認用ページ（https://dontodor3.github.io/python-yomu/）の第1〜2章を読んで気になった次の点を直してください：［ここに記入］。直したら `r8_verify.py --mode part2 --chapters B01 B02` と目視確認を通し、必要に応じて確認用ページ更新・`rebuild/r8` 保存まで行ってください。

