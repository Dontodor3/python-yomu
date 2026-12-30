# R8 引き継ぎ資料（2026-12-30 分量ゲート撤去＋C14・C15・C16の欠落内容統合完了）
正本ブランチ：`rebuild/r8` ／ 確認用ページ：**https://dontodor3.github.io/python-yomu/**（`gh-pages` `e8626c9`）

---

## 1. 現在の到達点（確実に動いていること）
- **機械的な分量ゲート（1.5倍・下限文字数・段落数）を撤去**：
  - [audit_part1_depth.py](docs/education/r8/recovery/audit_part1_depth.py) から「1.5倍」「下限文字数」「段落数」の合否判定を削除し、**実不具合（禁止表現・f-string事故・表クラス欠落・SVG XML破損・`<details>`/`<pre>`開閉不一致・重複 `data-reviewed-term`・二階建て `詳解：` 残存）だけ** を検査する方式へ変更しました。
  - 統合済みセクションに置き換えられた旧追加ガイドの3件（`identity` / `args-object` / `typing`）は実検査対象から除外しつつ、参考値の集計では `base_only` に `old_add` を足した **`old_REAL`** を正直に併記するように修正しました。
  - [AGENTS.md](AGENTS.md) も同じ方針へ更新済みです。
- **C14・C15・C16 の既存追加ガイドから実際に欠落していた内容を本編へ統合**：
  - 旧ページ（`old_REAL`）の方が長かった主因は「元本文と別枠 `詳解：` で同じ内容を二重に載せていた」点でしたが、統合時に本当に抜け落ちていた解説・正確な Python 3.12.16 エラー文・注意点・確認手順を抽出し、第14章と同じ落ち着いた文体で本編の各節へ戻しました（重複導入や水増しは追加せず）。
  - **C14**（`part1-c14-body.json`）：`print(type(x), repr(x))`（`isinstance` 直下へ配置）、インスタンス間データ混入の3点点検、神クラス回避と依存受け渡し、境界での `isinstance()`＋範囲検査、`@dataclass` ミュータブル既定値の正確な `ValueError` 文。
  - **C15**（`part1-c15-body.json`）：モジュール/パッケージ/標準ライブラリ/サードパーティの包含関係、`import`・`as` の正確な `NameError` 文、`__pycache__` 確認、`def main():` 化とプロセス単位の `sys.modules` 説明、`sorted` の `/`/`*` 違反 `TypeError` と `math.sqrt(-1)`・`replace(..., 2)`、電池付属と `random` vs `secrets` / `==` vs `math.isclose()`、`cp932→utf-8` の正確な `UnicodeDecodeError` と `"x"` モード、`TemporaryDirectory` と閉じたファイル `ValueError`、`FileNotFoundError` の拡張子/全角スペース、`csv.reader` vs `DictReader`、`dumps/loads` の `s` と切り分け順、`re.findall()` の空リスト `[]` と半角/全角数字の区別。
  - **C16**（`part1-c16-body.json`）：`(row.get("city") or "").strip()` が `AttributeError` を防ぐ理由、`name,price` のような必須ヘッダー不一致を先頭で即拒否する判断。
- **参考値（分量ゲートなし・`audit_part1_depth.py` 出力）**：
  - `C05〜C16` 合計：`old_REAL=152,053`（`base_only=119,276` + `old_add=32,777`）→ `now=185,043`（`1.22x`）| SVG `128枚` | 実不具合 `0件`
  - `C14`：`old_REAL=21,323`（`9,403 + 11,920`）→ `now=15,035`（二重掲載解消＋欠落詳細を復元）
  - `C15`：`old_REAL=24,433`（`11,028 + 13,405`）→ `now=19,542`（同上）
  - `C16`：`old_REAL=7,981`（`4,179 + 3,802`）→ `now=7,071`（同上）
- **直近ビルド＆全検査 PASS**：`/tmp/r8-build/python-yomu-remix.html`（`5,935,710` 字 / `9,149,792` バイト / SHA256 `a2b7d519e0d57ed2d93be939af6504274c111249b4ef9c9d23da1c962d776b4c`）。
  - `r8_verify.py --mode part1`：**全項目 PASS**（`check_lock` / `audit_consistency` / `build_remix` / `check_openings: 0/110` / `audit_part1_depth`［実不具合検査のみ］ / `test_remix` 全72ページ）。
  - Playwright `C14`+`C15`+`C16` 全14ページ PC `1280×900`・スマホ `393×852` スイープ：**JSエラー 0件・横はみ出し 0px・表はみ出し 0px・別枠 `詳解：` 0件・禁止見出し 0件**（代表4画面を目視確認済み）。
- **今回の対象外として残っている箇所**：
  - 第Ⅰ部 `C02`（`P-2.2`, `P-2.3`）と `C04`（`P-4.2`）に以前の別枠 `詳解` ボックス計4個が残存。
  - 第Ⅱ部 `B04`〜`B08` は `audit_consistency` 上で `thin prose` 警告あり（未着手）。
  - 未実施：外部CDN Pyodide での実コード実行、利用者本人による最新版の試読確認。
  - 承認待ち：`/learn` 提案の `learning_proposal.md`（未反映）。

---

## 2. 確定した仕様と重要な判断理由（覆してはいけない前提）
- **機械的な文字数・倍率ゲートは使わない**：`base_only` だけを比較対象にすると実画面の減少を隠して誤って PASS してしまうため、`audit_part1_depth.py` は実不具合の検査だけを行い、文字数は `old_REAL`（`base_only + old_add`）を併記した参考値として扱う。
- **第Ⅰ部本文の基準は落ち着いた「です・ます」調（第14章基準）**：ワークシート見出しや無理なたとえ、二階建ての `詳解：` ボックスは使わず、必要な解説・失敗例・エラー文は本編の中へ自然に統合する。
- **実測主義**：quoted する Python エラー文は Python 3.12.16 の実実行結果と一致させる。

---

## 3. 変更した主要ファイルパス一覧
- `docs/education/r8/recovery/audit_part1_depth.py`（分量ゲート撤去・HTML開閉/SVG/重複用語検査・`old_REAL` 併記）
- `AGENTS.md`（上記方針の反映）
- `docs/education/r8/recovery/part1-c14-body.json`
- `docs/education/r8/recovery/part1-c15-body.json`
- `docs/education/r8/recovery/part1-c16-body.json`
- `HANDOFF.md`（本資料）

---

## 4. 次にやるべき残タスク（最優先の1手目）
1. **最新プレビューをご確認ください**：https://dontodor3.github.io/python-yomu/（第14〜16章）。
2. **次の候補**：
   - **A案（おすすめ）**：第Ⅰ部 `C02`・`C04` に残っている別枠 `詳解` 4個を、内容を削らず本編へ統合して第Ⅰ部全体で別枠ゼロにする。
   - **B案**：第Ⅰ部 `C05〜C13` についても、既存追加ガイド（`part1-feedback-guides.json` 等）から落ちた重要説明がないか点検して戻す。
   - **C案**：第Ⅱ部 `B04〜B08` を落ち着いた丁寧な構成で拡充する。
