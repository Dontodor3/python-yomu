"""Part I targeted fixes from independent review 440ffa5, round 2.
This module runs only on reviewed Part I stable IDs. No changes to frozen inputs.
"""
import html
import re

FIXED_CODE = '''import csv
import json

def save_total(source, destination):
    with open(source, encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None or 'amount' not in reader.fieldnames:
            raise ValueError('amount列がありません')
        total = 0
        for row in reader:
            amount = int(row['amount'] or '')
            if amount < 0:
                raise ValueError('負数は使えません')
            total += amount
    with open(destination, 'x', encoding='utf-8') as f:
        json.dump({'total': total}, f)
    return total'''

DEMO_CODE = '''from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as folder:
    root = Path(folder)
    source = root / 'sales.csv'
    destination = root / 'summary.json'
    source.write_text('amount\\n4\\n7\\n', encoding='utf-8')
    print(save_total(source, destination))
    print(json.loads(destination.read_text(encoding='utf-8')))
    print(source.read_text(encoding='utf-8').strip())'''

def code_block(code):
    return '<pre><code>' + html.escape(code) + '</code></pre>'

def change(l, old, new, *, required=True):
    n = l['body'].count(old)
    if required:
        assert n == 1, (l['stable_id'], old[:80], n)
    if n:
        l['body'] = l['body'].replace(old, new)

