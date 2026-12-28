# R8 引き継ぎ資料（2026-12-28 圧縮版）
正本ブランチ：`rebuild/r8` ／ 確認用ページ：**https://dontodor3.github.io/python-yomu/**（`gh-pages` `608d7e1`）

---

## 1. 現在の到達点（確実に動いていること）
- **第Ⅰ部（16章・70ページ＋補足67項目）**：
  - 全67補足が統一済み（`194779d`：SVG 67枚・`可変/不可変` 残存0）、長段落分割・C01磨き込みまで統合済み。
  - **第14章 クラス（`C14`：`14.1`〜`14.3`）大幅拡充完了**：`part1-oop-additions.json` 全8項目を新基準へ刷新（純地の文合計 `11,677 → ~23,031字`［約2倍］、平均 `87〜133字`/段落、旧たとえ `たい焼き`/口語 `なの？`/`いいの？`/`道具`/`部品`/`！` 除去、**新規SVG 9枚（`図14-1`〜`図14-9`）＋実Python 3.12.16出力＋折り畳み行解説 11件**、`.r8-oop-guide-body table.r8-compact-table` のスマホ 393px 折返しCSS修正）。
  - **第15章・第16章（未着手・次回対象）**：本編がまだ薄い（純地の文合計：`C15` 11,361字・SVG 3枚／`C16` 4,271字・SVG 1枚）。
- **第Ⅱ部 `B01`〜`B03`（新基準改訂済み）**：`B03` 5ページ＋`3.6` 完了（`12,954〜15,616字`/ページ・SVG 24枚・演習35問）。`B04`〜`B08` は旧基準のまま保存（第Ⅰ部14〜16章完了後に戻る）。
- **直近統合ビルド＆全検査 PASS**：`/tmp/r8-build/python-yomu-remix.html`（`8,689,221` バイト・SHA256 `cbd5d38fe495e82998d9f6b09ec9008759b2edccf4171be1df5d1bfb3ede3c72`）。`r8_verify.py --mode part1` 全 PASS（`check_openings: 0/110`）、`14.1`〜`14.3` PC 1280px・スマホ 393px 横はみ出し **0px**・JSエラー0件。
- **未実施**：Pyodide（外部CDN）での実コード実行、利用者本人による最新版の試読確認。

---

## 2. 確定した仕様と重要な判断理由（覆してはいけない前提）
- **文体・用語**：全編落ち着いた「です・ます」調（`〜なの？`/`〜しよう`/`！`/無理なたとえ/`道具`/`部品`/`取り込む` 禁止）。型の性質は `ミュータブル`/`イミュータブル`。初出用語は初出で定義し、補足投げ・旧教材リンク禁止。
- **分量・段落・表**：純地の文で厚さを測り、1段落 **100〜160字目安**（280字超も1文ごとの過剰改行も禁止）。並列項目は `<ul><li>`、表は説明後の短い要約（2〜3列、`table.r8-compact-table`）。
- **コード・図解・演習**：`<pre class="r8-cmd-walkthrough">`（`#` 解説コメント禁止）＋実出力 `<pre class="r8-cmd-output">` ＋折り畳み `<details class="line-guide r8-line-guide">`。単一HTML構成のためSVG図解・UI再現SVGを活用。
- **保護・検証**：巨大JSON全文読込・独立AI審査・凍結範囲（`B09〜B14`・情報数学・`main`・`.agents/skills/`・`RECOVERY-LOCK.json`・`part2-frozen.json`・`prototype/`）改変は禁止。検証は `r8_verify.py --mode <docs|part1|part2|full>`、更新時は PC/スマホ目視＋`gh-pages` 自動更新。
- **リモート同期注意**：別セッションの更新が入る可能性があるため、`push` や `gh-pages` 更新前に必ず `git fetch origin rebuild/r8` / `gh-pages` を確認すること。

---

## 3. 変更した主要ファイルパス一覧
- **今回更新（第Ⅰ部 C14）**：
  - `docs/education/r8/recovery/part1-oop-additions.json`（C14 全8項目を刷新、C09 は無変更）
  - `docs/education/r8/recovery/remix_ui.css`（`.r8-oop-guide-body table.r8-compact-table` のスマホ折返し修正）
- **先行統合済み（`194779d`）**：`part1-supplements-v2.json` / `part1-c01-polish.json` / `part1-para-splits.json` / `build_remix.py` / `remix_ui.js`
- **第Ⅱ部**：`part2-b01.json`〜`part2-b03.json`（改訂済み）、`part2-b04.json`〜`part2-b08.json`（旧基準）
- **検証・運用**：`r8_verify.py` / `audit_consistency.py` / `audit_part2_depth.py` / `test_remix.py` / `RECOVERY-LOCK.json` / `AGENTS.md` / `HANDOFF.md`

---

## 4. 次にやるべき残タスク（最優先の1手目）
1. **最優先の1手目（A案：1回＝1章）**：**第Ⅰ部 第15章 モジュールとファイル（`C15`：`15.1`〜`15.5`）** を第14章と同基準で徹底拡充する（モジュール検索と `__name__`、公式docsの読み方・`pathlib.Path`、`with` の開閉・UTF-8/`cp932`・`FileNotFoundError`/`UnicodeDecodeError`、CSV `newline=""`/`DictReader`、JSON 型対応/`ensure_ascii=False`/`JSONDecodeError`、正規表現 `r'...'`/`match` vs `search` vs `fullmatch` を実Python出力＋複数SVG＋折り畳み行解説で詳解）。
   - ※ `C15` の注入先（`part1-enrichment.json` か新規の `part1-c15-additions.json` か `build_remix.py`）を確認し、既存ID・演習・`part1-optional-keep.json` を壊さずに実装する。
2. **以降の残タスク**：
   - 第Ⅰ部 **第16章 総合実践（`C16`：`16.1`〜`16.2`）** を実プロジェクト風の複数ファイル構成図・読解手順・CSV→JSON設計検証で刷新。
   - その後、第Ⅱ部 `B04`〜`B08` の構成確認・順次改訂へ戻る。

