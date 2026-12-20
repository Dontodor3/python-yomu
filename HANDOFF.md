# R8第Ⅰ部｜制作終了確定（2026-12-20）
正本 rebuild/r8。利用者の今回限りの最終独立教育審査を完了し、第Ⅰ部制作終了を確定。固定教材候補 0974674dafa91bfb6f739d1f1f5f7a14c98e2a81、HTML SHA256 ff0865682708c701e2e2ce2f80a50215c588de32e2954857b026e6ed10a47ea3。正式公開・main統合・第Ⅱ部/情報数学制作・ロック変更は禁止。RECOVERY-LOCK PART_I_AUTHORIZEDは変更しない。
- 最終記録：docs/education/r8/reviews/part1-final-independent-0974674.md。M06-R制御構造の行解説、I03-R CSV物理行番号、M07-R参照資料表示の3群全解消。限定対象に具体的重大欠陥なし。前回の16群限定解消と著者点検・機械証拠を保全。
- 最新CI 50586506917 両ジョブ成功（preserve 156090824964、comparison 156090893353）。checkout・BUILTハッシュとLibrary固定HTML実バイト一致。ロック・凍結・8境界+デモ・トレース・新規3群回帰・PC1280/スマホ393・129/129節到達・70/70移動成功。通常70ページ658問必須166、短縮51ページ465問必須108。
- 未確認I07/I08/I11/I15、全意味評価、人間試読は全面合格とはしないが、それだけで工程延長しない。独立ブラウザ再実行はせず既存実CIを使用。
## 終了・公開準備（2026-12-20）
今回で独立AI審査・限定再審査・最終再審査を終了。今後一切行わない。
- **正式公開ブランチ配備済み（`main` 未統合・従来版保全）**：利用者の正式公開承認に基づき、固定候補 `0974674` から生成したHTML（SHA256 `ff0865682708c701e2e2ce2f80a50215c588de32e2954857b026e6ed10a47ea3` 実バイト一致確認済み）を **`origin/gh-pages`（`78ff87a`）** の `/r8-part1/index.html` へ配備し、ルート `/` には従来の公開版（`index.html`＋`site/` 資産）をそのまま保全。
- **公開予定URL（PC・スマホ共通）**：`https://dontodor3.github.io/python-yomu/r8-part1/`（従来版：`https://dontodor3.github.io/python-yomu/`）
- **残りの1操作（GitHub Web設定）**：現在 Pages の配信元が GitHub Actions（`main` の `pages.yml`）のままのため、GitHub の `Settings → Pages → Build and deployment` で Source を `Deploy from a branch`、Branch を `gh-pages` / `/ (root)` に切り替えて保存すると反映される（本環境からGitHub設定APIは操作不可）。第Ⅰ部教材本文・第Ⅱ部・情報数学・`main`・`RECOVERY-LOCK.json` は未変更。
