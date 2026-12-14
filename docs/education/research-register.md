# プログラミング教育研究台帳
更新日：2026-12-12

本台帳は研究の閲覧可能な要旨・公開説明から抽出した設計判断であり、全論文の全文精読や研究結果の再解析を済ませたとは主張しない。研究の対象者・言語・指導環境と本教材（成人の独学・AIコード読解）の違いに注意する。Python仕様は公式リファレンスで別途確認する。

## R01 Qian & Lehman (2017), Students’ Misconceptions and Other Difficulties in Introductory Programming: A Literature Review
- 資料：https://doi.org/10.1145/3077618
- 確認した知見：文献レビュー。初学者の困難を文法・概念・問題解決などの側面から検討する。誤答を単なる不注意とみなさず、なぜその予測になったかを調べる。
- 本教材への適用（設計上の判断）：全章：概念の混同ごとに反例・誤答解説を作る。

## R02 Sorva (2013), Notional Machines and Introductory Programming Education
- 資料：https://eric.ed.gov/?id=EJ1042409
- 確認した知見：研究レビュー。実行中にコンピュータが何を行うかという概念モデルが初学者にとって重要な難所。
- 本教材への適用（設計上の判断）：2〜4章・7〜10章：式の評価、名前の束縛、状態、実行経路を順に示す。図は実装上のメモリアドレスと混同させない。

## R03 Lister et al. (2004), A Multi-National Study of Reading and Tracing Skills in Novice Programmers
- 資料：https://cseweb.ucsd.edu/~bsimon/pubs/abstracts/iticse2004wg.html
- 確認した知見：多国間研究。基礎的なコード読解・実行追跡の脆弱さが確認された。
- 本教材への適用（設計上の判断）：コードを見て答えを予測し、実行し、行ごとの変化を説明する。コード生成を読解より先に要求しない。

## R04 Sentance, Waite & Kallia (2019), Teaching Computer Programming with PRIMM: A Sociocultural Perspective
- 資料：https://doi.org/10.1080/08993408.2019.1608781
- 確認した知見：13校493人（11〜14歳）を対象とする比較研究。Predict, Run, Investigate, Modify, Makeの段階的指導。
- 本教材への適用（設計上の判断）：読解中心の成人独学に適用する際には、予測→実行→理由の調査→小変更→AIへの設計指示とする。学校での結果をそのまま成人独学の効果と断定しない。

## R05 Margulieux et al. (2020), Reducing withdrawal and failure rates in introductory programming with subgoal labeled worked examples
- 資料：https://doi.org/10.1186/s40594-020-00222-7
- 確認した知見：初級プログラミングで解答例の機能的な小目標を明示する指導の研究。
- 本教材への適用（設計上の判断）：各コードの解説を『対象の取得』『計算』『新しい対応の設定』など目的のある手順に分ける。単なる逐語訳を避ける。

## R06 Sorva, Karavirta & Malmi (2013), A Review of Generic Program Visualization Systems for Introductory Programming Education
- 資料：https://eric.ed.gov/?id=EJ1042414
- 確認した知見：可視化システムの研究レビュー。可視化に有望な証拠はあるが、学習者の関与などの効果については細部まで確立されていない。
- 本教材への適用（設計上の判断）：図の目的を決め、状態・操作・予測・結果を対応させる。図を増やすことを成果指標にしない。

## R07 Mayer (2012), Principles for Reducing Extraneous Processing in Multimedia Learning
- 資料：https://www.cambridge.org/core/books/abs/cambridge-handbook-of-multimedia-learning/principles-for-reducing-extraneous-processing-in-multimedia-learning-coherence-signaling-redundancy-and-spatial-and-temporal-contiguity-principles/C98AB3A6CE760DD63C048936EA0B3B44
- 確認した知見：整合性・手掛かり・近接性等のマルチメディア学習原理。
- 本教材への適用（設計上の判断）：図のそばに必要な説明を置き、色や矢印の意味を予告する。不要な装飾・リンク・離れた凡例を減らす。

