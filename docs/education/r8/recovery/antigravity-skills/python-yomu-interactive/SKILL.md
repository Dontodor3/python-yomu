---
name: python-yomu-interactive
description: >-
  Use when designing, restoring, or fixing SVG/HTML diagrams, interactive
  step-by-step widgets, hands-on labs (Git/shell/venv/diff/testing), the Pyodide
  real-Python runner, Part I merged-page UI, or Part II glossary-link wiring in
  Pythonを読む (R8).
---

# Pythonを読む 図解・操作・実Python・UI スキル（第Ⅰ部・第Ⅱ部共通）

## 対象ファイル（すべて recovery/ 内で完結、frozen資産は直接編集しない）
- ビルド・Worker拡張・2層用語統合: `docs/education/r8/recovery/build_remix.py` / `build_comparison.py` / `part2-terms.json`
- 画面・図解・操作・ランナー・第Ⅱ部レンダラー: `docs/education/r8/recovery/remix_ui.js` / `remix_ui.css`
- 品質監査ゲート: `docs/education/r8/recovery/audit_part2_depth.py`
- ページ構成・補足データ: `part1-pages.json`, `part1-enrichment.json`, `part1-stage2*.json`, `part2-b*.json`

## 図解・操作ラボの設計基準
- 文字だけで追う負担が高い対象（入出力の流れ、関係、順序、状態変化、参照/共有、比較、構文範囲、反復、境界、Git分岐/衝突、差分、環境分離）を優先する。
- **第Ⅱ部のツール章では「ただのボタン切替」で終わらせない**：
  - Git章なら、実際にコマンドや操作を選んで**ツリー・ステージ・`HEAD`・コンフリクト解消結果**が変化し、間違えると理由が出るラボにする。
  - シェル/venv章なら、`cwd`・`sys.executable`・`pip` インストール先の変化を体感できるようにする。
  - 差分/テスト章なら、変更行やテストケースを選んでバグ見逃しを検証できるようにする。
- 固定の関係は静的SVG、比較・変化・試行が学習の本質なら操作図、分類は表を選ぶ。
- 必ず本文の該当箇所に置き、**何を表す図か・枠/矢印/色/記号の意味・どこを操作して何を観察するか**を直前で説明する。装飾図や共通テンプレートの使い回しを禁止する。
- 既存ラボを強化する際は回帰テスト用セレクタの互換性を保ちつつ、`../` 多段抜け等の境界ケースも操作状態に必ず含める。
- SVG `<text>` 内の `<`, `>`, `&` は必ず `&lt;`, `&gt;`, `&amp;` にエスケープする。
- 補足ページの目次 `nav.r8-detail-toc` は必ず `position: static`＋カード背景。
- 第Ⅱ部の本文ページ（`renderB01LessonPage`）と補足ページ（`renderB01SupplementPage`）では必ず `applyPageGlossaryLinks(page, main)` を呼び出し、**実際にクリックして2層用語カードが開くこと**をブラウザ検査で確認する。
- スマホ幅（393px）でコード行・字下げ・式・SVGラベル・テーブルが折り返し崩れや横はみ出しを起こさない。

## 実Python実行環境の整合基準
- **`input()`**: 事前入力欄方式と逐次対話待ちを混同せずUIに明記する。
- **ファイル・モジュール**: 端末の実ファイルに触れない一時仮想領域で動かし、実行ごとにクリーンに初期化する。
- **モック禁止**: 疑似出力やモック結果を実Pythonの実行成功として扱わない。未検証なら「未検証」と明記する。

## 検証コマンド（逐次実行）
- `python docs/education/r8/recovery/check_lock.py`
- `python docs/education/r8/recovery/build_remix.py <out_dir>`
- `python docs/education/r8/recovery/audit_part2_depth.py <built_html> [--chapters B03]`（**第Ⅱ部制作時は赤点0件必須**）
- `python docs/education/r8/recovery/check_openings.py --max-flagged 0 <built_html>`
- `python docs/education/r8/recovery/test_remix.py <out_dir>`
- 該当する `test_part2_*.py`（PC 1280px・スマホ 393px・用語リンククリック・2層タブ切替・スクショ目視）
