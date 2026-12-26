---
name: python-yomu-preserve
description: >-
  Use when comparing generations of Pythonを読む (archive/v13.23-before-reconstruction,
  review/v13.18, rebuild/v14, pinned R7 00e94a2/cbfe88b, current R8) to restore
  lost explanations, diagrams, or interactive widgets and prevent regressions.
---

# Pythonを読む 全世代教育資産保全・退行防止スキル

## 参照する世代（すべて読取専用）
- 初期保存版: `origin/archive/v13.23-before-reconstruction`（`bb88188b3b37b0dec5281a5292a8288455d9d1ab6`）
- 中間保存版: `origin/review/v13.18`, `origin/rebuild/v14`
- 固定R7閲覧原稿: `cbfe88b3b37b0dec5281a5292a8288455d9d1ab6` / `00e94a2f8b86f4c876beb07f604d48793de05291`
- 現行R8: `rebuild/r8`（`docs/education/r8/recovery/`）
- 確認用プレビュー配信先: `gh-pages`（`https://dontodor3.github.io/python-yomu/` — 完了版を自動更新。`main` は変更禁止）

## 鉄則：存在 ≠ 表示 ≠ 動作
データがあるだけでは継承完了ではない。以下4段階を突合する。
1. **概念と行為の対応**：旧節番号ではなく学習行為で対応付ける。
2. **設置場所**：対象小節の本文内の適切な位置にあるか（末尾集積や別ページ隔離は不可）。
3. **起動と操作**：レンダラー（`renderPart1Page` / 第Ⅱ部統一レンダラー）から初期化され、操作が実際に動くか。
4. **説明との接続**：図や操作の目的・記号の意味・観察ポイントが直前に書かれているか。

## 退行防止ルール
- `docs/education/r8/prototype/*`、`RECOVERY-LOCK.json`、`check_lock.py`、`.agents/skills/` を変更しない。
- `RECOVERY-LOCK.json` の凍結範囲（**現行は `B09〜B14`**）・独立情報数学・既存ID（`stable_id` / `id`）・必須問題166問・学習記録形式を保全する。
- 検査は `docs/education/r8/recovery/r8_verify.py`（内部で `check_lock.py`・`audit_consistency.py`・ビルド検証を実行）を使用する。
