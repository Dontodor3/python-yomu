# Pythonを読む — R7 実行チャット6：暫定完成
2026-12-17 暫定閲覧版を固定。原稿 commit 00e94a2f8b86f4c876beb07f604d48793de05291（rebuild/r7-whole-correction-8062eb2）。全28章202節、966問（必須765）、旧96節、数学17節。正本の既内部承認8062eb2/063877dfと公開版は変更しない。
## 結合証拠
- 独立教育審査：review/r7-whole-final-00e94a2 commit 61f913c7bebf8cd3f6434b338bd52790cf5f6737 / docs/education/r7/reviews/whole-final-independent-00e94a2.json blob15817f6febd08824dcf8647a6baaed807a39d69f。202合格（140再利用、58間接確認、4修正確認）、保留・不合格0。
- 機械検査：CI49970558871 job154027496709 全26工程成功、実ログ確認、artifact17079540546 3546667 bytes SHA256 e77b8f63ecfc33730f86b6e3df055dccced9202785175072bc1e4b09c2bbe227、92ファイルCRC一致。旧ZIPも再照合。
- 全202指紋照合済み。前候補との差は直接4節・一段依存8節、190節不変。正本指紋との比較は195変化・7不変。実HTMLの315節の順序・ID一致、直接4節の対象フィールドのみ変化、他のJSON・コード不変。480モデル検査。
- 結合証拠と全202指紋：docs/education/r7/reviews/whole-final-preview-00e94a2.json blob d0b40d54eddb533812f2d3c0552645cedb668545。PROGRESSの既承認行は保全し、暫定版を別欄に記録。
## 閲覧と保存
https://github.com/Dontodor3/python-yomu/actions/runs/49970558871/artifacts/17079540546 （期限2026-12-31 04:04:07 UTC）。ZIP内 r3-build/index.html（4212777 bytes、SHA256 93f3f8e887641f654378f8a05385ba97c7f62c4cf7596331f61802661927fe34）。実行チャット6で同一HTMLとZIPを利用者に提供。期限後も原稿固定commitと隔離ビルド手順、結合証拠から再生成可能。正式公開/mainマージはしていない。
## 残課題・次の判断
既知重大欠陥の差戻しなし。用語未分類3743群は欠陥数ではない。旧96節の主要説明比較済み、全76操作/全図/全演習の教育的等価、人間試読、物理端末、実Pyodideは未確認。Node.js 20非推奨警告は今回の失敗ではない。暫定完成を区切りとし、利用者の閲覧・新しい改訂指示がなければ新規監査ループへ戻らない。正式公開は別承認、Codex休止、定期通知なし。個別校正や技術作業を利用者に委ねない。
