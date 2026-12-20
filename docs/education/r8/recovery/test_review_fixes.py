"""Targeted author regressions, no independent review or publication."""
import json, re, tempfile, sys
from pathlib import Path
from review_fixes import FIXED_CODE, DEMO_CODE
from review_line_guides import observe, make_guide
from build_comparison import data
import contextlib, io

def test_capstone():
    namespace={}
    exec(FIXED_CODE,namespace)
    save=namespace['save_total']
    with tempfile.TemporaryDirectory() as d:
        root=Path(d)
        for i,(text,value) in enumerate([
            ('amount\n4\n7\n',11),('amount\n',0),('',None),
            ('other\n',None),('other\n4\n',None),('amount\nabc\n',None),('amount\n-4\n7\n',None)
        ]):
            src=root/f'{i}.csv'; dst=root/f'{i}.json'
            src.write_text(text,encoding='utf-8')
            if value is None:
                try:save(src,dst)
                except ValueError:pass
                else:raise AssertionError(text)
                assert not dst.exists()
            else:
                assert save(src,dst)==value
                assert json.loads(dst.read_text())=={'total':value}
            assert src.read_text()==text
        dst=root/'existing.json';dst.write_text('preserve')
        src=root/'0.csv'
        try:save(src,dst)
        except FileExistsError:pass
        else:raise AssertionError('existing file overwritten')
        assert dst.read_text()=='preserve'
    buf=io.StringIO()
    with contextlib.redirect_stdout(buf):exec(DEMO_CODE,namespace)
    assert buf.getvalue()=="11\n{'total': 11}\namount\n4\n7\n"

def test_trace():
    assert observe('total = 0\nfor n in [2,2]:\n    total += n\nprint(total)')[1][3]==['2','4']
    assert observe('def f(n):\n    n += 2\n    return n\nx = 6\nprint(f(x), x)')[1][2]==['8']
    assert observe('print(sorted(["a","ccc","bb"],key=lambda x:len(x)))')[2][1] == ["['a', 'bb', 'ccc']\n"]
    assert observe('x = 4\ntry:\n    x = int("abc")\nexcept ValueError:\n    pass')[1].get(3) is None
    assert '通常終了しない' in make_guide('n = 3\nwhile n > 0:\n    print(n)')
    assert '198' not in make_guide('n = 3\nwhile n > 0:\n    print(n)')
    assert observe('print([i for i in range(4)])')[2][1]==['[0, 1, 2, 3]\n']
    assert observe('print(hash("abc"))') is None
    assert observe('for x in set(["X","Y"]):\n    print(x)') is None
    assert observe('print(1)\nprint(memoryview(b"x"))') is None
    assert '    print(n)' in make_guide('for n in [1,2]:\n    print(n)')


def test_control_clauses():
    normal='try:\n    n=int("15")\nexcept ValueError:\n    print("error")\nelse:\n    print(n)\nfinally:\n    print("done")'
    prior='<p><b>5行目</b> <code>else:</code><br>上の条件に当てはまったため、この else の分岐は選ばれない。</p>'
    g=make_guide(normal,prior)
    assert 'tryの本体から例外が伝わらず' in g and '選ばれない' not in g
    assert '本体に進んだ回がある' in g and '出力：15' in g
    abnormal=normal.replace('"15"','"abc"')
    assert 'except ValueError:</code><br>tryの本体で' in make_guide(abnormal)
    assert '出力：error' in make_guide(abnormal)
    mixed='def f(x):\n    try:\n        n=int(x)\n    except ValueError:\n        print("err")\n    else:\n        print(n)\nf("5")\nf("abc")'
    assert make_guide(mixed).count('本体に進んだ回がある')==2
    loop='for x in [1,2]:\n    if x==1:\n        continue\nelse:\n    print("done")'
    assert 'ループがbreakで中断されず' in make_guide(loop)
    assert '出力：done' in make_guide(loop)
    assert '出力：done' not in make_guide(loop.replace('continue','break'))
    assert '対応するif・elifの条件がすべて偽' in make_guide('if False:\n    print(0)\nelse:\n    print(1)')
    static=normal.replace('int("15")','int(input())')
    assert observe(static) is None
    assert '本体に進んだ回がある' not in make_guide(static)

