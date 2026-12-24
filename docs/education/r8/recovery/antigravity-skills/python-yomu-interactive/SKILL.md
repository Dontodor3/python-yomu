---
name: python-yomu-interactive
description: >-
  Use when designing, restoring, or fixing SVG/HTML diagrams, interactive
  step-by-step widgets, the Pyodide real-Python runner (input(), virtual files,
  modules, tracebacks), or Part I merged-page UI in Pythonを読む (R8).
---

# Pythonを読む 図解・操作・実Python・UI スキル

## 対象ファイル（すべて recovery/ 内で完結、frozen資産は直接編集しない）
- ビルド・Worker拡張: `docs/education/r8/recovery/build_remix.py`
- 画面・図解・操作・ランナー接続: `docs/education/r8/recovery/remix_ui.js` / `remix_ui.css`
- ページ構成・導入: `docs/education/r8/recovery/part1-pages.json`
- 補足・復元データ: `docs/education/r8/recovery/part1-enrichment.json` / `part1-runner-additions.json` / `part1-stage2*.json`
- 参照元（読取専用）: `src/worker.js`, `src/js/07.js`, `src/js/08.js`

## 図解・操作の設計基準
- 文字だけで追う負担が高い対象（入出力の流れ、関係、順序、状態変化、参照/共有、比較、構文範囲、反復、境界）を優先する。
- 固定の関係は静的SVG、比較・変化・試行が学習の本質なら操作図、分類は表を選ぶ。
- 必ず本文の該当箇所に置き、**何を表す図か・枠/矢印/色/記号の意味・どこを操作して何を観察するか**を直前で説明する。装飾図や共通テンプレートの使い回しを禁止する。
- スマホ幅（393px）でコード行・字下げ・式・SVGラベルが折り返し崩れや横はみ出しを起こさない。

## 実Python実行環境の整合基準
- 要件抽出は本文・操作・演習の実コードから行う（AST/正規表現ベースのスクリプト再利用）。
- **`input()`**: 事前入力欄方式と逐次対話待ちを混同せずUIに明記する。複数行入力、空文字と入力不足（`EOFError`）の区別、プロンプト表示、型変換エラー、副作用の非重複を保つ。
- **ファイル・モジュール**: 端末の実ファイルに触れない一時仮想領域で `open()`・`r/w/x/a`・`FileNotFoundError`・`import` を動かし、実行ごとにクリーンに初期化する。
- **実行と停止**: タイムアウト・停止・環境リセット・再実行回復を維持する。
- **モック禁止**: 疑似出力やWorker通信のモック結果を実Pythonの実行成功として扱わない。実環境で未検証の場合は「未検証」と明記する。

## 検証コマンド
- `python docs/education/r8/recovery/build_remix.py <out_dir>`
- `python docs/education/r8/recovery/test_remix.py <built_html>`（PC 1280px・スマホ 393px・代表操作・ランナー回帰）
- 実Python（CDN/Pyodide）の動作可否は通信状態・サンドボックス制限を踏まえ、未確認なら正直に報告する。