def apply_content(cand, part1):
    by = {l['stable_id']: l for l in cand if l.get('stable_id') in part1}
    # Small bridges before the first code uses, not general duplicate lectures.
    l = by['decompose']
    change(l, '<pre><code>def validate(prices):',
           '<p>ここからは、金額が不正なときに計算を中断する記法を使います。<code>raise ValueError</code> は「値が不適切」という例外を発生させます。<code>try</code> の本体がその例外を起こすと残りを飛ばして <code>except ValueError</code> の本体へ移り、例外なしなら <code>else</code> が実行されます。詳しい扱いは13.2で学びます。まずは検証・計算・表示のどの関数が担当するかを追ってください。</p><pre><code>def validate(prices):')
    # Fast-route prerequisite bridges: do not depend on skipped chapters.
    l = by['convert']
    change(l, 'ここまでに、小数にはわずかな誤差が出ることや、目的に応じた丸めの考え方を見てきました。同じように、', '小数を扱うfloatでは、数を有限の精度で近似するため誤差が生じることがあります（第12章で詳しく扱います）。')
    l = by['class-attributes']
    change(l, 'この仕組みは、第10章（関数を組み合わせる設計）で見た「可変な既定値 <code>items=[]</code> が使い回される現象」と<strong>まったく同じ原因</strong>です。関数では <code>def</code> の実行時、クラスでは <code>class</code> 文の実行時に、それぞれ一度だけリストが作られます。',
           'リストを作る処理が何回実行されるかに注目します。クラスの定義を一度実行して作ったリストは、複数のインスタンスから参照できます。一方、初期化の中でリストを作ると、インスタンスを作るたびに別のリストができます。関数の可変な既定値にも似た共有が生じます（発展10.2）。')
    l = by['file-io']
    change(l, 'ファイルの場所をパスで指定し、文字の符号化方式も合わせます。', 'ファイルの場所を表す記述をパスと呼びます。例えばdata/source.txtはdataというディレクトリの中のsource.txtを示します。文字の符号化方式も保存時と読み込み時で合わせます。')
    l = by['hashable']
    change(l, '前節までで、リストは辞書のキーにできないことを一度見ました。この節では、', '辞書では整数や文字列をキーにできますが、リストはキーにできません。この節では、')
    l = by['method']
    change(l, 'インプレース操作（append / sort 等）は戻り値が None なので再代入しない。',
           'append・sort はリストを変更し、Noneを返すため、変更後のリストを得ようとして再代入しない。popは取り出した要素を返す。', required=False)
    l = by['token']
    change(l, '後続章のmatch文', 'パターン照合を行う発展的なmatch文（本編では扱いません）')
    l = by['module']
    change(l, '同じ名前でも、通常は「実行中のスクリプトと同じディレクトリ → 標準ライブラリ → 追加インストールしたライブラリ」の順で探します。',
           'まず読み込み済みのモジュールを確認し、通常は組込み・凍結モジュールなどの探索を経て、検索パス上のファイルを探します。スクリプトを直接実行すると、そのスクリプトのディレクトリが検索パスの先頭付近に置かれるのが通常です。起動方法や設定で順序は変わります。')
    l = by['encoding']
    change(l, '扱えるのは電気のオン（<code>1</code>）とオフ（<code>0</code>）の並びだけです。',
           'デジタル情報は0と1の並びとして表現します。0と1は論理的な値で、実際の記憶装置や通信回線では電圧などさまざまな物理状態によって実現されます。')
    change(l, '十進法への直し方は「上の桁 × 16 ＋ 下の桁」だけです。',
           '十六進法の2桁なら、十進法へ直す計算は「上の桁 × 16 ＋ 下の桁」です。桁が増えた場合は各桁に16の累乗を掛けて足します。例えば3042は3 × 16³ + 0 × 16² + 4 × 16 + 2です。')
    change(l, '英数字を 1 バイト、ひらがなや多くの漢字を 3 バイト、絵文字などを 4 バイト',
           'ASCII範囲の英数字を1バイト、ひらがなや多くの漢字を3バイト、多くの絵文字を構成するコードポイントを4バイト')
    change(l, '<strong>文字化け</strong>は、たとえば UTF-8 で保存したバイト列 <code>[227, 129, 130]</code>（本来は「あ」）を、別の規則（たとえば Shift_JIS）の表で無理やり文字に引き直してしまうときに起きます。',
           '<strong>文字化け</strong>は、保存時と異なる符号化方式で復号できてしまい、本来とは異なる文字列になる現象です。例えばUTF-8の「あ」のバイト列<code>[227, 129, 130]</code>をShift_JISとして厳密に復号しようとすると、文字化けした文字列が返るのではなくUnicodeDecodeErrorになります。誤った方式でも復号が成功する場合と失敗する場合を区別します。')
    l = by['dataclass']
    change(l, '<p>標準ライブラリdataclassesを利用すると、',
           '<p>ここでは、Pythonが用意する別のモジュールから機能を借ります。<code>from dataclasses import dataclass</code> は標準ライブラリdataclassesのdataclassを、このファイルで呼び出せる名前として利用する指定です。モジュールの詳細は15.1で確認します。</p><p>標準ライブラリdataclassesを利用すると、')
    l = by['multi-file-check']
    change(l, '<h3>章末評価</h3><p>必須問題では複数ファイル、起動条件、版管理、APIの実在性、深いコピー、テスト結果、型注釈を確認します。環境診断の追加問題と正規表現の問題は任意で、飛ばして構いません。端末の模擬診断・実ログ・コードの予測を混同せず、判断の根拠を説明してください。</p>',
           '<h3>二つのファイルで実行を追う</h3><p>同じディレクトリに次の二つのファイルがあるとき、端末で<code>python main.py</code>を実行します。最初の欄はprices.pyの内容です。関数amountは数量nを受け取り70倍した値を返します。</p>'+code_block('def amount(n):\n    return n * 70')+
           '<p>次はmain.pyです。最初の行でpricesモジュールを読み込み、その次の行でpricesのamountに3を渡します。関数の本体が210を返してから、その値がprintの引数になり210が表示されます。定義元のファイルが自動的に入口になるわけではありません。</p>'+code_block('import prices\nprint(prices.amount(3))')+
           '<div class="edu-terminal"><span>画面出力</span><pre>210</pre></div><p>必須問題ではこの種のファイルの読み込みと、実行入口による分岐を追います。その他の開発環境やツールの模擬問題は任意の参照です。</p>')
    # The required exercise contains type annotations, while short-route
    # learners may not have opened the optional annotations chapter.
    change(l, '定義元のファイルが自動的に入口になるわけではありません。', '定義元のファイルが自動的に入口になるわけではありません。必須問題には<code>def amount(n: int) -&gt; int:</code>という形も出ます。<code>n: int</code>は引数に整数を想定すること、<code>-&gt; int</code>は整数を返すことを示す型注釈です。この注釈自体が値を変換・検査するわけではないため、呼出しと戻り値の追い方は上の例と同じです。')
    # Do not reuse pre-reorganization question numbers.
    l['body'] = re.sub(r'（問4・問7・問9）', '', l['body'])
    # 16.2: retain deliberately defective example, explicit specification and test table; repair follows.
    l = by['automation-mini']
    change(l, 'この節は選択実習（任意・飛ばしてよい）です。基本ルートの修了条件には影響しません。',
           'この節は第Ⅰ部の総合実践です。通常経路・短縮経路の両方で、仕様を定め、AIの提案を検証し、修正して確かめる流れを学びます。')
    change(l, '<pre><code>from pathlib import Path',
           '<p>まず仕様に対して不完全な提案を読みます。<code>TemporaryDirectory</code> と <code>Path</code> は教材専用の一時フォルダを用意する準備です。実際に集計する行の <code>sum(int(row[\'amount\']) for row in csv.DictReader(f))</code> は、各データ行の数量を整数に変換して順次足す、という意味です。ここでは簡潔な記法を暗記せず、後で通常のfor文に展開した修正版と比べます。</p><pre><code>from pathlib import Path')
    change(l, '5つの検査条件', '次の検査条件')
    change(l, '<tr><td><code>amount</code> 列欠落</td><td>拒否して保存しない</td><td><code>KeyError</code> で停止（検証処理は未整備）</td></tr>',
           '<tr><td>完全に空のファイル</td><td>拒否し保存しない</td><td>不合格（0を保存）</td></tr><tr><td>別のヘッダーのみ（other）</td><td>拒否し保存しない</td><td>不合格（0を保存）</td></tr><tr><td>別のヘッダーとデータ行</td><td>拒否し保存しない</td><td>KeyErrorで停止し保存しない（明示検証なし）</td></tr><tr><td>amountにabc</td><td>拒否し保存しない</td><td>ValueErrorで停止し保存しない</td></tr>')
    l['body'] += '<h3>仕様を満たすように修正する</h3><p>保存より先に全データを検査します。見出しを調べ、各数量を整数へ変換し、負数を拒否してから合計に加えます。途中で例外が起きた場合は関数が中断されるので、保存処理へ進みません。すべての検査が終わってからxモードで新しいファイルを作成します。次はその処理をまとめた関数です。</p>'+code_block(FIXED_CODE)+         '<p>教材専用フォルダで正常例を実行します。上の関数定義の後に下のコードを続けて実行すると、戻り値・保存したJSONを再び読み込んだ内容・元のCSVを順に表示します。フォルダの準備は実演のためで、実データの上書きを伴いません。</p>'+code_block(DEMO_CODE)+         '<div class="edu-terminal"><span>画面出力</span><pre>11\n{\'total\': 11}\namount\n4\n7</pre></div><p>同じ関数に正常4,7・ヘッダーのみ・空ファイル・別ヘッダーのみ・別ヘッダーとデータ・abc・負数を与えて確かめます。正常とヘッダーのみは11と0を保存し、他はValueErrorまたは入力の例外で保存前に中断します。正常な入力であっても出力先が既存ならFileExistsErrorとなり、既存内容を維持します。元のCSVはどの場合にも変更しません。列名amountを含む教材用CSVを対象とし、任意の壊れたCSVの完全な検証や書込み中の故障への対策まではここでは扱いません。</p>'
    # Keep the alternative, row-exclusion specification as optional extension of the real practice,
    # not a new required lesson hidden in the chapter-end recap.
    gate = by['development-base-gate']
    m = re.search(r'<section class="remix-callout" aria-label="第Ⅰ部総合ミニ課題">.*?</section>',gate['body'],re.S)
    assert m
    ext = m.group()
    ext = ext.replace('第Ⅰ部総合ミニ課題：観測CSVを読み、不正行を除いて集計し、JSONに保存する','発展：不正な行だけ除外し、集計結果をJSON文字列で表示する')
    ext = ext.replace('観測CSVの検証・集計・JSON保存の流れ図','観測CSVの検証・集計・JSON表示の流れ図').replace('invalidへ記録して除外','errorsへ記録して除外').replace('正常件数と合計値','項目別の合計値').replace('集計値と除外件数','集計値とエラー一覧').replace('既存があれば上書き防止','文字列を画面に表示').replace('不正行を黙って0に置き換えず件数を残す','不正行を黙って0に置き換えず理由を残す')
    ext = ext.replace('CSV文字列を読み、','CSV文字列（見出しと各データレコードがそれぞれ1物理行に収まるもの）を読み、')
    ext = ext.replace('除外した行の番号と理由','除外した行の物理行番号（先頭行を1とする）と理由')
    assert 'for line_no, row in enumerate(reader, start=2):' in ext
    ext = ext.replace('for line_no, row in enumerate(reader, start=2):', 'for row in reader:\n        line_no = reader.line_num')
    ext = ext.replace('</code></pre>', '</code></pre><p><code>reader.line_num</code>は読み取った物理行の累計です。この例では各レコードを1行に限定しているので、空白行が読み飛ばされても元の行番号を取得できます。例えば見出しの次が空白行で、その次の行が不正なら3と記録します。</p>', 1)
    ext = re.sub(r'<p class="remix-note">※ このページの総合評価.*?</p>','',ext,flags=re.S)
    l['body'] += '<details class="remix-extension"><summary>発展：別の仕様（不正行だけを除外する場合）</summary><p>上の仕様は一つでも不正な行があれば保存しません。次の仕様では、正常な行だけを集計するという別の判断を採用します。ファイル保存ではなく、JSON文字列の表示を目標とします。</p>'+ext+'</details>'
    gate['body'] = gate['body'][:m.start()]+gate['body'][m.end():]
    change(gate,'必須問題は仕様、実行環境、変更管理、効率、評価順、表現、複数ファイル、入出力、クラスです。型注釈の追加問題は任意・飛ばしてよい問題です。',
           '必須問題は仕様と境界の検査、文字の表現、複数ファイル、入出力、クラスの共有状態を確認します。開発ツールなどの追加問題は任意です。')
    change(gate, '空なら0という仕様です。', '空なら0という仕様です。<code>sum(row[\'count\'] for row in rows)</code>は、rowsの各辞書rowからcountの値を取り出して足す記法です。通常のfor文で合計を0から更新するのと同じ考え方で、空なら足す値がないので0を返します。ここではこの簡潔な記法の暗記を要求しません。')
    # Preserve question identity, choices, and answer keys. Distinguish the
    # intentionally optional lexical taxonomy from practical reading goals.
    for i, reason in {
        3: 'Pythonの字句分類を厳密に調べる発展問題。用語分類の暗記は必須ではない。',
        4: '通常の代入文を式の位置に置く誤りを発見し、構文エラーと実行時の誤りを区別する。',
        9: '比較では値が変化せず、複合代入では値が更新されることを実行順に読む。',
        12: '公式字句文法の細分類を参照する発展問題。分類名の暗記は必須ではない。',
    }.items():
        by['syntax-check']['extra_questions'][i-1]['requirement_reason'] = reason
    # Question identity and choices remain untouched.
    q = by['object-check']['extra_questions'][11]
    q['question'] = q['question'].replace('整数だけを含む二行以上の記録','整数だけを含む二行以上のリストのリスト（二行目は空でない）')
    q = by['annotations']['extra_questions'][1]
    q['feedback'] = [s.replace('入力の型を実行時に必ず拒否','型条件に適合しない入力を実行時に拒否') for s in q['feedback']]
    by['automation-mini']['question'] = '16.2の最初の（欠陥のある）提案は正常データで合計11を保存できました。何を追加で調べますか？'
    # Existing derivations are preserved. Strengthen a representative group of
    # short misconception-specific notes where the reasoning was only a label.
    notes = {
      ('development-base-gate',1,1): '1は仕様でも実装でも受理されます。0は仕様では拒否、実装のn >= 0では受理されるため、不一致を検出できます。',
      ('development-base-gate',1,2): '2は仕様でも実装でも受理される通常例です。境界の0を渡すと初めて受理・拒否の違いが現れます。',
      ('object-model',2,1): '整数8がint型のインスタンスです。intは型を表すクラスであり、整数8のインスタンスではありません。',
      ('object-check',2,1): '内容の等しいリストでは==がTrueになります。別々に作ったリストのisはFalseですが、同じ対象を参照する名前同士ならisはTrueになります。',
      ('representation-check',3,0): 'intで0008という文字列は整数8に変換できます。しかしstrで戻したとき、先頭のゼロは復元されず8になります。',
      ('representation-check',3,1): 'intで得られるのは整数8です。値が増えるのではなく、先頭のゼロという表記が失われることが問題です。',
      ('file-check',5,0): 'wは既存ファイルを開いた時点で内容を切り詰めるため、上書きしない仕様に反します。xなら既存時に例外となります。',
      ('file-io',1,0): 'wは同名の既存ファイルがあれば内容を切り詰めます。既存の出力を守るには新規作成専用のxを使います。',

      ('mutate',1,2): 'aを新しいリストに結び直しただけです。bは最初のリスト[1, 2]を指したままなので[9, 2]には変わりません。',
      ('control-check',8,1): 'outerは真ですがinnerは偽なのでAではなく内側のelseからBが表示されます。Dは分岐の外で実行されます。',
      ('accumulate',0,0): '5は加算前の初期値です。3を足した回で8、2を足した回で10となり、forの外のprintが10を表示します。',
      ('nested-data',2,0): '外側リストの位置0には辞書が存在するのでIndexErrorではありません。辞書にキーyがないためKeyErrorです。',
      ('structure-check',4,2): 'Kは登録済みでその値は0です。getは値が0かどうかではなくキーの有無で既定値4を使うかを決めます。',
      ('structure-check',11,1): '8はRの履歴の位置0にある初回の値です。位置1を指定しているので二回目の9です。',
      ('loop-check',6,0): '各回はprintより先にn -= 1を実行するため最初は3ではなく2です。nが0になった回も表示してから条件を再評価します。',
      ('sequence-check',9,1): 'bは変更されたリストを参照します。最初のprint(b)は[2, 3, 8]、次のprint(r)はappendが返したNoneを表示します。',
    }
    for (sid,qi,j),note in notes.items():
        q=([by[sid]]+by[sid].get('extra_questions',[]))[qi]
        old=q['feedback'][j]
        if '選んだ答えについて：' in old:
            q['feedback'][j]=old.split('選んだ答えについて：')[0]+'選んだ答えについて：'+note
    return cand

def align_required_reasons(cand, part1):
    for l in cand:
        if l.get('stable_id') not in part1:
            continue
        for q in [l]+l.get('extra_questions',[]):
            reason=q.get('requirement_reason','')
            # Preserve the educational reason but remove the obsolete flag prefix.
            if reason:
                reason=re.sub(r'^(?:必須|任意)[：:]\s*','',reason)
                q['requirement_reason']=('必須：' if q.get('required',True) else '任意：')+reason
