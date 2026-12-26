# R8 引き継ぎ資料（第Ⅱ部 第3章 B03：5ページ構成化・第1回 `3.1` 完全制作完了・2026-12-26）
正本ブランチ：`rebuild/r8` ／ 確認用ページ：**https://dontodor3.github.io/python-yomu/**（作業完了ごとに自動更新）。

## 必ず守る方針（要点のみ・詳細は `AGENTS.md` と4スキル正本）
1. **編集基準（最優先）**：
   - **薄くせず、1回＝1ページで徹底制作**（Pro Git Book / GitHub Docs / Git公式仕様に準拠）。
   - **曖昧な言い換え・旧たとえ禁止**（`道具`・`部品`・`取り込む`・`入れ物`・`箱`・`目印`・`住所`・`写真`・`付箋`・`しおり`・`トレイ`・`ゲーム機`・`セーブ`・`簡単`・`便利` 等ゼロ）。
   - **素のコマンド＋実検証出力の分離＋直下の折り畳み `<details class="line-guide r8-line-guide">`**（`<pre>` 内 `#` 解説コメントゼロ）。
2. **禁止・保護**：`B09〜B14` 本文・独立情報数学・`main` 統合・`.agents/skills/` 直接変更・独立AI審査・巨大ファイル全文読込・`part2-frozen.json` 改変を禁止。
3. **省消費検証**：`python3 docs/education/r8/recovery/r8_verify.py --mode <docs|part1|part2|full>` を使う。

---

## 1. 第3章（`B03`）5ページ構成と進捗
| ページ | ID | タイトル | 進捗 |
|---|---|---|---|
| **`3.1`** | `git-setup`（新規 `virtual: true`） | **Gitの仕組みと初期設定** | **完了（今回）**：`33,310` 字・純地の文 `6,451` 字・SVG **4枚**・折り畳み行解説 **6件**・Git 2.56.1実出力 |
| `3.2` | `git-basics`（既存ID・`git-stage-sim`） | 変更の記録・履歴の確認・差分（diff） | **次回（第2回）** |
| `3.3` | `git-branch`（既存ID・`git-branch-sim`） | ブランチ・マージ・コンフリクト・一時退避 | 第3回予定 |
| `3.4` | `env-check`（既存ID・`env-diag-sim`） | 変更の取り消し・安全な復旧・環境点検 | 第4回予定 |
| `3.5` | `review-diff`（既存ID・`diff-audit-sim`） | GitHubの実践（認証・共有・PR・Issues・Fork） | 第5回予定 |
| `3.6` | `B03-check` | 第3章 章末問題（6問・Q6折り畳み） | 維持（最後にリンク再点検） |

### 今回（第1回：`3.1`＋基盤整備）の完了内容
- **基盤整備（最小変更・R7 `part2-frozen.json` 無改変）**：
  - `build_remix.py`：`sec.get("virtual")` を許容（R7未登録の追加ページを安全に構築）。
  - `remix_ui.js`：`unit.pages` と `renderB01LessonPage`・目次・補足リンクで `virtual` ページを安全に解決。
  - `test_remix.py`：`part2_count` を `73 → 76`（`B03`: `2 → 5` ページ）へ更新。
- **`3.1 Gitの仕組みと初期設定`（`3-1-1`〜`3-1-9`）**：
  - ファイル名複製管理の5問題／集中型と分散型（**`図1` SVG**）／GitとGitHubの違い・第3章5段階ロードマップ（**`図2` SVG**）／インストール確認とOS別導入（`git version 2.56.1` 実出力）／`git config` の3スコープ優先順位・`--show-origin` 実出力・`core.editor`・`core.quotepath false`／改行コード設定 `core.autocrlf`（`true`/`input`/`false`）と `.gitattributes`／`git init -b main` と `.git/` 内部構成（**`図3` SVG**・`ls -la .git` 実出力・ホーム直下禁止・2回目再初期化警告）／スナップショット・`commit`・`tree`・`blob`・SHA-1ハッシュ（**`図4` SVG**・`git cat-file -t/-p` 実出力）／よくある疑問 Q&A 6選。

---

## 2. 最新の4区分ステータス
1. **制作保存**：`rebuild/r8`（`part2-b03.json`・`build_remix.py`・`remix_ui.js`・`test_remix.py`・`HANDOFF.md` をコミット・プッシュ。正確なコミットIDは終了報告と `git log -1` を参照）。
2. **ビルド**：`/tmp/r8-build/python-yomu-remix.html`（`5,205,315` 文字 / `8,229,594` バイト、SHA256 `5016286373c35d21f1e84295f0f871b22ac739d76c4f16a4339b7c87f1d6bdf6`）。
   - `r8_verify.py --mode part2 --chapters B03 --strict-tone`：**全工程 PASS**（`B03`: **100点**・サイズ `234,372B`・5ページ・`prose/sec=4818`・SVG 13枚・`tone=clean`・警告0件／辞書836語）。
3. **学習体験・検査**：
   - 実施済み：`check_lock` PASS、`audit_consistency --strict-tone` PASS（警告0）、`audit_part2_depth` PASS 100、`test_part2_glossary` PASS、`test_remix` PASS（`part2_count=76`）、PC 1280px・スマホ 393px の `3.1`〜`3.6` 全画面横はみ出し **0px**・JSエラー0件、`3.1` の新設SVG全4枚（`図1`〜`図4`）・PC/スマホ展開状態のスクリーンショット目視確認。
   - 未実施：外部CDN（Pyodide）実実行、利用者ご自身による試読確認。
4. **利用者に届く版**：**https://dontodor3.github.io/python-yomu/**（`gh-pages` コミット **`854af0f`** へ自動更新済み）。`main` は未更新。

---

## 3. 推奨思考レベルと続行指示全文
- **次の作業（第2回）**：**第Ⅱ部 第3章 `3.2 変更の記録・履歴の確認・差分（diff）`（`git-basics`）** だけを、`3.1` と同等の圧倒的な密度・実Git出力・複数SVG・素のコマンド＋折り畳み行解説でゼロから徹底構築する（既存ラボ `git-stage-sim` は維持し、GitHub の表は `3.5` へ整理）。
- **推奨思考レベル**：**高**（1ページに集中して全オプション・実出力・図解SVGを正確に書き切るため）。
- **続行指示全文**：
  > `3.1` と同等の密度・基準で、次は **第3章 `3.2 変更の記録・履歴の確認・差分（diff）`（`git-basics`）だけ** をゼロから徹底的に作り直してください。3つの領域・ファイルの4状態・`git status`（通常／`--short` 2列表示）・`git add`（ファイル指定／`-u`／`-A`／`.`／`-p`）・`git commit`（`-m`／良いメッセージ／`--amend`）・`git log`（`--oneline`／`--graph`／`--stat`／`-p`／`-n`）と `git show`・統一差分 `diff`（`git diff` vs `git diff --staged`、`@@`/`-`/`+`、AI変更点検）・`.gitignore` 全書式と追跡済みファイルを外す `git rm --cached`・1ファイルの連続操作通し実例を、Git 2.56.1 の実出力＋複数SVG＋素のコマンド＋折り畳み `<details class="line-guide r8-line-guide">` で丁寧に仕上げてください（既存ラボ `git-stage-sim` 維持・曖昧語禁止・`#` コメント禁止・第9〜14章と `main` は触らないこと）。完了したら `r8_verify.py`・PC／スマホ目視確認・`gh-pages` 更新・`rebuild/r8` 保存まで行ってください。