## R08 Mayer (2017), Using multimedia for e-learning
- 資料：https://doi.org/10.1111/jcal.12197
- 確認した知見：コンピュータを使う教材の複数の設計原則をレビュー。
- 本教材への適用（設計上の判断）：難しい概念の前提を先に導入し、情報量を調整し、操作可能な図を段階的に提示する。

## R09 Analysis of school students' misconceptions about basic programming concepts (2022)
- 資料：https://doi.org/10.1111/jcal.12643
- 確認した知見：Python初学者について、式と評価結果、再代入、名前と値、型、実行順序、値の交換などの誤解を報告。
- 本教材への適用（設計上の判断）：4章：代入前後の参照先、式と値、二つの名前の共有、交換を診断問題にする。

## R10 Raspberry Pi Foundation, Computing pedagogy
- 資料：https://www.raspberrypi.org/teach/pedagogy
- 確認した知見：研究を踏まえた実践資料。読解、追跡、誤解への対応、概念の具体化と再抽象化。
- 本教材への適用（設計上の判断）：研究レビューと区別して実務の指針に使う。

## R11 Raspberry Pi Foundation, Quick Reads
- 資料：https://www.raspberrypi.org/teach/pedagogy/quick-reads
- 確認した知見：教員向け実践資料群。学習の依存関係、観察、コード読解など。
- 本教材への適用（設計上の判断）：次章制作前に該当項目を確認。学習者の誤答を記録して設計を更新する。

## R12 PRIMM project research
- 資料：https://computingeducationresearch.org/projects/primm/
- 確認した知見：研究プロジェクトの紹介と文献案内。
- 本教材への適用（設計上の判断）：読解・改変に向けた段階を設計する際の文献入口。

## R13 Analysis of student misconceptions using Python as an introductory programming language
- 資料：https://research-portal.st-andrews.ac.uk/en/publications/analysis-of-student-misconceptions-using-python-as-an-introductor/
- 確認した知見：Pythonの抽象化に伴う変更・共有・コピー・副作用等の学習上の課題を扱う研究。
- 本教材への適用（設計上の判断）：4章・8章：共有された可変オブジェクトと新規オブジェクトを分け、前後の状態を観察する。

## Pythonの仕様確認先
- データモデル：https://docs.python.org/3.12/reference/datamodel.html
- 実行モデル：https://docs.python.org/3.12/reference/executionmodel.html
- 式：https://docs.python.org/3.12/reference/expressions.html
- 単純文：https://docs.python.org/3.12/reference/simple_stmts.html
- 複合文：https://docs.python.org/3.12/reference/compound_stmts.html
- 組み込み型：https://docs.python.org/3.12/library/stdtypes.html
- 組み込み関数：https://docs.python.org/3.12/library/functions.html
- データ構造：https://docs.python.org/3.12/tutorial/datastructures.html
- コピー：https://docs.python.org/3.12/library/copy.html
- 浮動小数点：https://docs.python.org/3.12/tutorial/floatingpoint.html
- Unicode：https://docs.python.org/3.12/howto/unicode.html

## 更新規則
各章着手時に対象概念の教育研究と仕様を再確認し、追加・訂正した知見、適用対象、限界を記録する。文献を並べるだけでは完了とせず、誤解・説明・演習の具体的な変更を監査台帳に記載する。

## v13.3 適用記録
既存R01、R02、R03、R05、R07の考え方を節別の比較読解に反映。6.1は表記・値・型、6.3は規則と目的、6.4はコードの文字・得られた文字列・出力の混同を対象とする。Python 3.12の組み込み関数・字句解析を参照した。教育研究の新規の全文精読や独立した理解度評価を行ったという意味ではない。

## v13.9 公式仕様との照合
2026-12-13：Python 3.12公式リファレンスの式（https://docs.python.org/3.12/reference/expressions.html）、組み込み関数（https://docs.python.org/3.12/library/functions.html）、組み込み型（https://docs.python.org/3.12/library/stdtypes.html）を参照。優先順位と評価順序、連鎖比較、短絡評価とand/orの値、数値変換・round、文字列の操作を区別。教材の独自図と例は各節の読解目的に合わせて検査する。

