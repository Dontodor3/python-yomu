# 通常ChatGPTへの引き継ぎ

2026-12-12。公開とGitHub連携による変更後の自動再公開を実行済み。

| 項目 | 実際の構成 |
| --- | --- |
| 固定公開URL | https://dontodor3.github.io/python-yomu/ |
| GitHub | https://github.com/Dontodor3/python-yomu |
| リポジトリ・更新ブランチ | `Dontodor3/python-yomu` / `main` |
| 教材 | Pythonを読む v12.0.1。Python本編84節・独立情報数学17節・辞典239語・実行例248件 |
| 編集するソース | `src/lessons/<節ID>.json`, `src/terms/<用語ID>.json`, `src/examples/<節ID>.json`, `src/diagrams/<図解ID>.json` |
| 共通実装・順序 | `src/catalog.json`, `src/shell.html`, `src/style.css`, `src/js/`, `src/worker.js` |
| 公開ファイル | `scripts/build.py` が `site/index.html` を生成。生成HTMLは直接編集・コミットしない |
| 版と履歴 | 画面にv12.0.1、`site/version.json` に教材版と公開設定版、CHANGELOGとGit履歴に変更を記録 |
| 教育基準 | `AGENTS.md` に依頼された恒久的基準を保存済み |
| 公開範囲 | 公開リポジトリ＋誰でも閲覧可能な公開サイト |
| 検索抑制 | meta noindex等＋robots.txt。非公開化ではなく、GitHubの公開ソース自体の検索掲載も防げない |

## 更新と公開

通常ChatGPTのGitHub連携で対象の小さなファイルを作成・更新し、mainへコミットする。GitHub Actionsが自動生成 → 回帰テスト → 成功した成果物だけをPagesへ公開 → 外部から公開URLを再検証する。教材・生成処理・テスト・workflowの変更で動作し、Markdown運用文書だけの変更では再公開しない。

PCの常時起動、ローカルサーバー、ファイルのダウンロード、手動アップロード、毎回のCodex起動は更新・公開の仕組みに不要。公開前テストに失敗した版は公開しない。公開後テストの失敗はActionsで通知されるが、自動ロールバックは構成していない。

## 次回の依頼文

> GitHubのDontodor3/python-yomuのmainを読み、AGENTS.mdに従って、○節を改善してください。src/lessons/の該当JSONと関連する用語・図解・演習・実行例を更新してください。既存IDと学習記録形式を保ち、src/shell.htmlの版表示、site/version.json、CHANGELOG.mdを更新してコミットし、Actionsの公開後検証まで確認してください。生成HTMLの直接編集やPC操作は前提にしないでください。

## ChatGPTの権限

公式GitHub連携を当リポジトリだけに限定して本人が承認済み。実際に連携APIからtree・commit・mainを更新し、自動公開された。通常の本文更新にはContents書き込み、workflow変更にはWorkflows書き込み、結果確認にはActions読み取りが必要。初期設定は完了しており、今後の本文更新に管理権限や個人トークンの提示は不要。

別の通常ChatGPT会話で書き込みアクションが利用できるかは、プラン・画面・管理者設定による。その別画面での実動作は未検証。読み取り専用接続では更新できず、GitHub側の許可だけで未提供のChatGPT機能を追加することはできない。

## 過去版への復元

過去版のファイルまたはtreeを使い、現在のmainを親とする復元コミットを作成する。force pushで履歴を消す必要はない。復元もテスト後に同じURLへ自動公開される。実際の復元操作そのものは未検証。

## 検証証拠

- [初回公開・公開後検証に成功](https://github.com/Dontodor3/python-yomu/actions/runs/48895868415)
- [変更後の自動再公開・固定URL維持・公開後検証に成功](https://github.com/Dontodor3/python-yomu/actions/runs/48896441480)
- [最終の分割ソース構成も、公開前検証・公開・公開後検証の全ジョブに成功](https://github.com/Dontodor3/python-yomu/actions/runs/48897268001)。最終公開HTMLが生成物とバイト単位で一致し、公開設定版2であることも外部から確認済み。

検証項目別の結果と未検証事項はVALIDATION.md参照。Actionsのartifactに合成記録による検証JSONと6画面幅のスクリーンショットを7日間保存する。本人の学習記録は使用していない。

## 無料条件と依存

GitHub Freeの公開Pagesと公開リポジトリの標準Ubuntu Actionsランナーを使用。有料プラン・有料ランナー・独自ドメイン・従量課金契約・新たな外部サービスは導入していない。Pagesは公開サイズ1GB、帯域は月100GBのソフト上限等がある。将来の料金・仕様・提供継続は保証できない。Python実行はPyodide 0.27.7とjsDelivr CDNに依存する。通常ChatGPTの利用条件は別。

本人限定の候補Cloudflare Pages + Accessは調査のみで、未導入。無料枠・認証方式・制限・更新条件・依存関係・参考資料はREADMEに記載した。現在のサイトは非公開ではない。

## 学習記録と残存事項

元のAppDeployサイト https://python-cctmxc.v2.appdeploy.ai/ は変更・削除していない。本人の学習記録・私的会話・認証情報を教材ソースへ登録していない。

記録は各ブラウザーのlocalStorageに保存し、自動同期はない。旧サイトと新サイトは異なるオリジンなので、旧記録を移す場合のみ本人が旧サイトで書き出し、新サイトで読み込む。ブラウザーの隔離を越えて自動取得する構成ではない。

実機iOS Safari・Android Chrome、別の通常ChatGPT画面での書き込み、過去版への実際の復元は未検証。248件の実行例は公開前・公開後の自動検証対象である。全教材の教育上の正しさを新規に監査したものではない。

