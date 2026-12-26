---
name: python-yomu-author
description: >-
  Use when writing, revising, or auditing Part I or Part II textbook prose,
  chapter/page introductions, examples, 2-tier glossary entries, detailed
  supplements, FAQs, or exercises for Pythonを読む (R8). Enforces calm
  consistent tone, authoritative references, and balanced depth gates.
---

# Pythonを読む 教材執筆・教育設計スキル（第Ⅰ部・第Ⅱ部共通）

## 参照する正本（該当箇所のみ）
1. 編集判断・失敗台帳: `docs/education/r8/recovery/PYTHON_YOMU_EDITORIAL_GUIDE.md`
2. 制作方針: `docs/education/r8/recovery/part1-improvement-plan.md`
3. 現行状態・許可範囲: `HANDOFF.md` / `AGENTS.md`

## 文体・構成の統一基準（最重要）
- **口調**：第Ⅰ部と同じ落ち着いた丁寧な「です・ます」調に統一する。
  - 禁止：`〜なの？` / `〜いいの？` / `〜しよう` / `〜と思いますよね` / `新しい言葉①` / `道具①` / 過剰な `！` / 煽り表現（`怖くない`・`インチキ`・`泥沼`・`ドキッ` 等）。
- **たとえ話と具体例**：無理に毎節へ日常のたとえ（キッチン・レシピ・本棚・配達係・アルバム等）を入れない。基本は実際の仕組み・コード・画面・コマンドで素直に説明し、本当に理解を助ける場合だけ最小限使う。
- **未定義語・補足投げ・旧教材リンク禁止**：
  - 専門用語は初出で短く定義してから使う。必要な説明は本編に書き、「詳しくは補足へ」と投げない。
  - `旧教材` / `旧資料` / `3段構成` / `元のR7` などの制作側・旧版参照は画面に出さない。
- **用語統一**：Pythonの型の性質は `ミュータブル` / `イミュータブル` に統一（「可変長」「不変条件」は保護）。辞典定義は常体、本文・解説は敬体。
- **問題数のバランス**：機械的な「1ページ何問」で増減させない。重複・言い換えだけの問いを削り、別観点・境界条件・落とし穴・コード読解を残す。

## 第Ⅱ部の制作手順（1回＝1章目安）
1. **一次資料確認**（記憶で書かない）：Pro Git、PyPA、MIT Missing Semester、pytest公式、MDN、OWASP、SQLite公式 等を確認し、`unit.references` に **2件以上** 記録。
2. **設計を先に確定**：`pages`（まとまり構成）、節ごとの固有SVG、操作ラボ、実コマンド例、追加する2層用語（`part2-terms.json`）、独立補足4テーマ（**必ず各テーマに `sids` 配列を付与**）を決める。
3. **一体制作の下限ブレーキ**（水増し禁止・薄さ防止のみ）：
   - 各節：本文・例・解説 `>= 900字`（1節章は `>= 2,400字`）。ツール章は実コマンドと出力例を含める。
   - 図・操作：全節にSVG・操作ラボ・実Python実行例のいずれか（章全体SVG `>= ceil(節数×0.75)`、操作+実行 `>= 2`）。
   - 2層用語：既存辞書（現在836語）と重複しない新専門語を `>= 6語/章` 登録し、各節で3語以上リンク表示。
   - 演習：章末 `>= 6問`（4択・誤答理由 `>= 25字`・復習往復リンク）。任意問題は初期折りたたみ。
   - 補足：`>= 4テーマ`・各 `>= 750字`・合計 `>= 3,500字`・表/図/コード `>= 2個`。補足単体で完結する読み物にする。
4. **機械検査**：`r8_verify.py --mode part2 --chapters <章ID> [--strict-tone]` で赤点0件にする（第Ⅰ部編集時は `--mode part1`）。
   - 独立AI審査は禁止。著者点検・機械検査・実画面目視のみ。
