# R7.1：Codexを用いた半自動制作（試験運用）
2026-12-15。教育基準の正本は従来の R7 WORKFLOW.md。これは運用の追加規約であって、基準や既承認の指紋を変更しない。対象はまず第2章第2回審査。第3章以降への自動展開は較正と試行記録の確認後。正式公開・mainマージ・API課金・権限拡大は禁止。

## 利用者の操作
- Cloud（スマートフォン優先）：デスクトップ/ウェブでCodex Cloudの環境を一度作成・公開、GitHubの Dontodor3/python-yomu を接続し、rebuild/r7 を対象にする。Python3.12/3.14、Git、必要に応じPlaywrightを用意。環境の権限・ブランチは実際に確認する。以後は START.md の短い指示を1回送る。既存環境があれば新設不要。
- Local CLI：認証済みCodexとPython/Gitがある、履歴が取得できる専用のクリーンなrebuild/r7作業コピーで `python scripts/r71.py cycle --repair`。APIキーを用いた実行はこの試行では禁止。実行前に `codex login status` と Settings → Usage を確認。CLIがない/認証できないCloud環境で入れ子CLIを無理にインストール・ログインしない。
- Cloudのサブエージェントは親の権限を共有し、ローカルのカスタムTOML/サンドボックスが同様に効くとは仮定しない。利用可能なら新規独立スレッドを明示して委譲。CLI版は個別の新規 `codex exec`、レビュー用ディレクトリは履歴や著者結論を含まない。どちらも同一モデル系列による相関・親からの情報漏れを排除しない。CLI read-onlyは書込み制御であって秘密の完全隔離ではない。個人情報/秘密/書込み資格情報のある環境では別の安全な環境を使う。
- Cloudで独立スレッドを実際に起動できない場合、親の再読を独立審査と呼ばない。レビュー専用の別Cloudタスクを1回作るか既存ChatGPT審査チャットを使用。新タスクは別作業領域であり未コミット変更を共有しない。必要な場合のみ操作を利用者へ戻す。

## 役割と工程
1. 統括：最新HEAD、AGENTS、HANDOFF、R7規約、進捗、CIの対象コミットを照合。対象版を固定。利用枠を取得できなければ未計測。2章pilot.jsonの候補は旧CIで全工程成功。以降、内容が変われば機械検査を再実行。古いCIを流用しない。
2. 執筆：関連2〜3節、重要概念1節ずつ。旧資産・原典・前提・局所カード・図・評価を一体で改稿。著者点検と機械検査を実行する。既承認部分を保護。単なる不備の修正に利用者を呼ばない。
3. 独立審査：`python scripts/r71.py prepare` の限定資料を新規セッションへ渡す。既知の差戻し理由は再審査の入力として可、著者結論は不可。変更3節と2.4の依存影響を審査し、同一指紋3節の旧根拠のみ再利用。著者と審査者は同時書込みしない。原典、実本文、旧教材、用語・図・評価、5分類を確認。追加の重大欠陥も報告し、未確認ならblocked。review.schema.jsonの形式で根拠付き結果。高リスクの仕様は必要時別の仕様審査を追加（最大2同時、深さ1）。審査スレッドは原稿・進捗・CIを修正しない。
4. 統括が生の審査結果を保存し、別セッションの識別情報、対象指紋、根拠アンカー、全必要行を検証。CLIでは `assemble` がR7互換レビュー候補を生成する。これは教育的正しさや独立性の機械認証ではない。
5. 差戻しは著者へまとめて渡す。CLI cycleは1回の実行で最大3回の新規審査、最大2回の修正。修正前後の差分とチェックポイントを保存し、許可パス外変更・HEAD変更・無変更・既承認部の変更・同じ欠陥の未解消・機械失敗・利用枠/認証/タイムアウト・新規重大な前提変更では停止。ローカル検査で通らなければ承認不可。既存CIの検査を弱めて通さない。範囲外修正が必要なら理由を保存し統括へ戻す。終了時は未保存の差分を消さない。
6. 版を確定しGitHubに保存するのは統括のみ。CLIスクリプトはpush・merge・公開しない。Cloudタスクで許可済みGitHub書込みが使えるなら、最新リモートHEADを照合し通常のfast-forwardでrebuild/r7のみに候補コミットを保存。push不能なら作業差分/PRと未同期の明示。レビュー後に内容変更した場合、候補の機械CIを完遂し、指紋と全検査版を照合。検査証拠は実際のrun/job/commit、全工程結果、fingerprint。審査結果が同じ内容に対するものかを検査。CI失敗、審査未確認、未解消欠陥、較正未合格は承認しない。
7. 試行の内部章承認：既存のR7形式のレビューを独立結果から生成し、著者と区別したまま保存する。初回Codex較正の合格と試行結果の統括監査を要求。 `assemble` は正本を更新しない。統括が全CIと対象版、較正、独立セッションの証拠を確認してから `seal` を使う。旧審査、raw審査、較正・採点・版・統括の根拠を保全し、PROGRESS/pilot-status/HANDOFF、chapter2-gate.jsonを一括更新する。書込み後のコミットは統括が行う。第1章の判定と既存ルールは保護。正式公開は別承認。試行中は後続章を勝手に開始しない。

