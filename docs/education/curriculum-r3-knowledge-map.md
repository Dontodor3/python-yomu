# 知識体系の分類地図 R3.2
本資料は学習順序とは別の、執筆者用の概念関係。矢印の意味を統一せず、包含、部分、構文役割、実行時の関係、用途、参照を区別する。学習者には該当する段階で必要な部分だけを表示。ここにある概念の全詳細を初出節で要求しない。初出候補→本学習→再訪はcurriculum-r3.jsonで管理。Python仕様は3.14の公式参照に照合し、実行環境の版と異なる場合は明記する。

|関係領域|一般概念とPython固有の境界|分類・関係・対照例|導入→体系化|
|---|---|---|---|
|問題・手順・実行|問題と仕様、手順を記述するアルゴリズム、プログラム、実行は一般概念。Pythonはプログラミング言語で、CPythonはその実装の一つ|同じ問題を複数のアルゴリズムで解ける。同じアルゴリズムを複数言語で実装できる。プログラムは記述/実行対象、プロセスは実行中のOS管理単位。|run/expect → algorithm/computer-system|
|文字・記号・トークン|文字/記号は一般的概念、演算子は言語の構文/意味上の役割、トークンは字句解析の単位|3.14では識別子・キーワードはNAME、演算子・区切りはOPなど。+と=はOPでも構文上の役割が違う。and/or等はキーワードトークン。OPと意味上の演算子は同じ集合ではない。|run（記号）→ operator → symbols/token/assignment-symbol|
|名前・識別子・予約語|名前は対象を指定する仕組み。識別子は名前を記述するための言語上の要素。キーワードは言語固有|scoreという文字列と変数名のscoreは区別。ifはキーワード、"if"は文字列リテラル。3itemsは単一識別子にならない。数字が後続するitem3とは異なる。|name/name-rules → token|
|リテラル・値・型|値と値を表す記述は別。リテラルは言語の記法の一種|Python 3.14の字句上のリテラルは数値・文字列・bytes等。True/False/Noneはキーワードで構文上は定数を表すatom。リスト/辞書/集合の記述はdisplay。12と"12"は表示が同じでも異なる型の値。|value/type → token/expression-statement|
|式・文・行|式は評価を通じて対象を得る構文（正常完了の場合）。文は実行の構文単位。物理行はテキスト上の行|3と3+4は式。x=3+4は代入文、右辺は式。print(x)は呼出し式であり単独の文として使えば式文。if/def/forは複合文。論理行と文数は常に1対1ではない。|expr/name/statement/define/if-basic → lines/expression-statement|
|代入・等価・代入式|代入の意味は言語の実行モデルによる。数学の等号と同一ではない|Pythonの通常のx=3は代入文。公式がassignment operatorと呼ぶことと式の演算子分類は別。x==3は比較式、(x:=3)は代入式。+=は対象と型によって変更または再束縛を伴う。|name/compare → assignment-symbol/assign-advanced|
|オブジェクト・値・型・名前|オブジェクトはPythonのデータモデルの抽象。型、値、同一性を持つ。変数の概念は他言語と同じではない|名前はオブジェクトに束縛される。同じ名前が別対象へ再束縛される場合と、対象の値が変更される場合は別。等価だが同一でない2リスト。型/クラスとインスタンスの関係、クラス自体も対象。|type/name/object-min → mutate/object-model/identity/typing/class-purpose|
|関数・呼出し・メソッド|関数、インターフェース、引数は一般概念。Pythonでは関数はオブジェクトであり、呼び出せるものは通常の関数に限らない|defは定義文、f(3)は呼出し式。仮引数は定義、引数は呼出し。printの表示と返値Noneを区別。メソッドは対象と結び付く呼出し、型オブジェクトも呼び出し可能。|call/return-value/define → call-frame/arguments/effects/function-values/class-method|
|条件・真偽・制御|条件による実行経路の選択は一般概念。Pythonの真理値テスト・and/or返値は固有仕様|比較の多くはboolを返す。条件には他の値も使える。if文は分岐、条件式は値を得る式。and/orは短絡し選択したオペランドを返す。|compare/if-basic/boolean-logic → short-circuit/truthiness/conditional-expression|
|データ構造・型・コレクション|抽象データ型は扱える操作と性質による抽象。具体的な型・実装とは別の軸|list/tuple/strはシーケンス、dictはマッピング、setは集合。Pythonの各型はオブジェクトの型。リストは型でも具体的なデータ構造でもある。可変/不変、ハッシュ可能、順序、重複は別軸。|sequence/mutate → choose-structure/hashable/object-model|
|反復・イテラブル・イテレータ|反復は一般制御構造。Pythonの反復プロトコルは固有仕様|forはイテラブルから進行するイテレータを得て要素を処理。rangeはリストではない。イテレータは進行状態を持つ。yieldを使うジェネレータは遅延して値を生む仕組み。|for-items/range → iteration/lazy|
|失敗・例外・テスト|仕様に対する失敗は一般概念。Pythonの例外は伝播・捕捉の仕組み|構文エラー、実行時例外、論理誤りを比較。例外は意図的に発生させ捕捉もできる。トレースバックは観察材料。テストは期待と実結果の比較、デバッグは原因の特定・修正。|expect/boundary → failure-kinds/debug/test-oracle|
|データ・表記・符号化・保存|データの意味、表記、符号化、記録媒体は別|数12、文字列"12"、UTF-8のbytes、JSON文書、ファイルを区別。浮動小数点数の近似と表示の丸めは別。CSV/JSONは形式、DBMSは管理ソフト。|data-flow/value → number-model/encoding/file-io/json/db|
|環境・モジュール・ライブラリ|OS、処理系、プロセス、作業ディレクトリ、依存は環境概念。モジュール・パッケージの規則は言語固有|Python言語とCPython、端末とシェル、ファイルとモジュール、importパッケージと配布物、ライブラリとフレームワークを区別。APIは呼出し契約でWeb限定ではない。|run（局所説明）→ language/run-modes → env/module/packages/docs-api|
|要求・設計・テスト・運用|要求/仕様、設計、実装、検証、配備は工程・成果物の分類|要求と実現手段、受入基準とテストケース、単体/結合/受入/回帰の軸、カバレッジと正しさ、コード版と保存データの版を区別。|expect/function-contract → test-level/requirements/design-model/deploy/rollback|
|ネットワーク・外部システム・安全|通信方式とAPI契約、UIと処理、DBとSQL、認証と認可は別|HTTPは通信プロトコル、JSONは表現形式、HTTP APIは契約。DBは保存するデータの体系、DBMSは管理ソフト、SQLは問い合わせ言語。認証は主体の確認、認可は操作の許可。|network/http/api-contract → db/python-db/app-layers/trust|
|AI協働と証拠|生成、指示、実行、判断を区別。AIは実装・説明・テスト生成を支援できるが証拠とは別|コードが実行可能でも仕様適合は未証明。AIの説明、公式仕様、実行結果、独立期待値を別の証拠として扱う。変更権限、秘密、差分、履歴を検証。|expect → ai-test → ai-read/ai-security/ai-record|

## 使用時の注意
この表は厳密な全Python分類を一度に教えるための目次ではない。分類の根拠・文法版・例外・他言語との比較は個別節で確認する。3.14の字句仕様ではoperator/delimiterの分類を共通OPとして扱うことに留意。式の正常評価、文の実行、字句上の分類を混同しない。語の正式定義と例を辞典に同期し、表面カードはその節で理解に必要な意味だけに限定。