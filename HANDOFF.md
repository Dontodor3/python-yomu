# R8 引き継ぎ資料（2026-12-29 圧縮版）
正本ブランチ：`rebuild/r8` ／ 確認用ページ：**https://dontodor3.github.io/python-yomu/**（`gh-pages` `4070032`）

---

## 1. 現在の到達点（確実に動いていること）
- **教育知見の正本化**：`docs/education/r8/recovery/PYTHON_YOMU_EDITORIAL_GUIDE.md` 第10節へ、利用者の学習質問から抽出した共通原則を反映済み。
- **第Ⅰ部 優先1・2 完了済み（`a075242`＋今回ローダー復旧）**：
  - `8.1 tuple`（`図8-1`）・`11.3 assign-advanced`（`図11-1`/`図11-2`・`旧教材` リンク2件を実ビルドで撤去完了）・`4.2 define`（`図4-1`）・`10.2 arguments`（`図10-1`）。
- **第Ⅰ部 優先3・4 完了（今回）**：
  - **優先3（オブジェクト・型・クラス・関数）**：
    - `9.1 object-model`（`part1-oop-additions.json` を全面刷新：旧たとえ `付箋`/`ホワイトボード`/`印刷済み` 撤去、`図9-1`、記述と実行時実体・型/値/同一性・`クラス＝型`・`type(x) is list` vs `isinstance(True, int)`・`list` vs `list("ABC")`・`C14` への接続）
    - `9.2 sharing`（既存のタプル内リストSVGを保全し、`図9-2` で `a == b`［別実体］vs `a is c`［共有］・小整数キャッシュ注意を追加、本文 `可変`→`ミュータブル`）
    - `10.4 function-values`（`図10-2`、`f = add` vs `v = add(10, 20)`、コーラブル・属性とメソッドは排他的でない・関数とクラスの役割差）
  - **優先4（イテラブル・`range`・`dict`・分類）**：
    - `6.1 sequence`（`list("ABC")`/`list(123)` 先行、`図6-1` 非排他分類マトリクス、2列定義表、学習優先度）
    - `7.1 range`（`図7-1`、`range` は `list` ではなく規則保持オブジェクト、`r.start`/`stop`/`step`/`len`/`big=range(1_000_000)`）
    - `8.2 dict-walk`（`図8-2`、`keys`/`values`/`items` と `in` の対象・8.1アンパッキング連携・8.3選択優先度、本文 `可変`→`ミュータブル`）
    - `11.4 iteration`（`図11-3`、イテラブル vs イテレータ・消費挙動・`iter(it) is it`・誤解防止）
  - **クリーンアップ**：`part1-feedback-fixes.json` ローダーを `build_remix.py` に復旧＋`field: "detail"` 対応追加（`object-model`/`sharing`/`sequence`/`dict-walk` の `detail` 欄 `関連旧教材` を除去）。`part1-details.json` の残存 `可変`/`不可変` を整理し **`Mutability terminology: PASS`** 達成。
- **直近ビルド＆全検査 PASS**：`/tmp/r8-build/python-yomu-remix.html`（`5,606,498` 字 / `8,786,312` バイト / SHA256 `952560eb060caa43f9788566d63f7f24893889f205b8ae3a1689328a6bb4861e`）。`r8_verify.py --mode part1` 全 PASS（`check_openings: 0/110`）、8ページ PC 1280px・スマホ 393px 横はみ出し **0px**・JSエラー0件・全7新規SVGとスマホ2列表示を目視確認済み。
- **残っている横展開課題**：
  - `旧教材` 残存：本文4節（`syntax`, `eval-order`, `conditional-expression`, `instance`）、`detail` 欄（`9.1` の兄弟節 `identity`、`9.2` の兄弟節 `copy` を含む約26節）。
  - `可変` 残存：本文7節（`mutate`, `args-object`, `hashable`, `assignment-symbol`, `defaults`, `class-attributes`, `dataclass`）。
  - 薄い本編：第Ⅰ部 `C15`（モジュールとファイル）・`C16`（総合実践）。第Ⅱ部 `B04`〜`B08` は旧基準保存中。
- **未実施**：Pyodide（外部CDN）での実コード実行、利用者本人による最新版の試読確認。
- **承認待ち**：`/learn` 提案の `learning_proposal.md`（スキル3点微調整案）は未反映。

---

## 2. 確定した仕様と重要な判断理由（覆してはいけない前提）
- **文体・用語**：落ち着いた「です・ます」調（`〜なの？`/`〜しよう`/`！`/無理なたとえ/`付箋`/`ホワイトボード`/`道具`/`部品`/`取り込む` 禁止）。`ミュータブル`/`イミュータブル` 統一（`可変長`/`不変条件`は保護）。
- **編集の安全ルール**：**同一ファイルに対して `replace_file_content` を並列実行しないこと**（前回 `build_remix.py` のローダー消失の原因）。更新前は必ず `git fetch origin rebuild/r8` / `gh-pages`。
- **レイアウト・検証**：`<pre class="r8-cmd-walkthrough">`（`#` 解説コメント禁止）＋実出力 `<pre class="r8-cmd-output">` ＋折り畳み `<details class="line-guide r8-line-guide">`。表は `table.r8-compact-table`（スマホ393pxは2列・必要に応じて `th` に幅指定）。
- **保護**：巨大JSON全文読込・独立AI審査・凍結範囲（`B09〜B14`・情報数学・`main`・`.agents/skills/`・`RECOVERY-LOCK.json`・`part2-frozen.json`・`prototype/`）改変は禁止。

---

## 3. 変更した主要ファイルパス一覧
- **今回更新（優先3・4＋ローダー復旧＋用語整理）**：
  - `docs/education/r8/recovery/build_remix.py`（`part1-feedback-fixes.json` ローダー復旧・`field` 対応）
  - `docs/education/r8/recovery/part1-feedback-fixes.json`（全9件：本文4件＋`detail` 5件）
  - `docs/education/r8/recovery/part1-oop-additions.json`（`object-model` 刷新・`sharing` 拡充、他11項目無変更）
  - `docs/education/r8/recovery/part1-feedback-guides.json`（計9ガイド：優先1・2の4件＋優先3・4の5件）
  - `docs/education/r8/recovery/part1-details.json`（6件の `可変`/`不可変` 整理、`可変長` 保護）
  - `HANDOFF.md`（本資料）

---

## 4. 次にやるべき残タスク（最優先の1手目）
1. **最優先の1手目**：第Ⅰ部 **優先5（式・演算子・スライス負のstep・条件式：`2.2`/`2.3`/`6.2 slice`/`11.3 conditional-expression`）** を同形式で実装し、同時に本文残り `旧教材` 4節（`syntax`, `eval-order`, `conditional-expression`, `instance`）と残存 `可変` 7節、`detail` 欄 `関連旧教材` の一括整理を行う。
2. **以降の残タスク**：
   - 第Ⅰ部 **第15章 `C15`（モジュールとファイル）→ 第16章 `C16`（総合実践）** の大幅拡充
   - 第Ⅱ部 `B04`〜`B08` の構成確認・順次改訂
