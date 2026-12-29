# R8 引き継ぎ資料（2026-12-29 圧縮版）
正本ブランチ：`rebuild/r8` ／ 確認用ページ：**https://dontodor3.github.io/python-yomu/**（`gh-pages` `902534b`）

---

## 1. 現在の到達点（確実に動いていること）
- **教育知見の正本化**：利用者の実際のPython学習質問（`python_learning_feedback.md`）から抽出した共通原則を `docs/education/r8/recovery/PYTHON_YOMU_EDITORIAL_GUIDE.md` 第10節へ追記済み。
- **第Ⅰ部 優先1・2 重点改善完了（今回）**：
  - **優先1（パッキング・アンパッキング）**：`8.1 tuple`（5書き方比較・リスト生成との区別・カンマの文脈依存・イテラブルと消費・`ValueError`/`TypeError` 実例・`図8-1`）＋ `11.3 assign-advanced`（`旧教材`リンク2件撤去・`temp = a, b; A, B = temp` 右辺先行評価・左辺`*`回収 vs 右辺`*`展開・`図11-1`/`図11-2`・最適化補足折り畳み）。
  - **優先2（位置引数・キーワード引数）**：`4.2 define`（仮引数/実引数/既定値`=`の分離・非可換 `subtract(a, b=0)`・`図4-1`）＋ `10.2 arguments`（可換な掛け算に代わり非可換 `subtract(a, b)` で3通り矢印比較 `図10-1`・外部 `a=100` 不変実証・予約語との区別・`print(sep,end)`/`apply_discount` 実例・3大エラー実測・`/`・`*`・`**kwargs` 補足接続）。
  - **全5図SVG・Python 3.12.16実出力・折り畳み行解説・2列モバイル安全エラー表** を実装。
- **第Ⅰ部 横断点検結果（未修正の残課題）**：
  - 本文中の `旧教材` 残存：**4節（4件）**（`syntax` 1件・`eval-order` 1件・`conditional-expression` 1件・`instance` 1件）＋ ベースR3 `detail` 欄（補足メモ・任意）内の `関連旧教材` 約30件。
  - `可変`（`可変長`除外）残存：本文9節（12件）、`part1-details.json` 7件。
  - 概念図が0枚の節：22節（`type`, `statement`, `assignment-symbol`, `boolean-logic`, `short-circuit`, `truthiness` 等）。
  - `C15`（モジュールとファイル）・`C16`（総合実践）の本編がまだ薄い。
- **第Ⅰ部 完了済み基盤**：全67補足統一済み（SVG 67枚・`可変/不可変` 0）、`C14` クラス大幅拡充済み（SVG +9枚・行解説11件）。
- **第Ⅱ部 `B01`〜`B03`**：新基準改訂済み。`B04`〜`B08` は旧基準のまま保存。
- **直近ビルド＆全検査 PASS**：`/tmp/r8-build/python-yomu-remix.html`（`5,564,633` 字 / `8,736,142` バイト / SHA256 `6bb54bc7e268be139ceb6540b125f41a4180926bebfd7527c97a9bd98d276703`）。`r8_verify.py --mode part1` 全 PASS（`check_openings: 0/110`）、`4.2`/`8.1`/`10.2`/`11.3` PC 1280px・スマホ 393px 横はみ出し **0px**・JSエラー0件・全5 SVG & モバイル2列エラー表を目視確認済み。
- **未実施**：Pyodide（外部CDN）実コード実行、利用者本人による最新版の試読確認。
- **承認待ち**：`/learn` で提案した `learning_proposal.md`（スキル3点の微調整案）は未反映。承認があるまでスキル正本は触らない。

---

## 2. 確定した仕様と重要な判断理由（覆してはいけない前提）
- **文体・用語**：落ち着いた「です・ます」調（`〜なの？`/`〜しよう`/`！`/無理なたとえ/`道具`/`部品`/`取り込む` 禁止）。型の性質は `ミュータブル`/`イミュータブル`（`可変長`/`不変条件`は保護）。未定義語・補足投げ・旧教材リンク禁止。
- **概念設計**：具体例→観察→定義→類似概念との比較→適用範囲→反例・エラー例。排他的分類・包含・所属・参照を混ぜない。非可換な例を使う。記号の文脈依存（`=`・`,`・`*`）を明示する。
- **レイアウト・コード**：`<pre class="r8-cmd-walkthrough">`（`#` 解説コメント禁止）＋実出力 `<pre class="r8-cmd-output">` ＋折り畳み `<details class="line-guide r8-line-guide">`。表は `table.r8-compact-table`（エラー表はスマホ393pxで2列）。
- **保護・検証**：巨大JSON全文読込・独立AI審査・凍結範囲（`B09〜B14`・情報数学・`main`・`.agents/skills/`・`RECOVERY-LOCK.json`・`part2-frozen.json`・`prototype/`）改変は禁止。更新前は必ず `git fetch origin rebuild/r8` / `gh-pages`。

---

## 3. 変更した主要ファイルパス一覧
- **今回更新（知見正本化＋優先1・2）**：
  - `docs/education/r8/recovery/PYTHON_YOMU_EDITORIAL_GUIDE.md`（第10節：学習質問由来の概念設計原則を追記）
  - `docs/education/r8/recovery/part1-feedback-fixes.json`（`assign-advanced` の `旧教材` リンク2件を撤去）
  - `docs/education/r8/recovery/part1-feedback-guides.json`（`tuple`/`assign-advanced`/`define`/`arguments` の詳解ガイド・SVG 5枚）
  - `docs/education/r8/recovery/build_remix.py`（上記2JSONの最小ローダーを追加）
  - `HANDOFF.md`（本資料）
- **既存主要ファイル**：`part1-oop-additions.json` / `part1-supplements-v2.json` / `remix_ui.css` / `remix_ui.js` / `r8_verify.py` / `RECOVERY-LOCK.json` / `AGENTS.md`

---

## 4. 次にやるべき残タスク（最優先の1手目）
1. **最優先の1手目**：第Ⅰ部 **優先3（オブジェクト・型・クラス・関数：`9.1 object-model`・`9.3 sharing`・`10.4 function-values` と `C14` への接続）＋ 優先4（イテラブル・`list`・`range`・分類表：`6.1 sequence`・`7.1`/`7.2 range`・`8.3`・`11.4`）** を同じ `part1-feedback-guides.json` / `part1-feedback-fixes.json` 形式で拡充（`part1-details.json` と本文の残存 `可変`・`旧教材` も段階的に解消）。
2. **以降の残タスク**：
   - 優先5（式・演算子・スライス負のstep・条件式：`2.2`/`2.3`/`6.2`/`11.3 conditional-expression`［`旧教材` 1件含む］＋本文残り `旧教材` 3節と `detail` 欄 `関連旧教材` の整理）
   - 第Ⅰ部 **第15章 `C15`（モジュールとファイル）→ 第16章 `C16`（総合実践）** の大幅拡充
   - 第Ⅱ部 `B04`〜`B08` の構成確認・順次改訂
