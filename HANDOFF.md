# R8 引き継ぎ資料（2026-12-30 第Ⅰ部全72ページ別枠 詳解 ゼロ達成＋C01〜C13欠落点検完了）
正本ブランチ：`rebuild/r8` ／ 確認用ページ：**https://dontodor3.github.io/python-yomu/**（`gh-pages` `cfb0b0b`）

---

## 1. 現在の到達点（確実に動いていること）
- **第Ⅰ部全体で別枠 `詳解：` ボックスをゼロに統一完了（全72ページ `oopTotal=0`・`shokaiTotal=0`）**：
  - `C02`（`expr`・`operator`・`precedence`）と `C04`（`define`）に残っていた最後の別枠 `詳解` 4個を、本文・図解SVG（計4枚）・コード例・`画面出力`・行解説・表を削らずに `part1-c02-body.json` / `part1-c04-body.json` へ統合しました。
  - `build_remix.py` の統合ロード範囲を `range(5, 17)` → `range(1, 17)` に拡張し、`audit_part1_depth.py` も `part1-c??-body.json` を自動検出するよう更新しました。
  - 既存の操作デモ（`#r7-operator-model`・`#pilot-trace`）もそのまま維持しています。
- **第1〜13章（`C01〜C13`）の旧版・旧追加ガイド差分点検を実施**：
  - `C05〜C13` は全節で **SVG 欠落 0枚**・**元本文（`base`）比での純地の文減少 0節**・横長表をスマホ向け2列表＋図解へ再構成した8節でも **重要事実の欠落 0件**（`missing=[]`）でした。
  - 旧追加ガイドとの照合で実際に抜けていた **1点（`C09.sharing`：ミュータブルなリストを含むタプルはハッシュ不可で辞書のキーにできず、`TypeError: unhashable type: 'list'` で止まる注意点）** を Python 3.12.16 実実行で照合の上で復元しました。
- **直近ビルド＆全検査 PASS**：`/tmp/r8-build/python-yomu-remix.html`（`5,934,714` 字 / `9,148,894` バイト / SHA256 `e52ccd72ee56ec9d1c6134d3b2192935cb21315b6cd852c4b786943c86ee2318`）。
  - `r8_verify.py --mode part1`：**全項目 PASS**（`check_lock` / `audit_consistency` / `build_remix` / `check_openings: 0/110` / `audit_part1_depth`［分量ゲートなし・実不具合 0件］ / `test_remix` 全72ページ）。
  - Playwright **第Ⅰ部 全72ページ** PC `1280×900`・スマホ `393×852` スイープ：**`oopTotal=0` / `shokaiTotal=0` / JSエラー 0件 / 横・表はみ出し 0件**（`expr`・`define`・`precedence`・`operator` 代表4画面を目視確認済み）。
- **今回の対象外・未実施**：
  - 第Ⅱ部 `B04〜B08` は `audit_consistency` 上で `thin prose` 警告あり（未着手）。
  - 未実施：外部CDN Pyodide での実コード実行、利用者本人による最新版の試読確認。
  - 承認待ち：`/learn` 提案の `learning_proposal.md`（未反映）。

---

## 2. 確定した仕様と重要な判断理由（覆してはいけない前提）
- **機械的な文字数・倍率ゲートは使わない**：`audit_part1_depth.py` は実不具合の検査（禁止表現・f-string事故・表クラス欠落・SVG XML破損・タグ開閉不一致・重複用語リンク・二階建て `詳解：` 残存）だけを行い、文字数は `old_REAL`（`base_only + old_add`）を併記した参考値として扱う。
- **第Ⅰ部本文は全16章で1本道・落ち着いた「です・ます」調**：別枠 `詳解：` ボックスは使わず、必要な図解・例題・注意点・行解説を本編内に統合する。
- **実測主義**：引用する Python エラー文は Python 3.12.16 の実実行結果と一致させる。

---

## 3. 変更した主要ファイルパス一覧
- `docs/education/r8/recovery/build_remix.py`（統合ロード範囲を `C01〜C16` へ拡張）
- `docs/education/r8/recovery/audit_part1_depth.py`（`part1-c??-body.json` 自動検出）
- `docs/education/r8/recovery/part1-c02-body.json`（新規：`expr` / `operator` / `precedence` 本編統合）
- `docs/education/r8/recovery/part1-c04-body.json`（新規：`define` 本編統合）
- `docs/education/r8/recovery/part1-c09-body.json`（`sharing` のハッシュ不可注意書きを復元）
- `HANDOFF.md`（本資料）

---

## 4. 次にやるべき残タスク（最優先の1手目）
1. **最新プレビューをご確認ください**：https://dontodor3.github.io/python-yomu/（特に `2.2`〜`2.3`、`4.2`、`9.2`、`14〜16章`）。
2. **次の候補**：
   - **A案（おすすめ）**：第Ⅱ部 **`B04〜B08`** のうち薄さが目立つ章から、1章ずつ落ち着いた丁寧な構成で拡充する（例：`B04` 要件・設計から）。
   - **B案**：第Ⅰ部 `C01〜C04` の残り節（`詳解` なし節）について、未定義語や急な説明がないかを点検して整える。
   - **C案**：第Ⅰ部の通読確認で見つかった気になる箇所をピンポイントで修正する。
