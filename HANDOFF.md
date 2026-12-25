# R8 引き継ぎ資料（第Ⅰ部 補足16章全面拡充・旧教材/補足投げ撤廃・任意問題492→169厳選完了・2026-12-25）
正本ブランチ：`rebuild/r8`。
確認用Webページ：**https://dontodor3.github.io/python-yomu/**（完了のたびに自動更新）。

## 必ず守る方針（利用者合意・最優先）
1. **説明の言葉づかい**：非プログラマの方に分かる言葉だけで丁寧に説明する。
2. **確認用ページ**：章・改修が完了するたびに `gh-pages`（https://dontodor3.github.io/python-yomu/）を自動更新する（毎回の許可確認は不要）。
3. **第Ⅰ部との完全統一**：第Ⅱ部も第Ⅰ部と同じ「まとまりページ（`1.1` → `1.1.1` / `1.1.2`）」「開閉できる小節目次」「同じ問題画面（必須・任意・一覧チップ・コード欄・解答を見る・記録・復習戻り・任意問題は初期で折りたたみ）」を使う。`3段構成`・`元のR7`・`B01〜08` などの制作側の言葉や、`旧資料` / `旧教材` のリンクは画面に出さない。
4. **本文と補足の分担**：機械的な「何倍以上」合わせや無理なたとえはしない。必要な説明は本編にきちんと書き、補足ページへ投げない。補足学習はそれ自体が1つの独立した読み物ページとして読めるようにし、本編で触れなかった周辺知識も補う。
5. **悪化防止と禁止範囲**：既存の図解（SVG）・実際のエラー診断・元データのID（必須166問）を絶対に削らない。第9〜14章（`B09〜B14`）の本文改訂・独立情報数学・`main` 統合・独立AI審査は明示承認まで触らない。

---

## 1. 今回の完了内容（第Ⅰ部＋第Ⅱ部UI統一確認）
- **① 旧教材リンク・言及の完全撤廃**（[remix_ui.js](docs/education/r8/recovery/remix_ui.js)）：
  - `stripLegacyRefsHtml` を追加し、第Ⅰ部本文・確認問題まとめ・`appendSupplement`（補足メモ・公式資料）のすべてから `旧教材` / `旧資料` へのリンクや案内文を削除（実内容のPython解説は保持）。第Ⅱ部9〜14章の上部案内も `第Ⅱ部のこの章は現在、初学者向けに順次改訂中です。` へ更新。
  - 全70ページ・全16補足ページの実ブラウザ検査で **`旧教材` / `旧資料` 残存 0件** を確認。
- **② 本編からの「補足投げ」禁止・修正**（[remix_ui.js](docs/education/r8/recovery/remix_ui.js) / [part1-stage2a.json](docs/education/r8/recovery/part1-stage2a.json) / [part1-stage2b.json](docs/education/r8/recovery/part1-stage2b.json)）：
  - 各小節内に自動挿入されていた `.r8-detail-links`（`さらに詳しく（任意）` 誘導ボックス）を削除。
  - 文章中で補足ページへ投げていた7か所（`data-flow`・`value`・`type`・`operator`・`return-value`・`method`・`nested-data`）を、その場で納得できる短い説明に書き換え。
  - 全70ページの実ブラウザ検査で **本文内 `.r8-detail-links` 0件・補足投げ表現 0件** を確認（章末問題ページの「補足学習を開く」ボタンと左目次の `n.補` はそのまま残して独立アクセス可能）。
- **③ 第Ⅰ部 任意問題の厳選**（[part1-optional-keep.json](docs/education/r8/recovery/part1-optional-keep.json) / [build_remix.py](docs/education/r8/recovery/build_remix.py) / [remix_ui.js](docs/education/r8/recovery/remix_ui.js)）：
  - **必須166問は100%維持**、元データ（`#data`）のIDも削除せず温存。
  - 重複した類似問題を整理し、コード読解・境界/罠・別観点を優先して、表示される任意問題を **492問 → 169問（65.7%整理）** へ厳選。全ページで初期状態は折りたたみ（`open=false`）。
