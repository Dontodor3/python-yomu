# 変更履歴

## v9.2 / 公開設定版2（2026-12-12）

- 通常ChatGPTから小さなファイルだけを編集できるように、節・用語・実行例・図解を `src/` に分割。
- GitHub Actionsで既存形式の単独HTMLを自動生成する。生成HTMLを直接編集しない。
- 分割前後で教材・辞典・実行例・図解の全データが一致し、CSS・JavaScript・Workerが文字列一致することを確認。
- 公開設定版1の変更後自動公開・外部検証は [Actions実行2](https://github.com/Dontodor3/python-yomu/actions/runs/48896441480) で成功。
- 最終の分割ソース構成も [Actions実行3](https://github.com/Dontodor3/python-yomu/actions/runs/48897268001) で公開前検証・公開・外部検証の全ジョブに成功。公開HTMLのバイト一致と公開設定版2を確認。

## v9.2 / 公開設定版1（2026-12-12）

- GitHub `Dontodor3/python-yomu` の `main` にソースを登録。
- 初回のGitHub Actions検証とPages公開に成功。公開URLは https://dontodor3.github.io/python-yomu/ 。
- 公開HTMLが登録ソースとバイト単位で一致することを外部から確認。
- `version.json` を追加し、変更後の再公開と公開版の一致を自動検証する。
- Markdown運用文書だけの変更では再公開しないように設定。

## v9.2 — GitHub Pages移行準備（2026-12-11）

- 公開中のv9.2から全61節・辞典165語・実行例107件を取得。
- 教材・図解・実行Workerのデータブロックは取得元と完全一致。
- 配信元固有のオーバーレイ、メタ情報、アイコン参照、Firebase設定を移行対象から除外。
- noindex・robots.txt、教育設計基準、回帰テスト、検証後の自動公開を追加。
- 学習記録の形式・キー・節IDを維持。GitHubへの登録・公開はまだ未完了。
- 回帰検証で発見した、最初の節のURLを再読み込みすると本文が空になる既存のルーティング不具合を修正。未描画時は同じ節番号でも描画する。
