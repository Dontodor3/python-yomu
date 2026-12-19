# R8 第Ⅰ部制作｜2026-12-18
正本 rebuild/r8。利用者がv7基準で第Ⅰ部限定解除を明示承認。RECOVERY-LOCK.jsonのPART_I_AUTHORIZEDが旧LOCKED・代表限定記述に優先。第Ⅱ部・数学・正式公開・main統合禁止。B・H1・M2・P2、独立AI審査は制作中ゼロ。
## A01〜A04 v9 著者改訂済み
候補 786c02a55b9d42089fd61450e4c636fe41df4357。固定R7の章番号で試読 Python-R8-reading-v9.html。v7の詳細35語、v8の第2・4章95問の導出と既存検査（50305894325）を再利用。詳細93語追加で128語。第2章末の6と8の取り違えと用紙の単位を修正。選択肢別に66件を補強。6表の直前に読む順序と判断基準を補った。
recovery/walkthrough.json は同じコードを共用。空行を含む元の行番号で非空行を説明。本文複数行84例、演習48問49例。予測欄で先出しせず、結果・回答後に開閉。単一行は既存の解説を利用。次の範囲を追加する際は対象IDで拡張し、先頭27節用の検査を保全。choice-notes.json はstable_id/問/択（0始まり）。
v8との照合で27節173問519択の問題文、選択肢、採点指定、コードと図を保持。28節目以降のレッスンデータ一致。Nodeの模擬画面で回答前に行解説なし、回答後48問49例の行数一致。全図の教育評価、人間試読は未判定。独立AI審査なし。
初回50310953274は入れ子のsummaryを区別できず停止。検査のみ修正した5533fc3でCI 50311316167両ジョブ成功。393/1280幅で詳細128語、本文84例と演習48問49例の開閉、回答前の非表示、95問284択と復習往復を確認。教材は初回と同じ。初回生成HTMLのIDは17232682673、ローカルと同一 SHA256 61888bb85fc05441899a7bc52fe6a69cd2644cd15e79c64c58a3fd948062c152。
## A05〜A08 v10 著者改訂
固定R7とv9から37節176問528択を改訂。recovery/a05-a08-feedback.jsonに全176問の具体的な正答導出（誤答固有の既存注記も保持）。a05-a08-body.jsonは12節18か所の前提・記法・実行過程補足。追加辞典詳細21語、累計149語。章末56問の復習先はbuild_comparison.pyのLATER_REVIEWを参照。A01〜04のガイド84例・48問49例と既存説明、対象外278レッスン全データ、問題文・選択肢・採点・図・コード本文を保全。第Ⅱ部・数学は固定ハッシュの照合成功。ローカルWindows headless Chromium（393/1280幅）でtest_comparison.py全項目（A05〜08代表回答・復習往復を含む）を通過。正式ハッシュ照合はLinux CI側を基準とする。
## A09〜A12 v11 著者改訂
固定R7とv10から30節155問を改訂（5ed6196）。Linux CI 50425442812 両ジョブ成功（HTML 17283737434／ブラウザ証拠 17283339456）。v10（151233f）CI 50387290131成功。
## A13〜A16 v12 著者改訂（第Ⅰ部全129節一括改訂完了）
固定R7とv11から35節154問を改訂（07b8398）。Linux CI 50426277313 両ジョブ成功（HTML 17284082720）。
## 2026-12-19 強化版リミックス v9（計67節・専用SVG 41点）
`docs/education/r8/recovery/PYTHON_YOMU_EDITORIAL_GUIDE.md`（参照はAGENTS.md）に従い、薄い・図0件の第Ⅰ部通常8節を実質強化。
- 強化累計 **67節・専用SVG 41点**（`recovery/remix-rep-revisions.json`）：
  - v1（3d13f7f）：`sharing`・`short-circuit`・`defaults`・`class-attributes`・`json`（SVG 3点）
  - v2（17e2c2b）：`symbols`・`while-loop`・`ai-test`・`partition`・`nested-loop`・`import-execution`（SVG 4点＋末尾開閉式用語一覧UI）
  - v3（720625f）：`identity`・`count-filter`・`module`・`accumulate`・`class-method`・`loop-control`・`typing`・`inheritance`（SVG 5点・比較表3点）
  - v4（a089a0b）：`docs-api`・`args-object`・`format`・`convert`・`for-items`・`boolean-logic`・`nested-if`・`regex`（SVG 4点・比較表4点）
  - v5（42041dd）：`scope`・`recursion`・`comprehension`・`lazy`・`raise-cleanup`・`csv`・`file-errors`・`dataclass`（SVG 5点・比較表3点）
  - v6（31860ef）：`if-basic`・`index`・`expression-statement`・`dictionary`・`hashable`・`validate`・`annotations`・`composition`（SVG 5点・比較表3点）
  - v7（31e88a5）：`range`・`assertion`・`test-oracle`・`arguments`・`conditional-expression`・`slice`・`handle`・`file-io`（SVG 5点・比較表3点）
  - v8（7b09a71）：`function-values`・`tuple`・`class-purpose`・`object-model`・`standard-tools`・`failure-kinds`・`automation-mini`・`boundary`（SVG 5点・比較表3点）
  - v9（今回）：`iteration`（1リスト×2イテレータ独立位置SVG）・`with-file`（手動`close`vs`with`比較表）・`instance`（生成→`__init__`→束縛3段階SVG）・`traceback`（下から上へ読む3ステップSVG）・`truthiness`（falsy値/誤解しやすいtruthy値表）・`compare`（`available = stock == 5`分担SVG）・`assignment-symbol`（`=`3文脈と`==`比較表）・`eval-order`（評価順序vs優先順位2軸SVG）
- 実検査：`check_lock.py` 合格、`build_remix.py` 合格（第Ⅱ部・数学凍結一致、単独HTML `python-yomu-remix.html` 3,105,814文字、SHA256 `fc230dd0fa1f0f597db4301462418dcc59c0176d00e8430eb946deeeeb03bb11`）。`test_remix.py`（file://・PC 1280px/スマホ393px）合格（67節・41 SVG・末尾用語一覧・220語・復習往復・内部名0）。新規SVG 5点すべて一発で崩れ・重なりなし。
- 未確認：利用者の最新試読、Linux CI結果、残りの未強化第Ⅰ部節（通常節43節＋章末チェック節等）への横展開、公開前独立AI審査（方針Bで制作中は未実施）。
## 次工程
残る薄い第Ⅰ部通常節（`effects`, `rounding` 等）から優先6〜8節を同じ基準で実質強化する。定型手順で安定運用中のため次回推奨思考レベルは **中**。第Ⅱ部・情報数学・正式公開・main統合・制作中独立AI審査は引き続き禁止。
R8を再開してください。Dontodor3/python-yomu の rebuild/r8 最新HANDOFFと docs/education/r8/recovery/PYTHON_YOMU_EDITORIAL_GUIDE.md（該当項目のみ）に従い、次の薄い第Ⅰ部通常節（章末チェック節を除く未強化節：effects、rounding 等から優先6〜8節）を継承＋強化＋新規図解／比較表で実質改稿してください。build_remix.pyとtest_remix.pyでPC・スマホ実画面を確認し、目視で図解・レイアウト崩れがないことも確認してからGitHubに保存してください。第Ⅱ部・情報数学の制作、正式公開、main統合、制作中独立AI審査、追加課金は禁止です。終了時に改善内容・試読ファイル場所・検査結果・未確認事項・容量節約を踏まえた推奨思考レベル・続行指示全文を明記してください。
