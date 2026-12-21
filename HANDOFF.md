# R8第Ⅰ部｜制作終了確定（2026-12-20）
正本 rebuild/r8。利用者の今回限りの最終独立教育審査を完了し、第Ⅰ部制作終了を確定。固定教材候補 0974674dafa91bfb6f739d1f1f5f7a14c98e2a81、HTML SHA256 ff0865682708c701e2e2ce2f80a50215c588de32e2954857b026e6ed10a47ea3。正式公開・main統合・第Ⅱ部/情報数学制作・ロック変更は禁止。RECOVERY-LOCK PART_I_AUTHORIZEDは変更しない。
- 最終記録：docs/education/r8/reviews/part1-final-independent-0974674.md。M06-R制御構造の行解説、I03-R CSV物理行番号、M07-R参照資料表示の3群全解消。限定対象に具体的重大欠陥なし。前回の16群限定解消と著者点検・機械証拠を保全。
- 最新CI 50586506917 両ジョブ成功（preserve 156090824964、comparison 156090893353）。checkout・BUILTハッシュとLibrary固定HTML実バイト一致。ロック・凍結・8境界+デモ・トレース・新規3群回帰・PC1280/スマホ393・129/129節到達・70/70移動成功。通常70ページ658問必須166、短縮51ページ465問必須108。
- 未確認I07/I08/I11/I15、全意味評価、人間試読は全面合格とはしないが、それだけで工程延長しない。独立ブラウザ再実行はせず既存実CIを使用。
## 終了・公開準備（2026-12-20）
今回で独立AI審査・限定再審査・最終再審査を終了。今後一切行わない。
- **冒頭導入の全節点検・27節一括改稿と再発防止検査強化（2026-12-20）**：利用者の試読指摘を受け、第Ⅰ部通常節110節の冒頭を全件点検し、唐突に具体例から始まっていた27節（`text-ops`, `loop-control`, `nested-loop`, `tuple`, `identity`, `copy`, `args-object`, `typing`, `decompose`, `scope`, `arguments`, `defaults`, `effects`, `lines`, `expression-statement`, `eval-order`, `debug`, `raise-cleanup`, `test-oracle`, `assertion`, `composition`, `module`, `csv`, `json`, `multi-file-check`, `operator`, `dataclass`）を「目的・前の節との接続 → 自然な具体例」へ改稿。あわせて `docs/education/r8/recovery/check_openings.py` の誤免除（「関数を」「Pythonでは」等）を撤廃し、`build_remix.py` の `expected_changed` に `lines` を追加して再発防止を機械検査化。最新HTML SHA256: `0f4d25aa9b680d758f4feab06867af36347f5876961a5a960b45bef1eb225e00`。
- **正式公開ブランチ配備済み（`main` 未統合・従来版保全）**：最新HTML（SHA256 `0f4d25aa9b680d758f4feab06867af36347f5876961a5a960b45bef1eb225e00`）を **`origin/gh-pages`** の `/r8-part1/index.html` へ配備し、ルート `/` には従来の公開版（`index.html`＋`site/` 資産）をそのまま保全。
- **公開予定URL（PC・スマホ共通）**：`https://dontodor3.github.io/python-yomu/r8-part1/`（従来版：`https://dontodor3.github.io/python-yomu/`）
- **残りの1操作（GitHub Web設定）**：現在 Pages の配信元が GitHub Actions（`main` の `pages.yml`）のままのため、GitHub の `Settings → Pages → Build and deployment` で Source を `Deploy from a branch`、Branch を `gh-pages` / `/ (root)` に切り替えて保存すると反映される（本環境からGitHub設定APIは操作不可）。第Ⅰ部教材本文・第Ⅱ部・情報数学・`main`・`RECOVERY-LOCK.json` は未変更。

## 用語辞典・ページ初出リンク一括改訂（2026-12-21）
利用者承認により第Ⅰ部の本文理解を補う28語を追加（既存734→762カード、全体共通辞典）。十六進法は既存カードを保持し、十六進数・16進数・16進法等の表記も接続。辞典全登録語を候補とし、各表示ページで初出のみリンク、見出し・コードブロック・操作UIを除外。曖昧な語は原則機械照合し、明らかに別の意味のみ除外。既存原稿・演習・ID・第Ⅱ部/数学・ロック・main変更なし。ソースは recovery/remix_ui.js、extra-term-data.json、回帰検査 test_remix.py。公開用固定HTMLと同じ変更をgh-pagesの/r8-part1/index.htmlに反映する（従来版保全、Pages設定は変更しない）。JS構文検査は成功。ローカルChromium本体不在のため実ブラウザ検査はCIに委ねる。CI未確認。独立教育審査なし。次は試読、具体的な誤リンク等の修正のみ（推奨思考レベル低）。

- 公開画面の1.1で部・章の案内文が本文の「データ」「処理」の初出を先に消費することを確認。本文（#lesson-prose）を先に走査し、導入・案内は本文に出ていない語だけリンクする。1.1本文の両語のリンクを回帰条件に追加。

## 試読による任意補足・FAQ・操作図解・操作改善（2026-12-21）
- 利用者の指示により第Ⅰ部の補足学習16ページ、49項目・本文FAQ36項目、旧73種の操作図解、新規36種を追加。通常経路70ページ・129節・658問（必須166）を維持。短縮経路を廃止し、固定ヘッダーに前後移動を追加。
- 説明・実装・根拠・検査境界：docs/education/r8/recovery/part1-enrichment.md。追加資料・描画はpart1-enrichment.json、remix_ui.js/css、build_remix.pyで再生成可能。
- 実ブラウザ回帰テストを更新。構文・対応先・後半ページの操作図解カバレッジを検査済み。ローカルChromium実体がないため実ブラウザ検査はCI待ち。第Ⅱ部・情報数学・旧公開ルート・main・ロックは変更しない。審査工程追加なし。

- 公開版の実ブラウザで第1章補足・直接URL/再読み込み・用語カード、旧第2章図解切替、再帰・CSVレコードの段階表示、スクロール中のヘッダー移動を確認。CI 50732695809 のロック検査は成功、比較ジョブは既存本文の「比較演算子」汎用カード優先で回帰テストが停止したため表示側を修正。旧初期章の写真・個数・2ビット操作図解3種も復元し、写真の日付並べ替えの新図解を現行本文に合わせた。再CI待ち。
