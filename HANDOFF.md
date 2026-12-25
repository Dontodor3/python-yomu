# R8 引き継ぎ資料（第Ⅰ部 C09・C14 オブジェクト・クラス・OOP増量図解＋ミュータブル／イミュータブル統一完了・2026-12-25）
正本ブランチ：`rebuild/r8`。
確認用Webページ：**https://dontodor3.github.io/python-yomu/**（完了のたびに自動更新）。

## 必ず守る方針（利用者合意・最優先）
1. **説明の言葉づかい**：非プログラマの方に分かる言葉だけで丁寧に説明する。
2. **確認用ページ**：章・改修が完了するたびに `gh-pages`（https://dontodor3.github.io/python-yomu/）を自動更新する（毎回の許可確認は不要）。
3. **第Ⅰ部との完全統一**：第Ⅱ部も第Ⅰ部と同じ「まとまりページ（`1.1` → `1.1.1` / `1.1.2`）」「開閉できる小節目次」「同じ問題画面（必須・任意・一覧チップ・コード欄・解答を見る・記録・復習戻り・任意問題は初期で折りたたみ）」を使う。`3段構成`・`元のR7`・`B01〜08` などの制作側の言葉や、`旧資料` / `旧教材` のリンクは画面に出さない。
4. **本文と補足の分担**：機械的な「何倍以上」合わせや無理なたとえはしない。必要な説明は本編にきちんと書き、補足ページへ投げない。補足学習はそれ自体が1つの独立した読み物ページとして読めるようにし、本編で触れなかった周辺知識も補う。
5. **用語統一**：Pythonの型の性質としての「可変／不可変」は、用語辞典・本編とも **`ミュータブル`／`イミュータブル`** に統一する（「可変長」「不変条件」など別の意味の言葉はそのまま保護）。
6. **悪化防止と禁止範囲**：既存の図解（SVG）・実際のエラー診断・元データのID（必須166問）を絶対に削らない。第9〜14章（`B09〜B14`）の本文改訂・独立情報数学・`main` 統合・独立AI審査は明示承認まで触らない。

---

## 1. 今回の完了内容（第Ⅰ部 C09・C14 増量図解 ＋ 用語統一）
- **① 第9章（`C09` オブジェクトと参照）・第14章（`C14` クラス・オブジェクト指向）の増量解説＆専用図解13点**（[part1-oop-additions.json](docs/education/r8/recovery/part1-oop-additions.json) / [build_remix.py](docs/education/r8/recovery/build_remix.py) / [remix_ui.js](docs/education/r8/recovery/remix_ui.js) / [remix_ui.css](docs/education/r8/recovery/remix_ui.css)）：
  - Python公式チュートリアル第9章（Classes）・公式データモデル§3（Objects, values and types）・Real Python の説明を参考に、既存本文を削らずに「初学者向けくわしい図解」カードを **計13件・専用SVG図解13点（約7,520字）** 追加。
  - **第9章（5件）**：`object-model`（付箋モデル・同一性/型/値・ミュータブル/イミュータブル表）、`identity`、`sharing`（イミュータブルなタプル内のミュータブルなリスト）、`args-object`、`typing`。
  - **第14章（8件）**：`class-purpose`（OOP入門・辞書と関数バラバラ管理の比較図・4つの考え方表・クラス不要な場面）、`instance`、`class-method`（`a.inc(2)` → `Counter.inc(a, 2)` の仕組み図と `self` 忘れエラー）、`class-attributes`、`composition`（`has-a` と `is-a` の判断図）、`inheritance`（`Notifier` 親クラス＋`Email`/`Sms`/`Log` 子クラスのポリモーフィズム図・`super()`・`isinstance()`）、`annotations`、`dataclass`（自動生成3点セット `__init__`/`__repr__`/`__eq__` 図・`dict`/`@dataclass`/`frozen=True`/通常class 比較表・`field(default_factory=list)`）。
- **② 「可変／不可変」→「ミュータブル／イミュータブル」統一**（[build_remix.py](docs/education/r8/recovery/build_remix.py) / [part1-details.json](docs/education/r8/recovery/part1-details.json) / [part1-supplements-v2.json](docs/education/r8/recovery/part1-supplements-v2.json) / [remix_ui.js](docs/education/r8/recovery/remix_ui.js)）：
  - 用語辞典（`#term-data`）の見出し・説明を更新：`mutable` → **`ミュータブル`**、`immutable` → **`イミュータブル`**、`c12_mutable_default` → **`ミュータブルな既定値`**（既存ID維持）、および `tuple`・`dict_type`・`set_type`・`frozenset_type` の解説内「可変」も更新。
  - `normalizeMutabilityDom` を各小節全体（本文・例題・FAQ・補足）に適用。「可変長」（9件）と「不変条件」（31件）は誤変換せず保全。
  - 第Ⅱ部 `B01〜B08` の `不変` は「元ファイル不変」「動作不変」「ループ不変条件」など型の性質ではない意味のため未変更。
