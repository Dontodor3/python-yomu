---
name: python-yomu-resume
description: >-
  Use when resuming Pythonを読む R8 ("R8を再開してください"), planning efficient
  single-agent batches, running required checks, saving to rebuild/r8, updating
  HANDOFF.md, or handing off cleanly between Antigravity and ChatGPT.
---

# Pythonを読む 自律再開・品質ゲート・保存引き継ぎスキル

## 再開手順（最短・重複再読なし）
1. `git fetch origin rebuild/r8` と `git status --short` で最新HEADと未保存変更を確認。
2. 読むのは `HANDOFF.md`・`AGENTS.md` 冒頭・対象章のJSON/前後だけ。巨大なHTML・全章JSON・過去ログを全文投入しない。
3. **詰め込み禁止**：第Ⅱ部は **1回につき1〜2節または小規模1章** に限定する。複数章の一括量産を禁止し、必ず `python-yomu-author` の一次資料確認→設計→縦断制作→スコア監査の順で進める。

## 絶対禁止事項
- 未承認範囲（現在のロックで除外されている章・独立情報数学）の改訂
- 正式公開、`main` 統合、`gh-pages` 更新（別途明示承認が必要）
- `.agents/skills/` の直接変更（スキル正本は `docs/education/r8/recovery/antigravity-skills/`）
- 独立AI審査・別AIへの審査依頼・ChatGPTへの定期審査依頼
- `debug.log` や一時成果物のコミット

## 必須検査（Windowsはメモリ8GB配慮で逐次実行）
- 文書だけの更新では全HTMLビルド・ブラウザ検査を省略（`check_lock.py` のみ必須）。
- 教材・UI・Runner・用語変更時:
  1. `python docs/education/r8/recovery/check_lock.py`
  2. `python docs/education/r8/recovery/build_remix.py <scratch_out>`
  3. `python docs/education/r8/recovery/audit_part2_depth.py <built_html>`（新規・改訂章は赤点0件必須。スコアカード実数値を報告に必ず添付）
  4. `python docs/education/r8/recovery/check_openings.py --max-flagged 0 <built_html>`
  5. `python docs/education/r8/recovery/test_review_fixes.py <built_html>`
  6. `python docs/education/r8/recovery/test_remix.py <scratch_out>` および該当 `test_part2_*.py`
- `git` 操作は `C:\Program Files\Git\cmd` を確認。Windows PowerShell では長いワンライナーを避け `scratch/*.py` に書き出して実行する。PC休止等でビルドが途中停止した場合は `git worktree prune` のうえ `build_remix.py` を単体再実行する。

## 完了・引き継ぎの4区分（混同禁止）
終了報告と `HANDOFF.md` では必ず次を分ける。
1. **制作保存**: `rebuild/r8` のコミットID
2. **ビルド**: 生成HTMLのSHA256・`audit_part2_depth.py` スコアカード実数値
3. **学習体験**: 著者点検・実ブラウザ・実Python・スクショ目視のどれを実施し、どれが未実施か
4. **利用者に届く版**: 私的試読HTMLのパス（`gh-pages` 未反映を明記）

終了時は推奨思考レベル（低・中・高）と理由、および「R8を再開してください」を含むコピー可能な次工程指示を添える。