## v13.10 仕様照合
2026-12-13: Python 3.12公式リファレンスの複合文（https://docs.python.org/3.12/reference/compound_stmts.html）、組み込み型（https://docs.python.org/3.12/library/stdtypes.html）、用語集（https://docs.python.org/3.12/glossary.html）を参照。条件付き実行、真偽判定、シーケンス、辞書、集合、ハッシュ可能性の区別を本文に反映。実装を説明する簡略モデルと実装仕様を混同しない。

## v13.10復元後の調査・適用（2026-12-13）
- Harvard CS50P Lecture 0 https://cs50.harvard.edu/python/notes/0/ ：短い動作するコードから関数・変数・文字列・引数へ段階的に発展させる構成を参照。教材ではコードを読んで結果を予測し、観察した結果から定義へ進む。
- 東京大学「Pythonプログラミング入門」1-1 https://utokyo-ipp.github.io/1/1-1.html ：数値演算、記号の変更、結果、型の違いを実行可能な例で提示。ノートブックの暗黙の表示と本サイトの通常ファイルのprintによる表示は区別する。
- Allen Downey, Think Python 3e 第1章 https://allendowney.github.io/ThinkPython/chap01.html ：実例、演算、型、語彙、練習の関係を参考にする。単語の定義の暗記を目的としない。
- Raspberry Pi Foundation https://www.raspberrypi.org/teach/pedagogy および https://computingeducationresearch.org/projects/primm/ ：PRIMM（予測、実行、調査、変更、制作）のうち予測、実行、調査を本教材の読解・検証中心の目的へ適用。サイトの教育指針の参照であり、独立学習者評価の実施ではない。
- Python 3.12字句解析 https://docs.python.org/3.12/reference/lexical_analysis.html ：文字、トークン、キーワード、演算子、区切り記号の分類と改行・字下げを確認。標準ライブラリのトークン分類と混同しない。
- Stanford Encyclopedia of Philosophy, Peirce’s Theory of Signs https://plato.stanford.edu/entries/peirce-semiotics/ ：記号・対象・解釈の関係を参考にする。記号論の詳細や形式言語の数学的定義は本編の必要な導入と分ける。

## v13.17 第1章の調査（2026-12-13）
CS50P Lecture 0 https://cs50.harvard.edu/python/notes/0/ と東京大学Pythonプログラミング入門1-1 https://utokyo-ipp.github.io/1/1-1.html を参照し、実行結果の観察、ノートブックの暗黙表示と通常スクリプトの出力の違いに着目。Python 3.12公式チュートリアル https://docs.python.org/3.12/tutorial/interpreter.html で対話モードとファイル実行の区別を確認。Raspberry Pi Foundation https://www.raspberrypi.org/teach/pedagogy の学習の支援、誤解を検出する形成的評価の原則を用い、既存問題を保ちつつ誤解の識別問題を追加。CS50x Week 0 https://cs50.harvard.edu/x/weeks/0/ のカリキュラムの概要も参照。教材の全文や教育実証を代用するものではない。