- **③ 表デザイン微調整**（[remix_ui.css](docs/education/r8/recovery/remix_ui.css)）：
  - `.r8-oop-guide-body` と `.r8-detail-content` の表1列目にある用語リンクが「イミュータ / ブル」のように途中改行されないよう `white-space: nowrap` を強化。スマホ横スクロールも確認済み。

### 前回までに完了済み（`16ab116`）
- 旧教材リンク・言及撤廃、本文内の補足投げ撤廃、第Ⅰ部任意問題厳選（`492 → 169問`、必須166問100%維持）、第Ⅰ部全16章補足67項目拡充、第Ⅱ部 `B01〜B02` 書き直し＋`B01〜B08` 問題UI統一。

---

## 2. 最新の4区分ステータス
1. **制作保存**：`rebuild/r8`（`part1-oop-additions.json` / `part1-details.json` / `part1-supplements-v2.json` / `build_remix.py` / `remix_ui.js` / `remix_ui.css` / `HANDOFF.md` をコミット・プッシュ。正確なコミットIDは終了報告と `git log -1` を参照）。
2. **ビルド**：`/tmp/r8-build/python-yomu-remix.html`（`4,812,951` 文字 / `7,674,627` バイト、SHA256 `a658b4970fd6e7afb2a1f59320d13497c5b0d71d2828b3ba570d305f0e4dfa9f`）。`check_openings.py` **0/110**（第Ⅰ部）。第Ⅰ部 C09/C14 増量ガイド **13件**・辞書見出し統一 PASS。
3. **学習体験・検査**：
   - 実施済み：`check_lock.py` PASS、`test_remix.py` PASS（PC 1280px・スマホ 393px・第Ⅰ部16章70ページ・129/129節到達・必須166/658問・補足16章・用語辞典・復習機能）、C09/C14 全13小節の実ブラウザ確認（全13ガイド＆13SVG描画・SVG文字切れ0件・PC/スマホ393px横スクロール0px・`pageerror` 0件・`#term-data` 旧表記残存0件）、スクショ目視（`oop-c09-model-v2` / `oop-c09-tuple` / `oop-c14-purpose` / `oop-c14-self` / `oop-c14-poly-v2` / `oop-c14-dataclass-v2` / `oop-c14-393`）。
   - 既知の軽微事項：実ブラウザの13小節走査で、`article` 外にあるコード実行欄の選択肢名（`<option>`：「個別に可変の既定値を作る」）と `sharing` 節内の1か所（`性質が可変です`・タグ分割箇所）のみ旧表記が残存（機能・辞書表示に支障なし）。
   - 未実施：外部CDN（Pyodide）経由の実ブラウザPython実行、利用者ご自身による試読確認。
   - **次の課題（未着手）**：第Ⅱ部第3〜8章（`B03〜B08`）の本文書き直し（現在は第Ⅰ部準拠UIのみ統一済み）。
4. **利用者に届く版**：**https://dontodor3.github.io/python-yomu/**（`gh-pages` コミット **`7c68924`** へ自動公開済み）。`main` ブランチは未更新。

---

## 3. 推奨思考レベルと続行指示全文
- **推奨思考レベル**：読み味・細かな表現の調整なら **中** ／ 第Ⅱ部第3章以降の書き直しなら **高**。
- **状況別A（第9章・第14章を読んでさらに噛み砕きたい箇所があるとき）**：
  > 確認用ページ（https://dontodor3.github.io/python-yomu/）の第9章・第14章を読んで気になった次の点を直してください：［ここに記入］。直したらビルド・確認・目視をして、確認用ページも自動更新し、`rebuild/r8` に保存してください。
- **状況別B（次は第Ⅱ部第3章を同じ基準で書き直したいとき）**：
  > 第Ⅱ部第1章・第2章と同じ基準で、次は第3章（Git・GitHub・変更履歴）をまとめて書き直してください（第Ⅰ部統一のまとまり構成・問題画面・未定義語なし・補足投げなし・独立補足ページ・旧教材リンクなし）。完了したら確認・目視・確認用ページ（https://dontodor3.github.io/python-yomu/）更新・`rebuild/r8` 保存まで行ってください（第9〜14章と `main` は触らないこと）。

