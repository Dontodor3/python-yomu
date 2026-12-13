# Pythonを読む v13.14

Python本編96節（第1〜8章）、独立情報数学17節、共通辞典263語、実行例299件。

公開サイト: https://dontodor3.github.io/python-yomu/

リポジトリ: https://github.com/Dontodor3/python-yomu （更新対象: `main`）

通常ChatGPTへの引き継ぎと制限事項は [DEPLOYMENT.md](DEPLOYMENT.md)、検証結果は [VALIDATION.md](VALIDATION.md)。

## Codexへの引継ぎ（最優先）

[作業計画・引継ぎ](docs/education/codex-handoff.md) ／ [失敗事例](docs/education/failure-cases.md) ／ [記号の基礎設計](docs/education/symbol-foundations.md) ／ [履歴保存規約](docs/education/history-policy.md)

## 教育設計と監査

- [恒久フィードバック台帳](docs/education/feedback-register.md)
- [教育研究台帳](docs/education/research-register.md)
- [学習者目線の監査手順](docs/education/review-protocol.md)
- [章・節ごとの監査記録](docs/education/audit-register.md)

## ソース

- `src/lessons/<節ID>.json`: 節ごとの本文・演習・解説。例: `src/lessons/2.5.2.json`。
- `src/terms/<用語ID>.json`: 用語ごとの定義・分類・図解・関連語。
- `src/examples/<節ID>.json`: 節ごとの実行例。例の総数299件。
- `src/diagrams/<図解ID>.json`: 第3〜8章の操作例データ。
- `src/catalog.json`: 節・用語・例・図解の順序とJavaScript断片の連結順。既存IDを変えない。
- `src/style.css`, `src/worker.js`, `src/js/01.js`〜`08.js`, `src/shell.html`: 既存の表示・実行処理。JavaScript断片はbuild時に番号順で連結するため、単独のスクリプトではない。
- `scripts/build.py`: 上記を単独HTML `site/index.html` に組み立てる。生成HTMLを直接編集・コミットしない。管理用ソースは `src/` に一元化する。
- `site/manifest.json` / `site/sw.js`: ホーム画面用設定とキャッシュしないWorker。古い教材をキャッシュして更新を妨げない。
- `site/robots.txt`: クロール抑制。HTMLにもnoindex。非公開化や閲覧制限ではない。
- `site/version.json`: 教材バージョンと公開設定の版。公開後のテストでリポジトリの値と一致することを確認する。
- `AGENTS.md`: 恒久的な教育・保守基準。ChatGPTからも更新前に必ず読む。
- `baseline.json`: 取得元URL・SHA256・既存節ID・辞典ID・実行例件数。元データのハッシュは取得時点の監査用で、今後の本文改善を妨げない。
- `tests/regression.py`: 実ブラウザーと実Pyodideを使う回帰検証。
- `.github/workflows/pages.yml`: 検証 → Pages公開 → 外部から公開版検証。

## 更新の流れ

`main` への教材・テスト・workflow更新をGitHub Actionsが検出し、標準Ubuntuランナーでテストする。成功した `site/` だけをPagesへ公開し、公開URLでも再検証する。PRでは検証だけを行う。運用説明などのMarkdown文書だけの変更では再公開しない。実行例のPythonはPyodide 0.27.7をjsDelivrから利用するためCDN障害時には検証も失敗し、その版は公開されない。PCの常時起動は不要。

GitHubの公開リポジトリ名やアカウント名を変えなければ、PagesのURLを保って更新できる。無料サービスの将来の仕様・料金・提供継続は保証されない。

教材変更時は画面表示と `site/version.json` のバージョン、CHANGELOGを更新する。過去版へ戻す場合はGitHub上で該当コミットをrevertし、`main` に戻し用コミットを作る。テスト後に同じURLへ再公開される。履歴を消すforce pushは使わない。

## ChatGPTへの依頼例

「Dontodor3/python-yomu のmainをGitHub連携で読み、AGENTS.mdに従って、src/lessons/2.5.2.jsonの説明を改善してください。必要な用語・図解・演習も照合し、既存IDと保存形式を保ち、画面・site/version.jsonのバージョンとCHANGELOGを更新してコミットし、Actionsの公開検証結果も確認してください。PCやCodexの起動は前提にしないでください。」

ChatGPTのGitHubアプリで当リポジトリへのアクセスとファイル作成・更新／コミットの書き込みアクションが利用可能であることが必要。読み取り専用接続では更新できない。利用できる機能はプラン・画面・管理者設定による。初期のPages設定には管理権限、workflowファイルの変更にはWorkflows書き込み権限が必要になる場合がある。通常の本文更新に管理権限や個人トークンを渡す必要はない。

## プライバシー

公開ソースと教材は誰でも閲覧・複製できる。検索登録抑制はアクセス制御ではない。教材にログイン機構・サーバー側の個人学習記録保存・端末間同期はない。学習記録は利用中ブラウザーのlocalStorageにのみ保存される。

AppDeployとPagesは別のオリジンなので、既存の学習記録は自動では移らない。必要な場合に限り、旧サイトの「学習記録 → 記録を書き出す」と新サイトの「記録を読み込む」を本人が行う。ブラウザーの制約上、GitHubや第三者が旧オリジンの記録を取得することはできない。記録JSONをリポジトリへコミットしない。

## 検証方法

```sh
pip install -r requirements-test.txt
python -m playwright install --with-deps chromium
python tests/regression.py
python tests/regression.py --url https://実際の公開URL/
```

ローカルでのテスト時だけ一時HTTPサーバーを自動起動する。本番の運用・更新には不要。Windowsではインストール済みChromeを使う。合成テスト記録とスクリーンショットは `test-results/` に保存し、ソース管理から除外する。

## 無料条件・代替方式

2026-12-12確認。GitHub FreeのPagesは公開リポジトリで利用できる。公開サイズ1GB、帯域は月100GBのソフト上限。公開リポジトリの標準GitHub Actionsランナーは無料。本構成は有料ランナー・独自ドメイン・外部バックエンドを使わない。

- https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits
- https://docs.github.com/en/actions/concepts/billing-and-usage
- https://help.openai.com/en/articles/11145903-connecting-github-to-chatgpt

本人限定の候補はCloudflare Pages + Access。Zero Trust Freeは50ユーザーまでの無料枠があり、本人メールへのワンタイムPIN等でサーバー側認証を構成できる。GitHub連携で更新でき、Pages Freeは月500ビルド、同時1ビルド、1ビルド20分等の制限がある。Free選択でも初期設定で支払方法の登録が必要になる場合があるため、登録・契約は自動では行わない。プレビュー保護だけでは本番pages.devは保護されないため、本番ホストとプレビューの双方にAccessを適用して直接URLでの迂回も検証する必要がある。ソースも非公開にするならprivateリポジトリが必要。Cloudflareアカウント・メール配信・Access・GitHub連携への依存が増える。新サービスの導入と公開範囲変更の承認を受けていないため導入していない。

- https://www.cloudflare.com/plans/zero-trust-services/
- https://developers.cloudflare.com/changelog/post/2026-11-25-activate-pay-as-you-go-cli-mcp/
- https://developers.cloudflare.com/pages/platform/limits/
- https://developers.cloudflare.com/pages/platform/known-issues/
- https://developers.cloudflare.com/cloudflare-one/identity/one-time-pin/
