---
name: python-yomu-resume
description: >-
  Use when resuming Pythonを読む R8 ("R8を再開してください"), planning efficient
  batches, running unified checks, updating HANDOFF.md, publishing preview, or
  saving cleanly to rebuild/r8.
---

# Pythonを読む 再開・省消費検証・保存引き継ぎスキル

## 最短再開手順（不要な再調査を防ぐ）
1. `git fetch origin rebuild/r8` と `git status --short` で最新状態を確認。
2. 読むのは `HANDOFF.md`・`AGENTS.md`・対象章のJSONだけ。
   - **読込禁止（巨大ファイル）**：`python-yomu-remix.html` 全文、`docs/education/r8/MIGRATION.json`（271KB）、`ROUTE-DESIGN.json`（360KB）、`PROGRESS.json`（74KB）、過去ログ全文。
3. 必要な場合のみ他スキル（`author` / `interactive` / `preserve`）を読み込む。

## 絶対禁止
- 凍結範囲（`B09〜B14` 本文・独立情報数学）、`main` 統合、`.agents/skills/` 直接変更、独立AI審査、`debug.log` や一時ファイルのコミット。

## 検証コマンド（単一ランナーで逐次実行）
アドホックな長大ワンライナーではなく、用途別モードで `r8_verify.py` を実行する（Windows 8GB配慮の逐次実行）。
- 文書・ルール・管理のみ：`python3 docs/education/r8/recovery/r8_verify.py --mode docs`
- 第Ⅰ部変更：`python3 docs/education/r8/recovery/r8_verify.py --mode part1`
- 第Ⅱ部変更：`python3 docs/education/r8/recovery/r8_verify.py --mode part2 --chapters <B0x>`
- 全体確認：`python3 docs/education/r8/recovery/r8_verify.py --mode full`
- ビルド・整合・口調チェックはすべて上記が内部で `check_lock.py` / `audit_consistency.py` / `build_remix.py` / `audit_part2_depth.py` / `check_openings.py` / `test_remix.py` を呼び出して簡潔に表示する。
- 教材・UI変更後は **確認用ページ（`gh-pages`：`https://dontodor3.github.io/python-yomu/`）** を自動更新する。

## 完了・引き継ぎの4区分
`HANDOFF.md` と終了報告は非プログラマに分かる平易な言葉で次の4区分に分ける。
1. **制作保存**：`rebuild/r8` のコミットID
2. **ビルド**：SHA256・実測スコア数値（文書のみなら省略可）
3. **学習体験**：実施した検査／目視、および未実施項目（外部Pyodide実行・人間試読など）
4. **利用者に届く版**：`https://dontodor3.github.io/python-yomu/` の更新状況（`main` 未更新を明記）

推奨思考レベル（低・中・高）と理由、コピーして使える続行指示を添える。
