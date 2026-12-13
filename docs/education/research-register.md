# プログラミング教育研究台帳

## 2026-12-13 記号バッチの原典確認（該当箇所のみ）
- https://plato.stanford.edu/entries/peirce-semiotics/ ：冒頭の三項関係と記号分類。記号の形と対象・解釈を区別する背景に使用。一理論を一般概念の唯一の定義にしない。
- https://www.cl.cam.ac.uk/teaching/1718/DiscMath/RLFA-notes.pdf ：スライド7〜10。有限アルファベット、有限記号列、列の集合としての形式言語を確認し1.5とformal辞典へ反映。講義全体を精読したとはしない。
- https://docs.python.org/3.12/reference/lexical_analysis.html ：operators/delimitersと字句単位。+=の字句分類と動作を別軸で説明。標準ライブラリtokenizeの分類と混同しない。
- https://cs50.harvard.edu/python/notes/0/ ：初回コード、引用符・変数・出力の導入部分。具体的結果から少しずつ変更する構成を参照。変数のcontainer比喩は本教材の参照モデルへそのまま移さない。
- https://utokyo-ipp.github.io/1/1-1.html ：簡単な算術計算とコード/結果の並置。Notebookの式自動表示と本教材のprintによる表示は異なるため、操作や説明を直接転用しない。
- https://www.raspberrypi.org/blog/using-primm-to-teach-programming-a-new-short-course-for-educators/ ：PRIMMの公開実践解説。読む・予測・実行・理由の調査という設計を参照。成人独学での効果を実証したという意味ではない。
- https://s23.cs251.com/Text/03_Languages_Encodings_and_Problems/contents.html も比較したが、その資料は無限列も扱う。本バッチでは有限列を扱うCambridgeの定義に範囲を固定。検索で見つけた説明を無批判に統合しない。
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

## v13.11 公式資料の照合
Python公式リファレンスの字句解析（https://docs.python.org/3/reference/lexical_analysis.html）、チュートリアルのエラー・例外（https://docs.python.org/3/tutorial/errors.html）、処理系の利用（https://docs.python.org/3/tutorial/interpreter.html）を確認。コメント、字句単位、解析と例外、対話とファイル実行を区別する。実行環境の版固有の詳細は教材の実行結果で確認する。

## v13.12 公式仕様の再確認
2026-12-13: Python 3.12公式リファレンスの式（https://docs.python.org/3.12/reference/expressions.html）、単純文（https://docs.python.org/3.12/reference/simple_stmts.html）、複合文（https://docs.python.org/3.12/reference/compound_stmts.html）、字句解析（https://docs.python.org/3.12/reference/lexical_analysis.html）を閲覧。名前の評価とNameError、式文、名前への代入と変更可能な対象への代入、複合文の節・スイート、物理行と論理行の関係を本文に反映。説明図は実装内部の完全な再現ではない。

## v13.13 公式資料照合
Python 3.12データモデル（https://docs.python.org/3.12/reference/datamodel.html）、組み込み型（https://docs.python.org/3.12/library/stdtypes.html）、組み込み関数（https://docs.python.org/3.12/library/functions.html）を閲覧。オブジェクトの値・型・同一性、コンテナの不変性、型と比較・真偽判定、型の取得と所属の判定を整理。独立学習者による理解度の検証とは区別する。

## v13.14 公式仕様照合
2026-12-13 Python 3.12単純文（https://docs.python.org/3.12/reference/simple_stmts.html）、実行モデル（https://docs.python.org/3.12/reference/executionmodel.html）、データモデル（https://docs.python.org/3.12/reference/datamodel.html）、字句解析（https://docs.python.org/3.12/reference/lexical_analysis.html）を閲覧。名前への代入、可変対象の要素への代入、名前解決、左から右の代入、累算代入の対象評価、字句分類を確認。ローカルPythonで追加3コードと3.3.3の2コードの期待出力一致を確認。