## v13.18 第2章：読解・誤概念・実行モデルの調査（2026-12-13）
- Sorva (2013), Notional Machines and Introductory Programming Education, https://eric.ed.gov/?id=EJ1042409 （抄録確認）。実行時の概念モデルを明示し、構文木の枝は評価時系列やデータ移動ではないこと、lenの戻り値と画面出力は異なることを区別する。実装詳細を初学者向け概念モデルと混同しない。
- Lister et al. (2004), A Multi-National Study of Reading and Tracing Skills in Novice Programmers, https://cseweb.ucsd.edu/~bsimon/pubs/abstracts/iticse2004wg.html （抄録確認）。読解とトレースを重視する根拠。2.1.2の二行ファイルの先頭出力の有無、2.3.3の構文木の読み取りを確認問題にした。原研究は本サイトの有効性の直接検証ではない。
- Sentance, Waite, Kallia (2019), PRIMM研究 https://eric.ed.gov/?id=EJ1217966 および研究プロジェクト概要 https://computingeducationresearch.org/projects/primm/ 。予測→実行→調査の段階を活用し、正常なコードと近接する誤例を比較する。全節に一律のテンプレートは強制しない。
- Raspberry Pi Foundation https://www.raspberrypi.org/teach/pedagogy および https://www.raspberrypi.org/teach/pedagogy/quick-reads ：誤概念、worked examples、code tracing、学習グラフの考え方を参照。説明を短くするのではなく、同時に扱う未習概念を絞り、必要な前提をその場で提示する。
- University of Helsinki Python Programming MOOC 2026, https://programming-26.mooc.fi/part-1/4-arithmetic-operations/ ：括弧付き・なしの計算比較、演算子と数の型の関係を参照。2.3.3の構造の比較、2.3.5の整数/整数の正常時の結果型の説明へ適用。細部の正確性は公式仕様を優先する。
- Aalto OpenCS Introduction to Programming https://opencs.aalto.fi/en/courses/introduction-to-programming （概要・検索結果確認。詳細ページ取得は不可）：コード読解、実行、AI活用、値・型・状態の学習順序を参照。第3〜4章への接続を今後検討する。
- UC Berkeley CS61A Composition https://cs61a.org/articles/composition/ ：読者の理解に資する名前と記述を重視。price等の英訳ではなくコード内での役割を説明する。
- Ericson et al. (2022) Parsons Problems and Beyond: Systematic Literature Review and Empirical Study Designs, https://iticse22-parsons-problems.github.io/ （研究概要確認）。第2章後半でコードの並べ替え・分類問題の適用を検討。効果を本教材に対して未検証のまま断定しない。
- Python 3.12 Expressions https://docs.python.org/3.12/reference/expressions.html 、Simple statements https://docs.python.org/3.12/reference/simple_stmts.html ：式とリテラル、名前評価、括弧、式文、通常の代入を確認。公式仕様の記述と説明用模式図の範囲を区別する。
資料は今回実際に取得した本文・抄録・概要の範囲で参照。論文全文を読了したという意味ではない。既存のCS50P・東京大学・Think Pythonの参照と併用し、教育的有効性の人間評価は別工程。

## v13.19 言語比較の根拠（2026-12-13）
- Python 3.14 Simple statements https://docs.python.org/3.14/reference/simple_stmts.html ：代入文は右辺の評価、名前の束縛・再束縛、変更可能な対象への代入を扱う。式文の評価と対話環境の自動表示も確認。
- C declarations https://www.cppreference.com/c/language/declarations 、initialization https://www.cppreference.com/c/language/initialization 、assignment https://en.cppreference.com/c/language/operator_assignment ：宣言と初期化を分け、Cの代入が式であることを確認。C23等の例外的な宣言形式を一般化せず、関数内のint変数に限定した。
- Python compound statements https://docs.python.org/3.14/reference/compound_stmts.html 、C statements https://en.cppreference.com/c/language/statements ：文の所属を決める字下げと中括弧の比較に適用。
- Harvard CS50x 2026 Week 6 https://cs50.harvard.edu/x/notes/6/ ：CとPythonの比較による導入の参考。教育的有効性の独立評価ではない。比較は代入と文の所属に限定し、Cを前提にしない。

## v13.20 追加参照
Python 3.14.11公式 Lexical analysis（https://docs.python.org/3.14/reference/lexical_analysis.html）、Expressions（https://docs.python.org/3.14/reference/expressions.html）、Simple statements（https://docs.python.org/3.14/reference/simple_stmts.html）の取得内容を参照。字句・構文の区別、式文、括弧、コメントの説明に適用。University of Helsinki Python MOOC 2026のGetting started（https://programming-26.mooc.fi/part-1/1-getting-started/）とProgramming terminology（https://programming-26.mooc.fi/part-2/1-programming-terminology/）の検索結果、Harvard CS50x Lecture 6（https://cs50.harvard.edu/x/notes/6/）の取得ページを参照。コメントと実行の区別・具体例から用語に進む設計の参考。全文精読・独立教育効果検証ではない。

