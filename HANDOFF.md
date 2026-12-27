# R8 引き継ぎ資料（2026-12-27 圧縮版）
正本ブランチ：`rebuild/r8` ／ 確認用ページ：**https://dontodor3.github.io/python-yomu/**（`gh-pages` `cb38c7b`）

---

## 1. 現在の到達点（確実に動いていること）
- **第Ⅰ部（16章・70ページ＋補足16）**：落ち着きのある「です・ます」調、任意問題精選、章末補足独立化、`ミュータブル`/`イミュータブル` 統一、OOP図解拡充まで完了し全検証 PASS。
- **第Ⅱ部 `B01`〜`B03`（新基準による徹底改訂済み）**：
  - `B01`（PC・OS・パス）：新基準改訂・折り畳み行解説 15件。
  - `B02`（端末・環境・パッケージ）：新基準改訂・`import`/`from`/`as` 詳解・折り畳み行解説 29件。
  - `B03`（Git・GitHub・変更履歴）：**5ページ（`3.1`〜`3.5`）＋`3.6 B03-check`** へ刷新完了。純地の文 `12,954〜15,616字`/ページ（平均 `119〜135字`/段落、280字超 **0件**）、SVG **24枚**（図解20＋画面UI再現4）、折り畳み行解説 **42件**、演習 **35問**（ページ内29＋章末6）、既存4ラボ全動作、PC 1280px・スマホ 393px 横はみ出し **0px**。
- **第Ⅱ部 `B04`〜`B08`（旧基準のまま存在）**：旧構成・軽量版の状態で保存済み（純地の文合計：`B04` 7,187字 / `B05` 4,116字 / `B06` 5,348字 / `B07` 5,940字 / `B08` 4,340字）。`B03` 相当の新基準は未適用。
- **直近ビルド＆全検査 PASS**：`/tmp/r8-build/python-yomu-remix.html`（`8,431,145` バイト・SHA256 `441dc6efa5041032d395a13baf149361aa8dc17bb7d62fcb9163093ae1a72c32`）。`r8_verify.py --mode part2 --chapters B03 --strict-tone` で `B03` **100点**・警告0、`test_remix.py`（`part2_count=76`）含む全工程 PASS。
- **未実施**：Pyodide（外部CDN）での実コード実行、利用者本人による最新版の試読確認。

---

## 2. 確定した仕様と重要な判断理由（覆してはいけない前提）
- **文体と説明順序（AI丸出しの用語集・たとえ話を防ぐ）**：
  - 全編を第Ⅰ部と同じ落ち着いた「です・ます」調に統一（`〜なの？`/`〜しよう`/`ましょう`連発/`！`/無理なたとえ/`道具`/`部品`/`取り込む` 等を禁止）。
  - 初出用語は必ず登場箇所の文章中で定義する。補足投げ・旧教材リンク禁止。型の性質は `ミュータブル`/`イミュータブル`。
- **分量と段落リズム（改悪なし・読みやすさ重視）**：
  - HTMLや図表のバイト数ではなく **純地の文** で厚さを測る（1ページ **12,000〜16,000字**、1小節 **1,100〜2,100字** 目安）。
  - 1段落は **100〜160字目安**（280字超の塊も、1文ごとの過剰改行も禁止）。並列項目は短い `<ul><li>` へ整理。
  - 表は地の文で説明し終えた後の短い要約（2〜3列）に限定し、スマホ 393px で潰れる多列表は禁止。
- **コード・図解・問題演習の型**：
  - `<pre class="r8-cmd-walkthrough">`（`#` 解説コメント禁止）と実出力 `<pre class="r8-cmd-output">` を分け、直下に折り畳み `<details class="line-guide r8-line-guide">` を置く（コピー容易性と第Ⅰ部風の行解説を両立するため）。
  - 単一HTML構成のため外部PNGを増やさず、実画面を模した **UI再現SVG（画面イメージ）** と概念SVGを組み合わせて視認性を確保する。
  - 全ページに既存ラボを維持し、必須＋任意（折り畳み）の4択演習を設置する（`options[]` に生 `<code>` 禁止、全選択肢に具体的解説）。
- **`virtual: true` 機構とテスト整合**：凍結データ `part2-frozen.json` を壊さずにページ分割（`B03 3.1` 等）を行うため `build_remix.py`・`remix_ui.js` に `virtual` ページ対応を実装済み（現在 `part2_count == 76`）。
- **進行・検証・凍結保護の絶対ルール**：
  - 巨大JSON（`MIGRATION.json` / `ROUTE-DESIGN.json` / `PROGRESS.json`）全文読込・独立AI審査は禁止。
  - 検証は `python3 docs/education/r8/recovery/r8_verify.py --mode <docs|part1|part2|full>` を使い、HTML更新時は PC 1280px・スマホ 393px 目視確認＋ `gh-pages` 自動更新を行う（利用者合意済み）。
  - 凍結範囲（`B09〜B14` 本文、独立情報数学、`main` 統合、正式公開、`.agents/skills/` 変更、`RECOVERY-LOCK.json` / `part2-frozen.json` / `prototype/`）には触らない。

---

## 3. 変更した主要ファイルパス一覧
- **第Ⅱ部 本文・演習データ**：
  - `docs/education/r8/recovery/part2-b01.json` / `part2-b02.json` / `part2-b03.json`（新基準改訂済み）
  - `docs/education/r8/recovery/part2-b04.json` 〜 `part2-b08.json`（旧基準のまま保存）
- **第Ⅰ部 本文・補足・問題データ**：`docs/education/r8/recovery/part1-*.json`
- **ビルド・UI・スタイル**：
  - `docs/education/r8/recovery/build_remix.py`（`virtual: true` ページ対応）
  - `docs/education/r8/recovery/remix_ui.js`（`virtual` 参照フォールバック・第Ⅱ部各ラボ）
  - `docs/education/r8/recovery/remix_ui.css`（`.r8-line-guide` / `.r8-cmd-output` / `.r8-nowrap-code` 等）
- **検証・運用**：
  - `docs/education/r8/recovery/r8_verify.py` / `audit_consistency.py` / `audit_part2_depth.py` / `test_remix.py`
  - `docs/education/r8/RECOVERY-LOCK.json` / `AGENTS.md` / `HANDOFF.md`

---

## 4. 次にやるべき残タスク（最優先の1手目）
1. **最優先の1手目（まずは確認・設計相談から、いきなり書き始めない）**：
   - 利用者に第3章 `B03`（段落改善＋画面UI再現SVG 4図）の試読フィードバックがあるか確認する。
   - **第Ⅱ部 第4章 `B04`（`docs/education/r8/recovery/part2-b04.json`：要求・仕様・設計判断）** の現在のページ構成（3ページ6節）・純地の文量・問題演習・既存ラボの中身を確認し、`B03` と同じ新基準（1ページ/1回の分割方針・画面UI/設計図SVG・折り畳み解説・演習）で書き直す計画を提案して承認を得る。
2. **以降の残タスク**：
   - `B04` → `B05` → `B06` → `B07` → `B08` を1ページ（または小規模1章）ずつ新基準へ改訂 → 検証・PC/スマホ目視・`gh-pages` 更新 → 最終通し検査（`--mode full`）と利用者試読へ進む。