## CLIの具体的な動作
- `prepare`：実本文/候補語/辞典/前提/旧実文/R7規約/実行UI、以前の審査欠陥と今回の対象範囲から、限定された読み取り資料をr7-work/r71/packet/へ作る。著者評価や正解となる審査結果はコピーしない。JSONの全節は読むが、報告行は必要な節のみ。原稿指紋を記録。
- `review`：新規のread-only execを実行し、構造化結果と実際のthread.started/turn.completedイベントからセッションID・使用量を保存。別の一時ディレクトリに資料を複製し、Git履歴なし。適切な権限がなければ停止。上限1800秒/セッション（作業時間の保証ではない）。出力の中の自己申告IDを採用しない。
- `assemble`：レビューの全必要行と根拠を既存validate_reviewで検査し、未変更かつ旧passの指紋一致行だけ旧根拠を再利用する。旧欠陥の解消/未解消を個別記録。対象不一致、欠落、未完、同一セッション再使用、未知の判定は停止。出力は審査候補。Cloudでは実際の別スレッドからの構造化結果を保存して組み立てる。Cloudの独立性は統括が活動記録で判断し、CLIの実行ログを捏造しない。
- `cycle --repair`：クリーン作業コピーで上記を連続実行。編集後は既存単体・構造検査を実行し次の新規審査へ。全ローカル検査と審査候補が合格しても、新原稿の全CIが未実施なら停止状態await_ci。修正を伴わない本pilotは既存の全CIを内容同一性で再利用できる。自動承認・pushなし。未実施の項目を成功と記録しない。
- `benchmark --case case-a`（b,cも同様）：歴史原稿と当時の旧資産・辞典/実行コードから、評価ラベルや旧審査結果を除いた資料を作り、必要なら `--run` で新規セッション審査。ラベル・スコア基準は benchmarks.json に隔離。資料の作成と採点を分け、先に生出力を保存し、後から意味上の一致を別担当が採点。case-a/bの重大2件、中3件、軽微1件、case-c負例。既知重大と中程度をすべて検出、負例の既知欠陥を根拠なく差戻さないことを試行採用条件とする。未知の欠陥は実物を検証。人間試読や将来の性能保証ではない。

## 予算・停止・移行
原則1教育審査/章、必要時のみ1仕様審査。ユーザー報告は2〜3基礎章、後半3〜5章を目安、内部の依存ゲートは省略しない。Plusの残利用量を事前/事後で測定可能なら記録。Cloud/CLI/Workを切り替えても別枠とは限らない。利用枠制約では保存・停止、追加購入/従量課金しない。試行の回数上限は経費ではなく暴走防止の暫定値。較正の費用も含めて実測後に調整。既知欠陥試験と修正済み第2章の審査は別タスク/別スレッドとし、既知の答えを著者・レビュー担当へ不用意に混ぜない。

