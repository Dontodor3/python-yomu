## 最優先の現行運用契約（2026-12-25整理・旧履歴の矛盾文面は現行ロックを優先）
正本は `rebuild/r8`。再開時は `HANDOFF.md`・対象原稿・`docs/education/r8/RECOVERY-LOCK.json` を確認する。

- **制作原則**：[第Ⅰ部品質回復・制作方式の再設計](docs/education/r8/recovery/part1-improvement-plan.md) と [編集判断ガイド](docs/education/r8/recovery/PYTHON_YOMU_EDITORIAL_GUIDE.md)（編集時のみ該当箇所参照）に従い、本文・図解・実践ラボ・補足・実Python・演習を学習課題単位で一体制作する。
- **制作ペース（案B）**：第Ⅱ部は詰め込みによる劣化を防ぐため **1回＝1章（重い章は前後分割）** を上限とし、`recovery/audit_part2_depth.py` 赤点0件を完了条件にする。第Ⅰ部編集時は `recovery/check_openings.py --max-flagged 0` を通す。
- **絶対禁止・凍結保護**：
  - 独立AI審査（別AI・別チャット審査・代理審査・定例依頼書）は公開前を含め全面禁止。著者点検・機械検査・実画面目視のみ行う。
  - `RECOVERY-LOCK.json` が未承認とする範囲（`B07〜B14` 本文改訂・独立情報数学）、正式公開、`main` 統合、`gh-pages` 更新、追加課金、`.agents/skills/` 変更は明示承認まで禁止。
  - 固定R7閲覧版 `00e94a2` の原文・既存ID（`stable_id` / `id`）、および `recovery/part2-frozen.json` を保全する。コード行末の `#` コメント付与方針は保留維持。
- **省消費・検証・終了報告**：
  - スキル正本（`docs/education/r8/recovery/antigravity-skills/` の4スキル）に従う。管理だけの文書更新ではブラウザ検査を省略し `check_lock.py` のみ実行。Windowsではメモリ8GB配慮で検査を逐次実行し、`debug.log` や一時ファイルをコミットしない。
  - 終了時・`HANDOFF.md` は必ず **①制作保存 ②ビルド（実測スコア数値含む） ③学習体験（実ブラウザ・実Python・目視と未実施項目） ④利用者に届く版** の4区分に分け、推奨思考レベル（低・中・高）と理由、状況別の続行指示全文を添える。
