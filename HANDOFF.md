# R8 引き継ぎ資料（2026-12-30 第Ⅰ部 第5〜16章 1本統合・1.5倍以上再構成完了）
正本ブランチ：`rebuild/r8` ／ 確認用ページ：**https://dontodor3.github.io/python-yomu/**（`gh-pages` `6995876`）

---

## 1. 現在の到達点（確実に動いていること）
- **第Ⅰ部 第5章〜第16章（全12章・102節）の二階建て「詳解」を全廃し、1本の本文へ全面統合完了**：
  - `build_remix.py` に統合本文ローダー（`part1-c05-body.json`〜`part1-c16-body.json`）を追加し、統合済み節では別枠 `r8-oop-guide`（`詳解：` 計35個）を自動抑制。元の `00e94a2` 原文・アーカイブJSON・既存ID・問題選定（270問）はそのまま保全。
  - **純地の文：全12章合計 `119,276 → 183,160字`（`1.54倍`、全12章すべて `1.50倍以上` 達成）**。
  - **固有のインラインSVG：計 `128枚`**（すべて XML 妥当性検証済み）。
  - **構成の整理（`70 → 72ページ`）**：`C11` 旧 `P-11.2`（4節詰め込み）を `11.2` 行・文・式の区別／`11.3` 代入記号と評価順へ分割、`C15` 旧 `P-15.3`（3大テーマ詰め込み）を `15.3` ファイル読み書きと`with`文／`15.4` エラー対策と安全な保存へ分割。`C16` の空見出し・空枠・手順衝突（4手順 vs 5ステップ）も解消済み。
- **再発防止ゲート更新済み**：`audit_part1_depth.py` が `part1-c05-c16-baselines.json` に対して全12章 `>= 1.50倍`・別枠 `詳解：` 残存0・禁止語0・SVG XML 妥当性を常時検査。
- **直近ビルド＆全検査 PASS**：`/tmp/r8-build/python-yomu-remix.html`（`5,945,997` 字 / `9,161,277` バイト / SHA256 `c56d1c154c9e8ac271e7b20127a1303267abca15d1b7ff139f000d3299620993`）。
  - `r8_verify.py --mode part1`：**全項目 PASS**（`check_lock` / `audit_consistency` / `build_remix` / `check_openings: 0/110` / `audit_part1_depth`［12/12章 PASS］/ `test_remix`［全72ページ・129/129 ID到達・重複用語リンク0・デスクトップ1280px・スマホ393px］）。
  - 72ページ横断 Playwright スイープ：PC/スマホとも **`C05`〜`C16` で別枠 `詳解：` 0件・横はみ出し 0px・表はみ出し 0px・JSエラー 0件**（`C11.iteration` 図③のはみ出しも修正・再確認済み）。
- **今回の対象外として残っている箇所**：
  - 第Ⅰ部 **`C02`（`P-2.2`, `P-2.3`）** と **`C04`（`P-4.2`）** には、以前の別枠 `詳解` ボックスが計4個（`expr`, `operator`, `precedence`, `define`）残っています（今回は指示どおり第5〜16章のみ変更）。
  - 第Ⅱ部 `B04`〜`B08` は `audit_consistency` 上で `thin prose` 警告あり（未着手）。
  - 未実施：外部CDN Pyodide での実コード実行、利用者本人による最新版の試読確認。
  - 承認待ち：`/learn` 提案の `learning_proposal.md`（未反映）。

---

## 2. 確定した仕様と重要な判断理由（覆してはいけない前提）
- **二階建て禁止**：指摘された概念（イテラブル、アンパッキング、`is`/`==`、位置／キーワード引数など）を別枠「詳解」へ逃げ込ませず、1本の本文へ統合する。
- **機械ゲート**：`audit_part1_depth.py` と `part1-c05-c16-baselines.json` により `C05`〜`C16` は常時純地の文 `1.50倍以上` を維持する。
- **保護・禁止**：凍結範囲（`00e94a2` 原文・`part2-frozen.json`・`B09〜B14`・情報数学・`main`・`.agents/skills/`・`RECOVERY-LOCK.json`・`prototype/`）改変禁止。同一ファイルへの並列編集禁止。

---

## 3. 変更した主要ファイルパス一覧
- **新規作成（統合本文・基準値）**：
  - `docs/education/r8/recovery/part1-c05-body.json` 〜 `part1-c16-body.json`（全12ファイル）
  - `docs/education/r8/recovery/part1-c05-c16-baselines.json`（改稿前の不変ベースライン）
- **更新（統合基盤・ページ分割・ゲート）**：
  - `docs/education/r8/recovery/build_remix.py`（統合本文適用＋別枠 `oopAdditions` 自動抑制）
  - `docs/education/r8/recovery/part1-pages.json`（70→72ページ分割：`C11`・`C15`）
  - `docs/education/r8/recovery/part1-optional-keep.json`（72ページへキー追従、計270問維持）
  - `docs/education/r8/recovery/audit_part1_depth.py`（`C05`〜`C16` 1.50倍＋`詳解：`0件チェック追加）
  - `docs/education/r8/recovery/test_remix.py`（ページ数 `70→72` 追従）
  - `HANDOFF.md`（本資料）

---

## 4. 次にやるべき残タスク（最優先の1手目）
1. **まずは最新プレビューをご試読ください**：https://dontodor3.github.io/python-yomu/（特に `11.5` イテラブル、`15.3`〜`15.4` ファイル、`16.1`〜`16.2` 総合実践）。
2. **次の候補**：
   - **A案**：第Ⅰ部に残っている別枠 `詳解` 4個（`C02` の `P-2.2`/`P-2.3` と `C04` の `P-4.2`）も同じ方式で本文へ1本統合し、**第Ⅰ部全体で別枠ゼロ**にする。
   - **B案**：第Ⅱ部 `B04`〜`B08` の構成・分量を同じ基準で書き直す。
