# R8 引き継ぎ資料（第Ⅱ部 第3章 B03：第2回 `3.2` 完全制作完了・2026-12-26）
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
| `3.1` | `git-setup`（`virtual: true`） | Gitの仕組みと初期設定 | **完了（第1回 `7cc3398`）**：`33,310` 字・SVG 4枚・折り畳み6件 |
| **`3.2`** | `git-basics`（既存ID・`git-stage-sim`） | **変更の記録・履歴の確認・差分（diff）** | **完了（今回）**：`34,826` 字・純地の文 `4,910` 字・SVG **4枚（`図5`〜`図8`）**・折り畳み行解説 **10件**・Git 2.56.1実出力 |
| `3.3` | `git-branch`（既存ID・`git-branch-sim`） | ブランチ・マージ・コンフリクト・一時退避 | **次回（第3回）** |
| `3.4` | `env-check`（既存ID・`env-diag-sim`） | 変更の取り消し・安全な復旧・環境点検 | 第4回予定 |
| `3.5` | `review-diff`（既存ID・`diff-audit-sim`） | GitHubの実践（認証・共有・PR・Issues・Fork） | 第5回予定 |
| `3.6` | `B03-check` | 第3章 章末問題（6問・Q6折り畳み） | 維持（最後にリンク再点検） |

### 今回（第2回：`3.2`）の完了内容
- **`3.2 変更の記録・履歴の確認・差分（diff）`（`3-2-1`〜`3-2-10`）**：
  - `3-2-1` 3つのローカル領域（**`図5` SVG**：作業ツリー・ステージング・ローカルリポジトリ＋`diff` 比較範囲）
  - `3-2-2` ファイルの4状態とライフサイクル（**`図6` SVG**：`Untracked` / `Unmodified` / `Modified` / `Staged`）
  - `3-2-3` `git status`（通常表示＋`--short` 2列表示・Git 2.56.1実出力・`MM` 状態を含む7パターン表）
  - `3-2-4` `git add` の5指定（ファイル名 / `-u` / `-A` / `.` / `-p`）比較表と事故防止
  - `3-2-5` `git commit`（`-m`・良いメッセージの原則・`--amend` でハッシュが `87be994 → 1b69c3c` へ変化する実出力）
  - `3-2-6` `git log`（`--oneline` / `--graph --decorate` / `--stat` / `-p` / `-n`）と `git show` 実出力
  - `3-2-7` 統一差分（unified diff）と `git diff` vs `git diff --staged`（**`図7` SVG**：`MM sales.py` 2差分比較、**`図8` SVG**：統一差分1行分解、両コマンド実出力、AI変更5項目点検）
  - `3-2-8` `.gitignore` 全書式＋`git check-ignore -v` 実出力＋追跡済みファイルを外す `git rm --cached`（実ファイルが残る `ls -la` 実出力）
  - `3-2-9` 1ファイルの連続操作通し実例（8コマンド）
  - `3-2-10` よくある疑問 Q&A 6選
  - 旧フィールド（`bridgeHtml` / `diagramHtml` / `afterHtml`）を空にして曖昧語・重複を完全に排除。既存ラボ `git-stage-sim` は2ミッションとも正常動作。

---

## 2. 最新の4区分ステータス
1. **制作保存**：`rebuild/r8`（`part2-b03.json`・`HANDOFF.md` をコミット・プッシュ。正確なコミットIDは終了報告と `git log -1` を参照）。
2. **ビルド**：`/tmp/r8-build/python-yomu-remix.html`（`5,211,654` 文字 / `8,236,861` バイト、SHA256 `37cc040c470564462d2a9092d61f34311cbd1a1bb2045bfdb9f22d3c65683f66`）。
   - `r8_verify.py --mode part2 --chapters B03 --strict-tone`：**全工程 PASS**（`B03`: **100点**・サイズ `241,639B`・5ページ・`prose/sec=5620`・SVG 15枚・`pre=50`・`tone=clean`・警告0件／辞書836語）。
3. **学習体験・検査**：
   - 実施済み：`check_lock` PASS、`audit_consistency --strict-tone` PASS（警告0）、`audit_part2_depth` PASS 100、`test_part2_glossary` PASS、`test_remix` PASS（`part2_count=76`）、`3.2` の既存ラボ `git-stage-sim` 2ミッション完了確認、PC 1280px・スマホ 393px の横はみ出し **0px**・JSエラー0件、新設SVG全4枚（`図5`〜`図8`）およびPC/スマホ展開状態の目視確認。
   - 未実施：外部CDN（Pyodide）実実行、利用者ご自身による試読確認。
   - 小さな補足：既存R7見出し（`3.2 変更前後を保存し比較する`）がページタイトル `<h1>` の直下に表示される点は第5回仕上げ時にまとめて確認予定（表示・動作は正常）。
4. **利用者に届く版**：**https://dontodor3.github.io/python-yomu/**（`gh-pages` コミット **`9c1ad62`** へ自動更新済み）。`main` は未更新。

---

## 3. 推奨思考レベルと続行指示全文
- **次の作業（第3回）**：**第3章 `3.3 ブランチ・マージ・コンフリクト・一時退避`（`git-branch`）** だけを、`3.1`・`3.2` と同等の密度・Git 2.56.1実出力・複数SVG・素のコマンド＋折り畳み行解説でゼロから徹底構築する（既存ラボ `git-branch-sim` 維持）。
- **推奨思考レベル**：**高**（ブランチと `HEAD` の動き・Fast-forward/3-wayマージ・コンフリクト完全再現・`stash`・`rebase` の注意点を実出力と複数SVGで漏れなく作るため）。
- **続行指示全文**：
  > `3.1`・`3.2` と同等の密度・基準で、次は **第3章 `3.3 ブランチ・マージ・コンフリクト・一時退避`（`git-branch`）だけ** をゼロから徹底的に作り直してください。`main` を直接編集しない理由・ブランチと `HEAD`（ポインタの動き）・ブランチ操作（`git branch`／`git switch`／`-c`／名前変更／`-d` vs `-D`）・未コミット変更時のブランチ切替と `git stash`（`push`／`list`／`show`／`apply`／`pop`／`drop`）・マージ2方式（Fast-forward／3-way）のグラフとファイル変化・コンフリクト完全再現→マーカー3行解説→解消→テスト→`add`・`commit`（および `merge --abort`）・`git rebase` の仕組みと共有ブランチ禁止原則・Feature Branch ワークフローを、Git 2.56.1 実出力＋複数SVG＋素のコマンド＋折り畳み `<details class="line-guide r8-line-guide">` で丁寧に仕上げてください（既存ラボ `git-branch-sim` 維持・曖昧語禁止・`#` コメント禁止・第9〜14章と `main` は触らないこと）。完了したら `r8_verify.py`・PC／スマホ目視確認・`gh-pages` 更新・`rebuild/r8` 保存まで行ってください。