## v13.21 追加参照（2026-12-13）
- Python公式 Data model https://docs.python.org/3.14/reference/datamodel.html 、Execution model https://docs.python.org/3.14/reference/executionmodel.html 、Simple statements https://docs.python.org/3.14/reference/simple_stmts.html の検索結果を参照し、型・値・同一性、名前の束縛、要素代入、累算代入を区別。
- OpenStax Introduction to Python Programming 3.3 Variables revisited https://openstax.org/books/introduction-python-programming/pages/3-3-variables-revisited の検索結果を参照。変数・対象・参照を区別する構成の参考。
- Johnsonほか Analysis of Student Misconceptions Using Python as an Introductory Programming Language https://eprints.gla.ac.uk/203059/ の要旨、Analysis of school students' misconceptions about basic programming concepts https://doi.org/10.1111/jcal.12643 の検索結果：値ではなく式を保存する誤解、再代入、型、実行順序、交換を重点にする。比較言語の必要性に関する原研究の結論は本教材への直接の効果検証ではない。
- Variables in Practice (2023) https://doi.org/10.1145/3587102.3588857 、Surveying Upper-Secondary Teachers on Programming Misconceptions (2025) https://doi.org/10.1145/3702652.3744227 の検索結果：箱の比喩、代入でオブジェクトが複製される誤解、変数が式を保持する誤解を確認。名前と対象を分ける説明を優先。論文全文精読ではない。

## v13.22 追加参照（2026-12-13）
- Python 3.14.11 Expressions（https://docs.python.org/3.14/reference/expressions.html）、Built-in Types（https://docs.python.org/3.14/library/stdtypes.html）、Built-in Functions（https://docs.python.org/3.14/library/functions.html）：剰余、連鎖比較、論理演算、丸め、split、スライス、入出力の規則を確認。splitの連続区切りは公式該当箇所を確認。
- Python Floating-Point Arithmetic（https://docs.python.org/3.14/tutorial/floatingpoint.html）、decimal（https://docs.python.org/3.14/library/decimal.html）：有限精度と表示、十進計算にも丸めが生じる場合を区別。
- Python Lexical analysis（https://docs.python.org/3.14/reference/lexical_analysis.html）、Unicode guide（https://docs.python.org/3.14/howto/unicode.html）：raw文字列、f文字列、Unicode符号位置と符号化を確認。
- cppreference C arithmetic operators（https://cppreference.com/c/language/operator_arithmetic）、Order of evaluation（https://en.cppreference.com/c/language/eval_order）：C99以降の整数除算と通常の二項加算の評価順序。比較は必要箇所に限定。
- Helsinki Python MOOC 2026 Part 1–2（https://programming-26.mooc.fi/part-1/ 、https://programming-26.mooc.fi/part-2/）：演算・入力・入力検証の具体例から学ぶ構成を参照。FIE 2023 Focus on Early Misconceptions in the Use of Variables and the Assignment Operator（https://ieeexplore.ieee.org/abstract/document/10342943）要旨、ICER 2025 Surveying Upper-Secondary Teachers on Programming Misconceptions（https://doi.org/10.1145/3702652.3744227）検索結果：演算評価、入力出力要求、短絡の誤解を重視。全文精読や教育効果の実証ではない。

