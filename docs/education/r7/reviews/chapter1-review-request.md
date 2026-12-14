# 独立教育審査担当への依頼（第1章）
新しいチャットまたは独立したAIセッションで実行する。作業ブランチは Dontodor3/python-yomu の rebuild/r7。最初に現在のコミットを確認し、AGENTS.md と docs/education/r7/WORKFLOW.md を読む。著者の評価を合格根拠にせず、第1章の実本文 src/redesign-r3/chapter1.json と全設問・詳細・図を読む。docs/education/r7/assets/chapter1.md、r6-run-assets.md、baselines/chapter1-r63.json、必要な旧節や辞典実文を照合する。対象は6節。機械検査の合格と教育的な合格は別。具体的な理解の飛躍、正確性、旧説明の欠落、初出リンク、図の説明、演習の答え先出しと転移を評価する。未確認を合格にしない。

- 章packetの生成方法: `python scripts/r7_pipeline.py prepare --chapter 1`。実行環境がなければ、最新CIの r7-pilot-evidence アーティファクト、または対象原稿とfingerprint付きの pilot-status.json を使い、変更がないことを確認。原稿はGitHubで取得できる。AIの評価に作者の点検記録の結論を用いない。
- `validate_review` のJSON形式に従い、chapter=1、role=independent_ai、実際の審査セッションの識別情報 session_ref、6節の現在のfingerprint、各節のverdict (pass/fail/blocked)、readability/accuracy/legacy/assessment/terms_and_figures の5カテゴリ（status、本文の実際のanchor、具体的なevidence）、defects（欠陥・影響・修正要求）を記録する。審査を行っていないのに記録を作らない。機械的な整合性検査は独立性を証明しない。
- 実際に独立した審査を実施した場合にだけ docs/education/r7/reviews/chapter1-independent.json に保存する。原稿自体は変更せず、修正は別工程。`python scripts/r7_pipeline.py record --input ...` が利用できれば記録と進捗を検証。権限がなければ記録を返し、未保存を明示する。正式公開・mainの変更は行わない。ユーザーに本文の校正を頼まない。