- **④ 第Ⅰ部 全16章・全67項目の補足学習を独立した読み物に拡充**（[part1-supplements-v2.json](docs/education/r8/recovery/part1-supplements-v2.json) / [build_remix.py](docs/education/r8/recovery/build_remix.py) / [remix_ui.js](docs/education/r8/recovery/remix_ui.js) / [remix_ui.css](docs/education/r8/recovery/remix_ui.css)）：
  - 全67項目に初学者向けの導入・日常例・表・手順・よくある勘違いを整備し、既存の図解（15図）・実際のエラー診断（16件）・細かな仕様説明を**1件も削らず引き継ぎ**（ビルド後実画面プレーンテキスト **36,246字 → 63,709字、全項目で短縮0件**）。
  - 補足ページにもウェルカム導入文と折りたたみ式用語一覧を追加。目視で見つかった `C15`（CSVとJSON）の表重複整理、および表の左列の `CS/V`・`JSO/N` 途中改行防止＋スマホ横スクロール対応も完了。
- **⑤ 第Ⅱ部（`B01〜B08`）の問題UIと折りたたみ確認**：
  - 全8章とも第Ⅰ部と同一の問題画面（`buildExerciseCard`）・任意問題の初期折りたたみ（`B01`・`B02` の `details.remix-optional-bank` が `open=false`、`B03〜B08` は現時点で全6問が必須で未折りたたみ0件）であることを実ブラウザで確認。
  - ※ 第Ⅱ部 `B09〜B14` は現行の凍結保護範囲のため未改訂。

---

## 2. 最新の4区分ステータス
1. **制作保存**：`rebuild/r8`（`part1-supplements-v2.json` / `part1-optional-keep.json` / `part1-stage2a.json` / `part1-stage2b.json` / `build_remix.py` / `remix_ui.js` / `remix_ui.css` / `test_remix.py` / `HANDOFF.md` をコミット・プッシュ。正確なコミットIDは終了報告と `git log -1` を参照）。
2. **ビルド**：`/tmp/r8-build/python-yomu-remix.html`（`4,773,888` 文字、SHA256 `d9f7cb00784e41e31a310ae5bdafd3292f766cfeafd5b66f1bcbf00392dc7f98`）。`audit_part2_depth.py --chapters B01 B02 B03 B04 B05 B06 B07 B08` **全8章 PASS 100点**、`check_openings.py` **0/110**（第Ⅰ部）、辞書総数 **836語**。
3. **学習体験・検査**：
   - 実施済み：`check_lock.py` PASS、`test_remix.py` PASS（PC 1280px・スマホ 393px・第Ⅰ部70ページ・第Ⅱ部86ページ・補足16章）、全ページ自動監査（旧教材0件・本文内補足誘導0件・補足投げ文0件・開いたままの任意欄0件・必須166/任意169表示・補足67項目/15図/エラー診断16件/63,709字・第Ⅱ部`B01〜B08`UI不一致0件）、全16補足ページのスマホ393px横スクロール0件、スクショ目視（`p1-11` / `p1-115-opt` / `p1-supp-c01` / `p1-supp-c15-fixed` / `p1-supp-c01-393`）。
   - 未実施：外部CDN（Pyodide）経由の実ブラウザPython実行、利用者ご自身による試読確認。
   - **次の課題（未着手）**：第Ⅱ部第3〜8章（`B03〜B08`）の本文書き直し（現在は第Ⅰ部準拠UIのみ統一済み）。
4. **利用者に届く版**：**https://dontodor3.github.io/python-yomu/**（`gh-pages` へ公開済み）。`main` ブランチは未更新。

---

## 3. 推奨思考レベルと続行指示全文
- **推奨思考レベル**：読み味・表組みの細かな調整なら **中** ／ 第Ⅱ部第3章以降の書き直しなら **高**。
- **状況別A（第Ⅰ部や第Ⅱ部第1〜2章を読んで気になった点を直したいとき）**：
  > 確認用ページ（https://dontodor3.github.io/python-yomu/）を読んで気になった次の点を直してください：［ここに記入］。直したらビルド・確認・目視をして、確認用ページも自動更新し、`rebuild/r8` に保存してください。
- **状況別B（次は第Ⅱ部第3章を同じ基準で書き直したいとき）**：
  > 第Ⅱ部第1章・第2章と同じ基準で、次は第3章（Git・GitHub・変更履歴）をまとめて書き直してください（第Ⅰ部統一のまとまり構成・問題画面・未定義語なし・補足投げなし・独立補足ページ・旧教材リンクなし）。完了したら確認・目視・確認用ページ（https://dontodor3.github.io/python-yomu/）更新・`rebuild/r8` 保存まで行ってください（第9〜14章と `main` は触らないこと）。
