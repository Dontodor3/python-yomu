---
name: python-yomu-author
description: >-
  Use when writing, revising, or auditing Part I or Part II textbook prose,
  chapter/page introductions, examples, 2-tier glossary entries, detailed
  supplements, FAQs, or exercises for Pythonを読む (R8). Enforces vertical
  learning-unit editing, authoritative reference lookup, and hard depth gates.
---

# Pythonを読む 教材執筆・教育設計スキル（第Ⅰ部・第Ⅱ部共通）

## 参照する正本（全文再読せず該当箇所のみ）
1. 最優先方針: `docs/education/r8/recovery/part1-improvement-plan.md`
2. 編集判断基準・過去の失敗台帳: `docs/education/r8/recovery/PYTHON_YOMU_EDITORIAL_GUIDE.md`
3. 現行状態と許可範囲: `HANDOFF.md` / `AGENTS.md`

## 制作単位と上限（詰め込みによる劣化の禁止）
- **1回の会話に複数章を詰め込まない**（特に第Ⅱ部は最大でも **1〜2節** または **小規模1章**）。
- 本文・図・操作・実コマンド/実Python・用語・補足・演習を別工程にせず、1つの学習課題ごとに一体で制作する:
  `一次資料確認 -> 読む前提・目的・前節との接続 -> 日常のたとえ -> 内部モデル/SVG -> 実コマンド/コード実況（出力・OS差） -> 操作ラボ/シミュレータ -> 比較表・誤解/反例 -> 2層用語 -> 4択実践演習 -> 独立した詳細補足`

## 第Ⅱ部で必須の4ステップ手順
1. **一次資料を先に調べる**（記憶で書かない）:
   - Git: Pro Git（日本語公式）、Learn Git Branching、Software Carpentry
   - シェル / venv / pip: MIT Missing Semester、Python Packaging User Guide (PyPA)
   - テスト / pytest: pytest公式、MIT Missing Semester (Debugging)
   - 以降の章: MDN Web Docs、OWASP、SQLite公式、GitHub Docs 等
   - 参照したURL・役割を `unit.references` に **2件以上** 記録する。
2. **設計書を先に確定する**: 節ごとの固有SVG、操作ラボ、実コマンド例、追加する2層用語（`part2-terms.json`）、補足の4テーマ構成を決める。
3. **厚く書き切る（下限ブレーキ）**:
   - **各節**: 追加本文・例・解説 **`>= 900字`**（1節集中章は `>= 2,400字`）、`100字台の橋渡し` や `afterHtml: ""` 禁止。ツール章は実コマンドと実出力（`<pre><code>`）を必ず含める。
   - **図・操作**: 全節に固有SVG・操作ラボ・実Python実行例のいずれか必須（章全体でSVG `>= ceil(節数×0.75)`、操作+実行 `>= 2`）。
   - **2層用語辞典**: 既存762語と重複しない新専門語を `part2-terms.json` に **`>= 6語/章`** 登録（`brief` 簡潔カードと `definition`/`details` 厳密定義は必ず別文面）。`applyPageGlossaryLinks()` により各節に **初出リンク3語以上** を実表示する。新用語追加前にビルド済みHTML内の既存辞典キーを先に照合し、重複登録と日本語日常語（「節」等）への誤リンクを実ブラウザで確認する。
   - **演習**: 章末 **`>= 6問`**、すべて **4択**。あからさまなボケ選択肢を禁止し、初心者が実際にやりがちな誤解を誤答に置いて、誤答ごとに **`>= 25字`** の固有理由と復習往復リンクを付ける。
   - **詳細補足**: **`>= 4テーマ`**、各テーマ **`>= 750字`**、章合計 **`>= 3,500字`**（`web-yomu` 基準）、表・図・コード例を `>= 2個` 含める。
4. **機械監査で赤点ゼロにする**:
   - `python docs/education/r8/recovery/audit_part2_depth.py <built_html> --chapters <章ID>`
   - **赤点が1件でもあれば完了報告禁止**。報告には必ずスコアカード実数値を添付する。

## 必須品質チェック（第Ⅰ部・第Ⅱ部共通）
- **冒頭・導入の自然さ**: いきなり「ある店では」「在庫リストに」等の未導入の題材から始めない。`check_openings.py --max-flagged 0`＋初見読者としての通読。
- **定義・分類・比較**: 定義の暗記で終えず、なぜ必要か・適用範囲・類似概念との違いを具体例と反例で示す。
- **コード読解・エラー**: 複数行コードは各行の役割・実行順・値の変化を追えるようにする。エラーは「実行コード・実エラー・問題行・原因・修正・再実行結果」をセットにする。
- **用語リンク**: ページ内初出の適切な専門用例のみを統一IDでリンクし、見出しや日常語へ機械的に付けない。辞典定義は常体、本文・解説は敬体。
- **独立AI審査の禁止**: 著者点検と機械検査・実画面目視のみ。
