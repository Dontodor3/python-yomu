# R8 引き継ぎ資料（作業環境・Rules・Skills・検証工程の最適化完了・2026-12-25）
正本ブランチ：`rebuild/r8` ／ 確認用ページ：**https://dontodor3.github.io/python-yomu/**（自動更新）。

## 必ず守る方針（要点のみ・詳細は `AGENTS.md` と4スキル正本）
1. **文体**：第Ⅰ部と同じ落ち着いた丁寧な「です・ます」調（話し言葉・煽り・無理なたとえの連発禁止）。
2. **バランス**：問題数・分量は機械的な一律数値ではなく中身で判断する。
3. **禁止・保護**：`B09〜B14` 本文・独立情報数学・`main` 統合・`.agents/skills/` 直接変更・独立AI審査・巨大ファイル全文読込（`MIGRATION.json` / `ROUTE-DESIGN.json` / `PROGRESS.json` / ビルドHTML全文）を禁止。
4. **省消費検証**：`python3 docs/education/r8/recovery/r8_verify.py --mode <docs|part1|part2|full>` を使う（アドホックな長大検査スクリプトを書かない）。

---

## 1. 今回の完了内容（環境・工程最適化のみ／教材本文・サイト機能は未変更）
- **4スキルをローカル登録**（`~/.gemini/config/skills.json` ← `setup_local_skills.py`）：これまで未登録だった4スキルがAntigravityの段階的読込（Progressive Disclosure）で自動認識される状態へ改善。
- **Rules / Skills の矛盾解消・スリム化**：
  - [AGENTS.md](AGENTS.md)：凍結範囲を現行ロック通り `B09〜B14` へ統一、`gh-pages` 確認用ページ自動更新方針・落ち着いた文体基準・`r8_verify.py` 参照へ一本化。
  - 4スキル正本（`14,367B → 11,056B`、**-23%**）：`python-yomu-author` の「日常のたとえ」強制工程を削除し、重複した検証コマンド一覧を `r8_verify.py` へ集約、`sids` 必須ルール・辞書総数（836語）・巨大JSON読込禁止を明記。
- **機械検査・検証の一元化（新規2本）**：
  - [audit_consistency.py](docs/education/r8/recovery/audit_consistency.py)：スキーマ（`pages`・`supplement.topics[].sids`・`newTerms`・SVG XML）・禁止文言・補足投げ・口調／たとえ件数・ミュータブル用語・任意問題選定整合を **0.1秒・ブラウザ不要** で一括検査。
  - [r8_verify.py](docs/education/r8/recovery/r8_verify.py)：`--mode docs|part1|part2|full` で必要範囲だけ逐次実行し、簡潔な結果とSHA256を表示。
- **古い回帰テストの修正**：`test_part2_b02_b03.py` / `test_part2_b04_b06.py` / `test_part2_b07.py` / `test_part2_b08.py` に残っていた旧見出し期待値（`B0x（3段構成）`）を現行統一見出し（`第Ⅱ部 第x章`）へ修正。

### 教材本文の最新状態（前回 `3199f38` から変更なし）
- 第Ⅰ部：全16章70ページ・補足67項目拡充・旧教材/補足投げ撤廃・C09/C14増量図解13点・`ミュータブル`/`イミュータブル` 統一・必須166問＋任意270問バランス選定済み。
- 第Ⅱ部：`B01〜B04` まとまり構成化済み（ただし **口調・たとえ残件あり** — 下記 `audit_consistency.py` 実測値）。`B05〜B08` はUI統一済み・本文未改訂。

---

## 2. 最新の4区分ステータス
1. **制作保存**：`rebuild/r8`（`AGENTS.md` / `HANDOFF.md` / 4スキル `SKILL.md` / `audit_consistency.py` / `r8_verify.py` / `test_part2_*.py` 4本をコミット・プッシュ。正確なコミットIDは終了報告と `git log -1` を参照）。
2. **ビルド**：文書・環境最適化のみのため再ビルド不要（前回ビルドHTMLは SHA256 `ab96cfdc58b79d89ffe2b5a4f2991079dff48873d825485974f84d64e1c73494` のまま）。`r8_verify.py --mode docs` **PASS（0.2秒）**。
3. **学習体験・検査**：
   - 実施済み：`setup_local_skills.py --verify` PASS、`check_lock.py` PASS、`audit_consistency.py` PASS（口調・たとえ検出：`B01=86` / `B02=73` / `B03=43` / `B04=16`、`B05=3` / `B06=0` / `B07=6` / `B08=0`、第Ⅰ部任意問題 `270問` PASS）。
   - 未実施：教材・サイト変更なしのためブラウザ検査・目視確認は省略（規約通り）。外部Pyodide実実行・人間試読も未実施。
4. **利用者に届く版**：**https://dontodor3.github.io/python-yomu/**（前回 `7c807bd` のまま・今回は教材未変更）。`main` は未更新。

---

## 3. 推奨思考レベルと続行指示全文
- **推奨思考レベル**：`B01〜B04` の口調・不要なたとえ整理なら **中〜高**（文章の自然さを保ちつつ機械的置換を避けるため）。
- **状況別A（第Ⅱ部 第1〜4章の口調・不要なたとえを第Ⅰ部調へ整えたいとき）**：
  > `r8_verify.py --mode part2 --chapters B01 B02 B03 B04 --strict-tone` を目安に、第Ⅱ部 第1〜4章（`B01〜B04`）の不自然な話し言葉と不要なたとえを、図解・操作ラボ・問題・補足を壊さず第Ⅰ部と同じ落ち着いた「です・ます」調へ整えてください。完了したら検証・目視・確認用ページ（https://dontodor3.github.io/python-yomu/）更新・`rebuild/r8` 保存まで行ってください。
- **状況別B（先に第1〜2章だけ直して口調を見たいとき）**：
  > まず第Ⅱ部の第1章・第2章だけ、不自然な話し言葉と不要なたとえを取り除いて第Ⅰ部と同じ落ち着いた「です・ます」調へ整えてください。完了したら `r8_verify.py --mode part2 --chapters B01 B02` と目視確認を通し、確認用ページ（https://dontodor3.github.io/python-yomu/）更新・`rebuild/r8` 保存まで行ってください。

