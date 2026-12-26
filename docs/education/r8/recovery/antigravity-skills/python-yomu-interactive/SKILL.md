---
name: python-yomu-interactive
description: >-
  Use when designing, restoring, or fixing SVG/HTML diagrams, interactive
  step-by-step widgets, hands-on labs (Git/shell/venv/diff/testing), the Pyodide
  real-Python runner, Part I/II unified UI, or glossary-link wiring in
  Pythonを読む (R8).
---

# Pythonを読む 図解・操作・実Python・UI スキル（第Ⅰ部・第Ⅱ部共通）

## 対象ファイル（すべて `recovery/` 内で完結）
- ビルド・2層用語統合: `build_remix.py` / `part2-terms.json`
- 画面・図解・操作・第Ⅰ部／第Ⅱ部統一UI: `remix_ui.js` / `remix_ui.css`
- ページ構成・補足データ: `part1-pages.json`, `part1-enrichment.json`, `part1-stage2*.json`, `part1-supplements-v2.json`, `part1-oop-additions.json`, `part1-optional-keep.json`, `part2-b*.json`
- 検査ランナー: `r8_verify.py` / `audit_consistency.py` / `audit_part2_depth.py`

## 図解・操作ラボ・UIの設計基準
- **第Ⅰ部・第Ⅱ部のUI完全統一**：第Ⅱ部も第Ⅰ部と同じまとまり構成（`unit.pages`）、開閉できる小節目次、同じ問題カード（`buildExerciseCard`）・任意問題の初期折りたたみ（`open=false`）を使う。`3段構成` / `元のR7` / `旧教材` などの文言は表示しない。
- **補足ページの必須データ**：第Ⅱ部 `supplement.topics[]` の各項目には必ず有効な **`sids` 配列** を持たせる（欠けると描画時にエラーになる）。補足目次 `nav.r8-detail-toc` は `position: static`。
- **SVG安全性**：`<text>` 内の `<`, `>`, `&` は `&lt;`, `&gt;`, `&amp;` にエスケープ。装飾図や共通テンプレートの使い回しを禁止。
- **第Ⅱ部ツール章のラボ**：単なるボタン切替で終わらず、状態変化（ツリー/ステージ/`HEAD`/コンフリクト、`cwd`/`sys.executable`、差分/テスト判定）と誤り理由を表示する。
- **用語リンク**：第Ⅱ部の本文・補足ページでは `applyPageGlossaryLinks(page, main)` を呼び出し、`<code data-no-term>` で誤リンク（`HEAD` 等）を防ぐ。
- **レスポンシブ（393px）**：表は横スクロール可・先頭列の短い用語は途中改行防止（`white-space: nowrap`）。コード・SVGの横はみ出しゼロ。
- **実Python環境**：`input()` の事前入力欄方式を明記し、仮想領域で動かす。モック結果を実Python成功と混同しない。

## 検証
`python3 docs/education/r8/recovery/r8_verify.py --mode <part1|part2|full>` を使用する（詳細は `python-yomu-resume` 参照）。変更箇所のPC 1280px・スマホ 393pxスクショを目視確認する。
