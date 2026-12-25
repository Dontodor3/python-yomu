---
name: python-yomu-preserve
description: >-
  Use when comparing generations of Pythonを読む (archive/v13.23-before-reconstruction,
  review/v13.18, rebuild/v14, pinned R7 00e94a2/cbfe88b, legacy published site,
  current R8) to restore lost explanations, diagrams, or interactive widgets and
  prevent regressions.
---

# Pythonを読む 全世代教育資産保全・退行防止スキル

## 参照する世代（すべて読取専用）
- 初期保存版: `origin/archive/v13.23-before-reconstruction`（`bb88188b3b37b0dec5281a5292a8288455d9d1ab6`）
- 中間保存版: `origin/review/v13.18`, `origin/rebuild/v14`
- 固定R7閲覧原稿: `cbfe88b3b37b0dec5281a5292a8288455d9d1ab6` / `00e94a2f8b86f4c876beb07f604d48793de05291`
- 旧公開版: `gh-pages` ルート（`index.html` + `site/`）※変更禁止
- 現行R8: `rebuild/r8`（`docs/education/r8/recovery/`）

## 鉄則：存在 ≠ 表示 ≠ 動作
「JSONにデータがある」「50種195ケースを保存済み」は継承完了ではない。必ず以下4段階を突合する。
1. **概念と行為の対応**: 旧節番号ではなく学習行為（0/1意味切替、入力→処理→出力、アプリ/OS/装置、期待結果の比較、参照・コピー等）で対応付ける。
2. **設置場所**: 対象ページ・小節の本文内の適切な位置に配置されているか（末尾集積や別ページ隔離は不可）。
3. **起動と操作**: 統合ページのレンダラー（`renderPart1Page`）から初期化関数が実際に呼ばれ、ボタン・選択・ステップ操作が動くか。
4. **説明との接続**: 図や操作を動かす目的・記号の意味・観察ポイントが本文に書かれているか。

## 退行防止ルール
- ロック対象資産（`docs/education/r8/prototype/*`, `RECOVERY-LOCK.json`, `check_lock.py`, `.agents/skills/`）を変更しない。
- `RECOVERY-LOCK.json` で未承認とされている章（現行は `B07〜B14`）・独立情報数学・既存ID（`stable_id` / `id`）・学習記録形式を凍結保全する。
- 同等以上の機能が現行で表示・動作しているなら二重追加しない。
- 欠落を見つけたら1か所だけ直さず、同じ仕組み（レンダラー未呼出、データ未接続、旧ID不一致など）で影響する他節もまとめて確認する。

## 必須検査
- `python docs/education/r8/recovery/check_lock.py`
- 資産置換時は `build_remix.py` 内の `part2-frozen.json` ハッシュ一致と `data-reviewed-term` / `<pre>` / `<svg>` / ID保全アサーションを通す。