## v13.23 追加参照（2026-12-14）
- Python 3.14.11 Compound statements https://docs.python.org/3.14/reference/compound_stmts.html §8.1の取得本文を参照。複数節のifの評価順序と未評価、順次・分岐・反復を区別。
- Python 3.14.11 Data structures https://docs.python.org/3.14/tutorial/datastructures.html 、Built-in Types https://docs.python.org/3.14/library/stdtypes.html 、copy https://docs.python.org/3.14/library/copy.html 、Glossary https://docs.python.org/3.14/glossary.html の取得内容を参照。組み込みコレクション、参照、辞書キー、set、浅い/深いコピーの規則を確認。copyのmemoによる共有保持の説明を8.5に適用。
- Helsinki Python MOOC 2026 Part 4 https://programming-26.mooc.fi/part-4/ と Part 5 https://programming-26.mooc.fi/part-5/ の構成を参照。リスト・参照・辞書・タプルの教育上の順序比較に利用。
- Explain Trace: Misconceptions of Control-Flow Statements (2023) https://www.mdpi.com/2073-431x/12/10/192 の方法・結果・考察・限界を読んだ。67人の大学初年次学生、10,799件の回答から条件の順序・複数分岐の実行・ブロックの終端などの誤概念が報告された。第7章の未評価、実行経路、分岐後の文の説明と診断問題の検討に適用。単一教育機関の調査なので本教材の対象者への頻度の一般化はしない。
- Naude, Denny, Luxton-Reilly (2024) Anti-patterns in students’ conditional statements https://hdl.handle.net/10044/1/118527 の公開要旨。独立if/else・入れ子・条件式の理解とコードの読みやすさを比較する資料。ICER 2025 https://doi.org/10.1145/3702652.3744227 の検索結果から、条件の否定を使った二つのifとif/elseが副作用のため等価とは限らない点を7.5に適用。ACM本文は取得不可。全文精読・本教材の効果検証ではない。
- cppreference C Array declaration https://en.cppreference.com/c/language/array 、Other operators https://en.cppreference.com/c/language/operator_other 、if statement https://en.cppreference.com/c/language/if の検索結果を参照。配列の要素型・長さ、条件演算子の条件先行評価、中括弧の比較を確認。
## v14.0-alpha.1（2026-12-14）
Python 3.14の公式字句解析 §2.2, §2.3, §2.4, §2.7 の取得本文、式 §6.2、単純文 §7.1–7.2 の取得本文を参照。3.12との分類差を明示する。3.14: NAMEに識別子/通常・ソフトキーワード、+=等はassignment_operator、=はother_delimiter。公式自身が演算子/区切り記号に明確な形式境界がないと説明。式と文は構文の分類、出力は処理の一種として区別する。PRIMMポータル https://primmportal.com/ の説明を参照し、予測→実行→各部の調査を重視。過去の設計文書 education_design_v2.md（全67行）を読み返し、初期構想の学習順を再設計に採用。過去の参照の誤URL（3.14/builtins/stdtypes.html）を正しいlibrary/stdtypes.htmlに修正した。