def test_html(candidate_path, baseline_path):
    _,old=data(Path(baseline_path).read_text(),'data')
    _,new=data(Path(candidate_path).read_text(),'data')
    ids=set(json.loads(Path(__file__).with_name('part1-ids.json').read_text()))
    ao={l['id']:l for l in old};an={l['id']:l for l in new}
    assert ao.keys()==an.keys()
    n=0
    for k,l in an.items():
        prior=ao[k]
        if l.get('stable_id') not in ids:
            assert l==prior,k
            continue
        qq=[l]+l.get('extra_questions',[])
        pq=[prior]+prior.get('extra_questions',[])
        assert len(qq)==len(pq)
        for q,p in zip(qq,pq):
            assert q['correct']==p['correct'] and q['options']==p['options'],k
            assert len(q['feedback'])==len(q['options'])
            n+=1
        assert not re.search(r'WindowsPath\(|<list_iterator object at|Field\(name=',l['body'])
    assert n==658
    for l in new:
        if l.get('stable_id') in ids:
            assert not re.search(r'<pre class="prediction">(?:(?!</pre>).)*</pre>\s*<details class="line-guide">',l['body'],re.S), l['id']
    # Check actual generated optional CSV, not a duplicated implementation.
    import html
    ext=next(l for l in new if l.get('stable_id')=='automation-mini')['body']
    csv_code=next(html.unescape(c) for c in re.findall(r'<pre><code>(.*?)</code></pre>',ext,re.S) if 'def summarize_csv(' in c)
    namespace={}
    with contextlib.redirect_stdout(io.StringIO()): exec(csv_code,namespace)
    summarize=namespace['summarize_csv']
    assert summarize('item,count\nA,3\nB,abc\n')['errors']==[(3,'数値でない','abc')]
    assert summarize('item,count\n\nA,abc\n')['errors']==[(3,'数値でない','abc')]
    assert 'reader.line_num' in ext and '物理行番号' in ext
    traces=json.loads(re.search(r'const traces=(.*?), targets=',Path(candidate_path).read_text()).group(1))
    for key in ['R3-11.5/1','R3-11.6/0','R3-11.7/9']:
        assert 'tryの本体から例外が伝わらず' in traces[key]
        assert '本体に進んだ回がある' in traces[key]
    assert all('この else の分岐は選ばれない' not in g for g in traces.values())
    # Known false branch wording must not survive in actual generated Part I.
    assert all('この else の分岐は選ばれない' not in l['body']+l.get('detail','') for l in new if l.get('stable_id') in ids)
    trace=next(l for l in new if l.get('stable_id')=='traceback')['body']
    assert re.search(r'<pre class="traceback-display".*?</pre>\s*<p>', trace, re.S), 'traceback is a diagnostic, not Python code'

    # Route includes all explicit prerequisite pages from review.
    ps=json.loads(Path(__file__).with_name('part1-pages.json').read_text())
    pages=[p for c in ps['chapters'] for p in c['pages']]
    assert len(pages)==70 and sum(p['fastTrack'] for p in pages)==51
    fast={sid for p in pages if p['fastTrack'] for sid in p['sections']}
    assert {'statement','unbound','method','hashable','token','encoding','handle','csv','json','automation-mini'}<=fast

if __name__=='__main__':
    test_capstone();test_trace();test_control_clauses()
    print('PASS capstone 8 boundary cases + demo, trace regression')
    if len(sys.argv)==3:
        test_html(*sys.argv[1:])
        print('PASS frozen data and question preservation, diagnostic separation and fast route')
