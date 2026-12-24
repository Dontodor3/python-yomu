---
name: python-yomu-resume
description: >-
  Use when resuming Pythonを読む R8 ("R8を再開してください"), planning efficient
  single-agent batches, running required checks, saving to rebuild/r8, updating
  HANDOFF.md, or handing off cleanly between Antigravity and ChatGPT.
---

# Pythonを読む 自律再開・省消費・保存引き継ぎスキル

## 再開手順（最短・重複再読なし）
1. `git fetch origin rebuild/r8` と `git status --short` で最新HEADと未保存変更を確認。
2. 読むのは `HANDOFF.md`・`AGENTS.md` 冒頭・`docs/education/r8/recovery/part1-improvement-plan.md`・対象原稿の前後だけ。巨大なHTML・全章JSON・過去ログを全文投入しない。
3. 工程A（共通実行環境・第1章・後半代表・旧資産復元）→ 工程B（全16章の残欠陥集約改訂）。依存しない作業はまとめ、管理だけの往復を作らない。

## 絶対禁止事項
- 第Ⅱ部・独立情報数学の制作
- 正式公開、`main` 統合、`gh-pages` 更新（別途明示承認が必要）
- `RECOVERY-LOCK.json` / `check_lock.py` / `.agents/skills/` の変更
- 独立AI審査・別AIへの審査依頼・ChatGPTへの定期審査依頼
- `debug.log` や一時成果物のコミット

## 省消費と検査の使い分け
- 機械的な抽出・集計・置換検証は既存Pythonスクリプト（または最小限の補助スクリプト）で行う。
- 文書だけの更新では全HTMLビルド・ブラウザ検査を省略（`check_lock.py` のみ必須）。
- 教材・UI・Runner変更時のみ逐次で実行:
  1. `python docs/education/r8/recovery/check_lock.py`
  2. `python docs/education/r8/recovery/build_remix.py <scratch_out>`
  3. `python docs/education/r8/recovery/check_openings.py --max-flagged 0 <built_html>`
  4. `python docs/education/r8/recovery/test_review_fixes.py <built_html>`（利用時）
  5. `python docs/education/r8/recovery/test_remix.py <built_html>`
- Windows環境ではメモリ8GB配慮で逐次実行。`git` 操作は `C:\Program Files\Git\cmd` を確認。

## 完了・引き継ぎの4区分（混同禁止）
終了報告と `HANDOFF.md` では必ず次を分ける。
1. **制作保存**: `rebuild/r8` のコミットID
2. **ビルド**: 生成HTMLのSHA256・検査結果
3. **学習体験**: 著者点検・実ブラウザ・実Pythonのどれを実施し、どれが未実施か
4. **利用者に届く版**: 私的試読HTMLのパス（`gh-pages` は未反映であることを明記）

終了時は推奨思考レベル（低・中・高）と理由、および「R8を再開してください」を含むコピー可能な次工程指示を添える。
