---
name: python-yomu-author
description: >-
  Use when writing, revising, or auditing Part I textbook prose, chapter/page
  introductions, examples, detailed supplements, FAQs, glossary links, or
  exercises for Pythonを読む (R8). Enforces vertical learning-unit editing rather
  than separate prose/diagram/supplement assembly lines.
---

# Pythonを読む 教材執筆・教育設計スキル

## 参照する正本（全文再読せず該当箇所のみ）
1. 最優先方針: `docs/education/r8/recovery/part1-improvement-plan.md`
2. 編集判断基準・過去の失敗台帳: `docs/education/r8/recovery/PYTHON_YOMU_EDITORIAL_GUIDE.md`
3. 現行状態と許可範囲: `HANDOFF.md` / `AGENTS.md`

## 制作単位（縦断改訂）
本文・図・操作・補足・実Python・演習を別工程にせず、1つの学習課題ごとに次の流れを一体で点検・改訂する。
`読む前提 -> 疑問・目的 -> 自然な具体例と途中過程 -> 図解/操作 -> 確認 -> 独立した詳細補足 -> 実Python/演習`

## 必須品質チェック
- **冒頭・導入の自然さ**: いきなり「ある店では」「在庫リストに」「地図上に」等の未導入の題材から始めない。目的・既習との接続を先に示し、出した具体例を同じ節のコード・図・解説まで一貫して活用する。
- **定義・分類・比較**: 定義の暗記や箇条書きだけで終えず、なぜ必要か・適用範囲・類似概念との違い（例: `==` と `is`、`print` と `return`、再束縛と変更、浅いコピーと深いコピー）を具体例と反例で示す。
- **冗長さと不足の同時解消**: 同じ内容の同義反復や遠い前置きは整理するが、理解に必要な前提・理由・途中過程・反例は絶対に削らない。字数や問題数を品質指標にしない。
- **コード読解・エラー**: 複数行コードは各行の役割・実行順・値の変化・未実行理由を追えるようにする。エラーは「実行コード・実エラーメッセージ・問題行・原因・修正・再実行結果」をセットにする。
- **詳細補足**: 短いFAQの水増しや用語集の言い換えにせず、疑問・背景・仕組み・比較・図/表・例/反例まで独立教材として成立させる。本文必須知識を補足へ隔離しない。
- **用語リンク**: ページ内の最初の適切な専門用例のみを統一IDでリンクし、見出しや日常語へ機械的に付けない。辞典定義は常体、本文・解説は自然な敬体。
- **演習**: 設問文だけで要求が分かり、正答への導出と各誤答固有の理由を具体的に示す。

## 編集後の最小確認
- 改訂対象節の冒頭: `python docs/education/r8/recovery/check_openings.py --max-flagged 0 <built_html>`
- ただし機械0件だけで「自然」と断定せず、必ず表示順に初見の読者として通読する。
- 独立AI審査やChatGPTへの審査依頼は禁止。著者点検と必要最小限の自動検査のみ。
