# 移行作業の引き継ぎ（構築途中）

2026-12-11時点。GitHubへの公開が完了したと誤認しないこと。

| 項目 | 状態 |
| --- | --- |
| 元教材 | https://python-cctmxc.v2.appdeploy.ai/ の公開中v9.2を取得済み。元サイトは変更していない |
| GitHub所有者 | 接続済みアカウント Dontodor3（ツールで確認） |
| 専用リポジトリ | 未作成。候補名 `python-yomu` |
| 更新ブランチ | ローカル `main` を作成済み |
| 公開サイトの実際の固定URL | まだ未発行。推測URLを公開済みとして扱わない |
| GitHubリポジトリURL | まだ未作成 |
| 教材ソース | `site/index.html`。他の構成と更新手順はREADME参照 |
| 自動化 | workflowファイル作成済み。GitHub Actions上の稼働・自動公開は未検証 |
| 公開範囲 | 指示されたGitHub Free + 公開リポジトリ + 公開Pagesを予定 |
| 検索抑制 | robots.txtとmeta noindexを追加済み。非公開化ではない |
| 本人の記録 | 取得していない。公開ソースには含めない |

## 本人操作が必要な箇所

GitHub連携の `get_user_login` は成功したが、`list_installations` は空だった。公式GitHub新規リポジトリ画面もログイン要求になった。ブラウザーで本人がログインした後、作成・Pages設定を続ける。パスワード・トークンは会話に記載しない。

必要に応じて、公式連携管理画面 `https://github.com/apps/chatgpt-codex-connector/installations/select_target` で作成した教材リポジトリだけを連携対象に追加してもらう。API操作で実際にアクセスできることを再確認する。権限承認は本人が行う。

## 残りの工程

1. 専用の公開リポジトリを作成し、`main` に教材と設定を登録する。
2. GitHub PagesのSourceをGitHub Actionsにする。既定ブランチをmainにする。
3. 初回Actionsの検証・公開・公開版検証を最後まで確認し、失敗は原因を直す。
4. 小さな変更コミットを追加し、変更後の自動公開と固定URL維持を実際に確認する。
5. 実在する公開URL・リポジトリURL・実行結果を本ファイルとCHANGELOGに記入する。
6. 本人の通常ChatGPTで利用できる書き込み機能と権限を確認する。このチャットに書き込みツールがある事実だけで別画面での利用を保証しない。

## 検証記録

`test-results/results.json` とスクリーンショットはローカル検証の証拠。合成記録を含むためgitから除外している。全体の合格状態は `passed` がtrueであることを確認する。最終結果を `VALIDATION.md` にまとめる。公開後のCI証拠はActionsのartifactと実行URLに残す。

## 無料条件・依存

GitHub Freeの公開Pages・公開リポジトリの標準Ubuntu Actionsランナーを使用する予定。GitHubの提供条件に従い、永続無料を保証しない。Pyodide 0.27.7はjsDelivrへ依存する。通常ChatGPT自体の利用条件・機能提供は別。本人限定代替案Cloudflare Pages + Accessは調査のみで導入していない。料金・制限・認証方式・参考URLはREADME参照。
