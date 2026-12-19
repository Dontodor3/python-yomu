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
## 2026-12-19 案A-②完了：全110通常節の突然スタート候補 0件 達成
- **仕組み**：`PYTHON_YOMU_EDITORIAL_GUIDE.md` §9 と `recovery/check_openings.py` を運用。
- **改稿累計（`recovery/remix-rep-revisions.json`：replacements 51件／insertions 104件、対象95節・専用SVG 55点）**：
  - 案A-①＋第6章（7fe3875・c68bad1）：`boundary`・`nested-if`・`short-circuit`（テスト平均点例追加）・`define`・`if-basic`・`boolean-logic`・`index`・`number-model`・`rounding`
  - 案A-②前半（416190f・20節）：`data-flow`〜`nested-data`
  - 案A-②後半（今回21節）：`choose-structure`・`object-model`・`hashable`・`token`・`assignment-symbol`・`failure-kinds`・`traceback`・`handle`・`validate`・`recursion`・`partition`・`assign-advanced`・`conditional-expression`・`comprehension`・`function-values`・`convert`・`format`・`class-purpose`・`instance`・`class-attributes`・`inheritance`（すべて「目的・接続 → 自然な具体例」2〜4文・全 `data-reviewed-term` 順序保全・非圧縮）
- **実検査**：`check_lock.py` 合格、`build_remix.py` 合格（95節適用・第Ⅱ部・数学凍結一致、3,150,139文字、SHA256 `732aa53308326a06227aa6c48968663d99e7ff8b68c3d3dd1d74fdfa14ff3141`）、`test_remix.py`（PC 1280px/スマホ393px）合格、`check_openings.py --max-flagged 0` で **0 / 110節** 達成。`preview/index.html` 更新済み。
- **次工程（選択肢）**：①利用者の学習・試読で気になる箇所のまとめ修正（保留中：`arith`/`rounding`数直線・`#`コメント方針・短縮経路表示案内） ②公開前独立AI審査に渡す固定候補ブリーフ整理。
- 第Ⅱ部・情報数学の制作、正式公開、main統合、制作中独立AI審査、追加課金は引き続き禁止。