参照（2026-12-15確認）： https://learn.chatgpt.com/docs/agent-configuration/subagents 、 https://learn.chatgpt.com/docs/developer-commands?surface=cli 、 https://help.openai.com/en/articles/20001545-using-codex-cloud 、 https://help.openai.com/en/articles/20001625-understanding-chatgpt-and-codex-shared-usage-limits 、 https://developers.openai.com/cookbook/examples/codex/build_iterative_repair_loops_with_codex 。Codex実機・契約枠消費・較正・独立審査は未実施のまま開始する。自動化プログラムのテストは教育審査の実測ではない。

## Cloud統括用の実行レシピ（利用者に個別操作させない）
以下は統括エージェントが実行する工程。利用者が各コマンドを貼る必要はない。
1. Gitの履歴と最新HEAD、環境、利用可能なサブエージェント機能を確認。独立した3つの較正スレッドを用意し、最大2同時で `python scripts/r71.py benchmark --case case-a` 等（a/b/c）を実行して各packetだけを渡す。歴史的な版番号・期待欠陥・正解ファイルを審査者に明示しない。各agentはreview-prompt.txtとschemaに従いJSONを返す。サブエージェントは同じ環境の読み取り能力を持ち得るため、厳格な隔離ではない。goldを読んでいないことを活動記録で確認。不明なら較正未完。
2. 各結果を一旦別ファイルに固定し、`python scripts/r71.py capture-cloud --packet r7-work/r71/bench/case-a/packet --out r7-work/r71/bench/case-a/result --answer <raw.json> --session-ref <実際の別スレッド識別子> --activity-ref <実際の活動記録>` を使用。識別子を捏造しない。CLIなら benchmark --run が自動で同等の証拠を保存する。生出力が揃うまで採点役にgoldを渡さない。
3. 別の採点セッションに生出力とgold、実物を渡す。各報告欠陥の (lesson, index) ごとに label=match/partial/valid_new/false_positive/unresolved/negative_control、gold_id（非対応は空文字）、reason を記録する。adjudication.jsonは {"adjudicator_session_ref":"実際の識別子","cases":{"case-a":{"review_sha256":"provenanceのhash","findings":[...]}, "case-b":{...}, "case-c":{...}}}。 `python scripts/r71.py calibrate --adjudication <file>` で集計。重大/中の見逃し0、未裁定0、既知負例の誤差戻し0、その他の誤検出1件以下。試行条件であり恒久評価基準ではない。
4. 較正とは別の独立スレッドで第2章packetを審査。prepare/capture-cloud/assembleを使う。修正が必要なら著者に差戻し、CLI cycleと同じ上限を適用。CloudでローカルCLIの認証が既にあることを確認できるならCLIを利用可。ない場合は無理にログインさせない。新規修正は候補版を保存してGitHub CIを確認し、レビュー時の原稿指紋と照合。GitHubのrun.head_sha、job全工程、ログCHAPTER2_BC、原稿、差分を実際に確認し、既存evidenceのcandidate_commit/fingerprints/ciを更新する。旧CIの合格を新原稿に転用しない。
5. 合格候補と較正が揃った場合、統括は実際の根拠から attestation.json を作る。review_session_ref/review_sha256/adjudication_sha256、coordinator_session_ref、independence_evidence（具体的な活動記録）、benchmark_evidence（別スレッドと後採点）、mechanical_evidence（実測CI・版の照合）、ci_run/ci_commit、author_is_not_reviewer=true を記録。 `python scripts/r71.py seal --packet <packet> --out <result> --adjudication <file> --attestation <file>`。書き込み前に全証拠と対象を検査。CI証拠の実在やCloudの実スレッド独立性は統括による照合が必要（機械の形式検査だけでは証明できない）。GitHub上の旧審査は維持し、raw結果と判定をコミットして最新HEAD確認。mainや正式公開は一切行わない。途中で止まった場合、既存進捗を承認に変更しない。

## 試行の限界
CLI実行の実測、Cloudでの実際のサブエージェント起動、モデル利用量、審査能力は未測定。CLIの自動修正は第2章の狭い許可パスだけ。新たな広範囲欠陥で旧問保護などの検査を変更する必要がある場合、独立した変更台帳・検査を先に設計し、ループは停止する。負例の実際のコード中に改訂版IDなどの手掛かりが残ることはある。ラベルを与えない試験であって、完全な盲検とは称さない。