## v14.0-alpha.3（2026-12-14）
- [英国Teach Computing: Understanding Computer Systems](https://teachcomputing.org/courses/CO212/understanding-computer-systems) の取得検索結果。中等教育の入力・処理・出力モデル、ハードウェア・ソフトウェア、OSの機能を扱うことを確認。第1章の学習範囲比較に利用。コース教材全体の精読ではない。
- [英国のComputing学習指導要領](https://www.gov.uk/government/publications/national-curriculum-in-england-computing-programmes-of-study/national-curriculum-in-england-computing-programmes-of-study) のKey stage 3取得箇所を確認。状態と振る舞いのモデル、複数アルゴリズムの比較、プログラム設計と評価の扱いを1.4、1.7、1.9の概念範囲の参考にした。
- [Raspberry Pi Foundation: Computing pedagogy](https://www.raspberrypi.org/teach/pedagogy/) の取得本文（原則、誤概念の検出、具体的な課題による設計と評価、コード読解・追跡）を参照し、第1章の図・設問・AI生成コードの検証へ適用。教育効果の独立実証ではない。
- [Python 3.14公式チュートリアル §2.1](https://docs.python.org/3.14/tutorial/interpreter.html) の対話型実行とファイル実行の記述、および [IDLE公式資料](https://docs.python.org/3.14/library/idle.html) のShell/Editorと任意モジュールの記述を確認。1.5・1.6の説明を照合。IDLEをすべての環境に付属すると断定しない。

## v14.0-alpha.4（2026-12-14）
- Python 3.14公式言語リファレンス：字句解析 https://docs.python.org/3.14/reference/lexical_analysis.html 、式 https://docs.python.org/3.14/reference/expressions.html 、単純文 https://docs.python.org/3.14/reference/simple_stmts.html 、データモデル https://docs.python.org/3.14/reference/datamodel.html の取得本文を参照。式・文、代入・代入式、オブジェクトの値・型・同一性、可変性、名前の関係を確認した。細かな字句分類は初心者必須知識から分離。
- PRIMM https://primmportal.com/ と Sorvaのnotional machine論文の公開要旨を参照。実行前の予測、実行結果の調査、名前と対象の対応の説明を具体例に適用。教材の学習効果を独立に実証したものではない。

## alpha.5
Python 3.14公式仕様の実行モデル（https://docs.python.org/3.14/reference/executionmodel.html）、単純文§7.2・7.2.1（https://docs.python.org/3.14/reference/simple_stmts.html）、式§6.5・6.10・6.11・6.16（https://docs.python.org/3.14/reference/expressions.html）、組み込み関数（https://docs.python.org/3.14/library/functions.html）を確認。通常代入と累算代入の評価順序、代入先の評価回数、名前の束縛、累乗と単項演算、比較と論理演算の意味を照合。OpenStax Introduction to Python Programming §3.3 Variables revisited（https://openstax.org/books/introduction-python-programming/pages/3-3-variables-revisited）の参照図・オブジェクト特性・コード追跡の教育例を比較資料として参照。本文・図は独自作成。学習効果の独立実証ではない。


## alpha.8
Python 3.14公式リファレンスの式（https://docs.python.org/3.14/reference/expressions.html）および単純文（https://docs.python.org/3.14/reference/simple_stmts.html）、組み込み型（https://docs.python.org/3.14/builtins/stdtypes.html）を再照合。式のまとまりと評価順序、累算代入、整数の床除算、論理演算の説明を対象とした。教材の日本語理解可能性の独立検証ではない。

## R6 第1章 run の改稿前調査（2026-12-14）

対象は 4e62a34 の第1節。既習のPython記法を要求せず、記述・実行・計算・表示の違いを、自分で読んだ新しい行の結果とその理由で説明できることを目標にする。以下は採否の根拠で、改稿後の審査は別に行う。

- [Python 3.12 §7.1](https://docs.python.org/3.12/reference/simple_stmts.html#expression-statements) と [3.14 §7.1](https://docs.python.org/3.14/reference/simple_stmts.html#expression-statements) の本文を比較した。標準の対話モードでは、式だけの文の結果が `None` 以外ならその表現を自動で出す。教材の通常欄では `7 + 5` だけで答えは表示されず、画面の「（出力なし）」は教材側の案内である。「表示欄が空」は実際の案内と食い違う。まずこの足し算に範囲を絞り、実行方法の比較は run-modes に委ねる。全環境で同じ表示になるとは教えない。
- [Python 3.14 Calls](https://docs.python.org/3.14/reference/expressions.html#calls) と [組み込み関数 print](https://docs.python.org/3.14/library/functions.html#print) の引数の評価と出力先、末尾の文字を確認した。追加問1で括弧の内側の仕事を尋ねながら「足し算の結果9を表示します」と解説すると、どこが表示を担うかが曖昧になる。内側で9を得て、`print` が受け取った9を文字として出し、標準の設定では改行する、と分ける。教材ではその文字が画面に現れる。出力先を変更する記法や引数の分類は初回の予測に不要。
- 国際教材台帳 U01 の [Helsinki Python Programming MOOC 2026, Getting started](https://programming-26.mooc.fi/part-1/1-getting-started/) で、複数の表示を上から追う例と、括弧内に計算を書く例を確認した。一行ごとにどの結果を出すかを追う構成を採る。引用符の有無、掛け算と優先順位まで比較する例は、表示の有無を判断する初回には前提が増える。初回は加算に揃える。[CS50P, Indoor Voice](https://cs50.harvard.edu/python/psets/0/indoor/) の課題文では英字の大小を変え、句読点と空白は保つ。何が変わり何が保たれるかを問う観点を写真の表示順と画像の中身の比較に用いる。対話入力を要する課題そのものは通常欄で扱わない。両教材の採点環境は未検証。
- 教育研究台帳 R01 の [Lister ほかの公開要旨](https://cseweb.ucsd.edu/~bsimon/pubs/abstracts/iticse2004wg.html) で、7か国の受講者に対する短いコードの結果予測と補完課題の区別を確認。R03 の [PRIMM の授業設計](https://primmportal.com/) で、用意されたコードを読み、予測してから実行して照合する段階を確認した。旧稿で9・11を先に明かした二行は実演に使える。到達確認には別の数を使い、予測前には解答を伏せる。出力順を逆にした場合と、前行の答えを次行に加えた場合を別々に診断する。学校の授業手順を独学に応用する設計判断であり、日本語の初学者やAI利用者への効果は未測定。研究論文の全編を再検証したものではない。
