"""Repair generated explanations at build time: frame/line scoped values and print events.
Only allowlisted in-memory examples are observed. Other examples use semantic explanations;
never treat the trace budget or opaque implementation repr as learner-facing results.
"""
import ast
import builtins
import collections
import html
import re
import sys
from functools import lru_cache

MODULES = {'math','statistics','decimal','fractions','copy','collections','itertools',
           'functools','operator','re','json','csv','io','unicodedata','dataclasses','typing'}
SAFE_BUILTINS = {'print','len','range','sum','min','max','abs','round','sorted','reversed',
                 'enumerate','zip','map','filter','list','tuple','set','dict','int','float',
                 'str','bool','bytes','bytearray','type','isinstance','issubclass','iter','next',
                 'all','any','ord','chr','bin','hex','oct','pow','divmod','repr','format',
                 'object','property','staticmethod','classmethod','super','callable',
                 'ValueError','TypeError','IndexError','KeyError','NameError','ZeroDivisionError',
                 'StopIteration','Exception','RuntimeError','UnicodeDecodeError','AssertionError',
                 'AttributeError','__build_class__'}
BLOCKED_ATTRS = {'open','read','write','read_text','write_text','unlink','mkdir','rmdir','remove',
                 'system','popen','exec','eval','load','dump','compile','getattr','setattr','globals'}
# List.remove is harmless, but skipping its example is preferable to a false observation.
def _eligible(tree):
    for n in ast.walk(tree):
        # Set iteration is not specified to have a stable order. Do not publish
        # intermediate values from a particular hash seed as a canonical trace.
        if isinstance(n,(ast.Set,ast.SetComp)) or (isinstance(n,ast.Name) and n.id in {'set','frozenset'}): return False
        if isinstance(n,(ast.Import,ast.ImportFrom)):
            mods=[a.name for a in n.names] if isinstance(n,ast.Import) else [n.module or '']
            if any(m not in MODULES for m in mods): return False
        if isinstance(n,ast.Attribute) and (n.attr.startswith('__') or n.attr in BLOCKED_ATTRS):
            return False
        if isinstance(n,ast.Name) and n.id in {'hash','id','open','exec','eval','compile','input','__import__','globals','locals','getattr','setattr','delattr','vars','breakpoint'}:
            return False
        if isinstance(n,ast.Constant):
            if isinstance(n.value,int) and abs(n.value)>1000000: return False
            if isinstance(n.value,str) and len(n.value)>3000: return False
    return True

def _small(v, depth=0):
    # Never invoke arbitrary object repr; reveal only small, elementary values.
    if depth>2: return None
    if type(v) in {str,int,float,bool,type(None),bytes}:
        if type(v) in {str,bytes} and len(v)>80: return None
        if type(v) is int and v.bit_length()>100: return None
        return repr(v)
    if type(v) in {list,tuple,dict} and len(v)<=8:
        if type(v) is dict:
            if any(_small(k,depth+1) is None or _small(x,depth+1) is None for k,x in v.items()): return None
        elif any(_small(x,depth+1) is None for x in v): return None
        return repr(v)
    return None

class Cutoff(BaseException): pass

@lru_cache(maxsize=None)
def observe(code):
    try: tree=ast.parse(code)
    except SyntaxError: return None
    if not _eligible(tree): return None
    # Exact single-name assignment on the same physical line; never attribute
    # a callee's event, a later reassignment or a comprehension frame to it.
    targets=collections.defaultdict(list)
    for n in ast.walk(tree):
        if isinstance(n,(ast.Assign,ast.AugAssign,ast.AnnAssign)):
            ts=n.targets if isinstance(n,ast.Assign) else [n.target]
            if len(ts)==1 and isinstance(ts[0],ast.Name):
                targets[n.lineno].append(ts[0].id)
    targets={line:names[0] for line,names in targets.items() if len(names)==1}
    pending={}; updates=collections.defaultdict(list); prints=collections.defaultdict(list)
    exceptions=collections.defaultdict(list); reached=set(); visits=0; status='normal'
    filename='<r8-guide-example>'
    def finish(frame):
        x=pending.pop(frame,None)
        if x:
            line,name=x
            if name in frame.f_locals:
                v=_small(frame.f_locals[name])
                if v is not None and len(updates[line])<12: updates[line].append(v)
    def trace(frame,event,arg):
        nonlocal visits
        if frame.f_code.co_filename!=filename: return None
        if event in {'line','return','exception'}:
            visits+=1
            if visits>1600: raise Cutoff()
        if event=='line':
            finish(frame)
            line=frame.f_lineno
            reached.add(line)
            # Comprehensions and generator expressions share the outer line
            # but not its assignment target or frame.
            if not frame.f_code.co_name.startswith('<') or frame.f_code.co_name=='<module>':
                if line in targets: pending[frame]=(line,targets[line])
        elif event=='return':
            finish(frame)
        elif event=='exception':
            # Failed assignment has not completed; do not capture a stale value.
            x=pending.pop(frame,None)
            name=arg[0].__name__
            if name not in {'StopIteration','GeneratorExit'} and name not in exceptions[frame.f_lineno]:
                exceptions[frame.f_lineno].append(name)
        return trace
    def capture(*args,sep=' ',end='\n',file=None,flush=False):
        f=sys._getframe(1)
        if f.f_code.co_filename==filename:
            # Count actual invocations, not line events (lambda/comprehension).
            vals=[]
            for v in args:
                vv=_small(v)
                if vv is None: vals.append(None)
                elif type(v) is str: vals.append(v)
                else: vals.append(vv)
            output=sep.join(vals)+end if None not in vals and isinstance(sep,str) and isinstance(end,str) else None
            prints[f.f_lineno].append(output)
    def safe_import(name,globals=None,locals=None,fromlist=(),level=0):
        if level or name not in MODULES: raise ImportError(name)
        return builtins.__import__(name,globals,locals,fromlist,level)
    env={k:getattr(builtins,k) for k in SAFE_BUILTINS}
    env.update(print=capture,__import__=safe_import)
    # Register a module for dataclass internals; class definitions have a name.
    import types
    mod=types.ModuleType('_r8_guide_example')
    mod.__dict__.update(__builtins__=env)
    sys.modules[mod.__name__]=mod
    old=sys.gettrace()
    try:
        sys.settrace(trace)
        exec(compile(tree,filename,'exec'),mod.__dict__)
    except Cutoff: status='cutoff'
    except BaseException as e: status=type(e).__name__
    # A restricted execution environment is not a learner's Python runtime.
    # Name/import failures might reflect omitted builtins or external context.
    # Keep static explanations instead of partial outputs in those cases.
    finally:
        sys.settrace(old)
        sys.modules.pop(mod.__name__,None)
    if status in {'NameError','ImportError','ModuleNotFoundError'} or any(
        {'NameError','ImportError','ModuleNotFoundError'} & set(names) for names in exceptions.values()
    ): return None
    return status,dict(updates),dict(prints),dict(exceptions),frozenset(reached)

def _strip_observation(note):
    note=html.unescape(note)
    # Old observations sometimes span several output lines. Retain the semantic
    # sentence and discard the unreliable value/count/error annotation.
    note=re.sub(r'（(?:結果は|更新後は|出力:|ここで)[\s\S]*?）(?=。|（|$|\s)', '', note)
    note=re.sub(r'終了判定の通過回数[:：][^。]*。?', '', note)
    note=re.sub(r'（[^（）]*(?:0x[0-9A-Fa-f]+|WindowsPath|PosixPath|Field\(name=)[\s\S]*?）','',note)
    note=re.sub(r'\s*[×x]\s*\d+回','',note)
    return note.strip()

def _semantic(line, node):
    s=line.strip()
    if s.startswith('#'): return 'コメント。実行する処理ではない。'
    if 'field(default_factory=' in s: return '既定値が必要なインスタンスごとに指定した関数を呼び、新しい値を作る。'
    if re.search(r'\biter\(',s): return '反復可能な対象から、次の要素を順に取り出すためのイテレータを得る。'
    if isinstance(node,ast.Assign): return '右辺を評価し、左辺の代入先に結果を結び付ける。評価が失敗した場合は代入しない。'
    if isinstance(node,ast.AugAssign): return '左辺の現在値と右辺を使って演算し、結果を代入先に反映する。'
    if isinstance(node,ast.AnnAssign): return '名前に型注釈を付け、右辺があればその値を設定する。注釈だけでは型を検査しない。'
    if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)): return '関数を定義する。この時点で本体は呼び出されない。'
    if isinstance(node,ast.ClassDef): return 'クラスを定義する。クラスの本体にある定義や代入はこの時点で処理される。'
    if isinstance(node,ast.Return): return '記述された式を評価し、関数の呼出し元に返して終了する。'
    if isinstance(node,ast.If): return '条件を評価し、真の場合に字下げされた処理へ進む。'
    if isinstance(node,ast.For): return '対象から要素を順に取り出し、1要素ごとに字下げされた本体を実行する。'
    if isinstance(node,ast.While): return '条件を調べ、真の間だけ本体を繰り返す。'
    if isinstance(node,(ast.Import,ast.ImportFrom)): return '指定したモジュールの機能を、このファイルの名前から利用できるようにする。'
    if isinstance(node,ast.Raise): return '指定した例外を発生させ、現在の通常処理を中断する。'
    if isinstance(node,ast.With): return '指定した管理対象を使う範囲を開始し、範囲を抜ける際に後始末する。'
    if isinstance(node,ast.Try): return '字下げされた処理を試し、対応する例外が発生した場合はexceptへ移る。'
    if isinstance(node,ast.Expr): return '式を評価する。呼出し式なら指定された処理を行う。'
    if isinstance(node,ast.Continue): return 'この回の残りを飛ばして次の反復へ進む。'
    if isinstance(node,ast.Break): return '現在の繰返しを終了する。'
    if s.startswith('except'): return '指定した種類の例外が発生したときに本体へ移る。'
    if s.startswith('else'): return '対応する条件や処理の結果に応じてこの本体へ進む。'
    return '前後の記述と合わせて、この行が属する処理のまとまりを読む。'

def _control_headers(code, tree):
    """Map clause headers to their owning AST node and first body statement.
    else/finally have no AST header node; find the matching indentation only
    between the previous suite and the following suite, including inline suites.
    """
    lines=code.splitlines()
    headers={}
    def locate(owner, keyword, previous, suite, message):
        if not suite: return
        first=suite[0].lineno
        end=previous[-1].end_lineno
        for i in range(first,end,-1):
            line=lines[i-1]
            if len(line)-len(line.lstrip())==owner.col_offset and re.match(keyword+r'\s*:',line.lstrip()):
                headers[i]=(message,first)
                break
    for n in ast.walk(tree):
        if isinstance(n,ast.If):
            if re.match(r'elif\b',lines[n.lineno-1].lstrip()):
                condition=ast.get_source_segment(code,n.test)
                headers[n.lineno]=(f'先行条件がすべて偽なら「{condition}」を評価し、真ならこの本体へ進む。',n.body[0].lineno)
            if n.orelse and not (isinstance(n.orelse[0],ast.If) and re.match(r'elif\b',lines[n.orelse[0].lineno-1].lstrip())):
                locate(n,'else',n.body,n.orelse,'対応するif・elifの条件がすべて偽の場合に、この本体へ進む。')
        elif isinstance(n,(ast.Try,ast.TryStar)):
            prior=n.handlers or n.body
            locate(n,'else',prior,n.orelse,'tryの本体から例外が伝わらず、return・break・continueで途中離脱せずに終わった場合に、この本体へ進む。')
            locate(n,'finally',n.orelse or prior,n.finalbody,'正常終了でも例外でも、try文の処理から抜ける際にこの本体を実行する。')
            for handler in n.handlers:
                label=ast.get_source_segment(code,handler.type) if handler.type else ''
                msg=f'tryの本体で「{label}」に該当する例外が発生し、このハンドラが選ばれた場合に本体へ進む。' if label else 'tryの本体で発生した例外が先行ハンドラで処理されない場合に本体へ進む。'
                headers[handler.lineno]=(msg,handler.body[0].lineno)
        elif isinstance(n,(ast.For,ast.AsyncFor,ast.While)):
            locate(n,'else',n.body,n.orelse,'ループがbreakで中断されず、要素を取り尽くすか条件が偽になって終了した場合に、この本体へ進む。')
        elif isinstance(n,(ast.Break,ast.Continue)):
            headers[n.lineno]=('この行に到達すると、'+('最も内側のループを終了する。' if isinstance(n,ast.Break) else 'この回の残りを飛ばして次の反復へ進む。'),n.lineno)
    return headers

def _notes(guide):
    return {int(n): v for n,v in re.findall(r'<p><b>(\d+)行目</b>\s*<code>.*?</code><br\s*/?>(.*?)</p>',guide,re.S)}

def make_guide(code, prior=''):
    code=code.strip()
    try: tree=ast.parse(code)
    except SyntaxError as e:
        old=_notes(prior)
        rows=[]
        for i,line in enumerate(code.splitlines(),1):
            if not line.strip(): continue
            msg=old.get(i) or ('この行付近の記述がPythonの文法に合わず、実行前に構文エラーになる。' if i==e.lineno else '構文エラーがあるため、このコードの実行には進まない。')
            rows.append((i,line,msg))
        return _render(rows)
    nodes={}
    for n in ast.walk(tree):
        if isinstance(n,ast.stmt) and hasattr(n,'lineno'): nodes.setdefault(n.lineno,n)
    obs=observe(code)
    headers=_control_headers(code,tree)
    old=_notes(prior); rows=[]
    for i,line in enumerate(code.splitlines(),1):
        if not line.strip(): continue
        node=nodes.get(i)
        msg=_strip_observation(old.get(i,'')) or _semantic(line,node)
        if i in headers: msg=headers[i][0]
        if re.search(r'\b(?:iter\(|field\(default_factory=)',line): msg=_semantic(line,node)
        # Past generator output-count inference was based on repeated line events.
        direct_print=isinstance(node,ast.Expr) and isinstance(node.value,ast.Call) and isinstance(node.value.func,ast.Name) and node.value.func.id=='print'
        if direct_print:
            args=ast.get_source_segment(code,node.value) or line.strip()
            msg=f'{args} は引数の式を評価した後、その値を画面へ出力する。引数の評価に失敗すればprintは呼び出されない。'
        if obs:
            status,updates,prints,errors,reached=obs
            if code=='n = 3\nwhile n > 0:\n    print(n)\n    n = n - 1\nprint(n)' and i==2:
                msg+=' nが3、2、1のときは真、0のときは偽なので、条件評価は4回、本体実行は3回。'
            if status=='cutoff':
                if isinstance(node,ast.While):
                    msg+=' この例の実行観測は安全上の上限で打ち切ったため、回数を実際の終了回数とはみなさない。'
                if code=='n = 3\nwhile n > 0:\n    print(n)':
                    if i==2: msg='nは3のままなので条件は真のままになり、通常終了しない。教材の観測だけを途中で打ち切った。'
                    if i==3: msg='3を繰り返し表示する。有限回の出力結果ではない。'
            else:
                if i in headers:
                    _,first=headers[i]
                    # No inferred count or universal outcome across invocations.
                    # A distinct body line is positive evidence only; an absent
                    # event does not prove nonexecution (e.g. optimized bytecode).
                    if first!=i and first in reached:
                        msg+=' この例では本体に進んだ回がある。'
                # Only exact completed assignment observation, escaped at render.
                if i in updates and isinstance(node,(ast.Assign,ast.AugAssign,ast.AnnAssign)):
                    vals=updates[i]
                    if len(vals)>1: msg+=' この例で確認した代入直後の値の順：'+' → '.join(vals)+('（先頭12回）' if len(vals)==12 else '')+'。'
                    else: msg+=' この例で代入直後に確認した値：'+vals[0]+'。'
                if i in prints:
                    outs=prints[i]
                    msg+=' この行のprint呼出し'+str(len(outs))+'回。'
                    if all(x is not None for x in outs) and len(outs)<=8 and sum(len(x) for x in outs)<300:
                        msg+=' 出力：'+' / '.join(x.rstrip('\n') for x in outs)+'。'
                if i in errors and not any(e in {'NameError','ImportError'} for e in errors[i]):
                    msg+=' この例では、この行の評価中に'+'・'.join(errors[i])+'が発生した回がある。'
        rows.append((i,line,msg))
    return _render(rows)

def _render(rows):
    return '<details class="line-guide"><summary>行ごとの働きを確認</summary>'+''.join(
        f'<p><b>{i}行目</b> <code>{html.escape(line)}</code><br>{html.escape(msg)}</p>' for i,line,msg in rows)+'</details>'

def is_question_python(qc):
    if qc.get('kind')!='record': return True
    label=qc.get('label') or ''
    if any(w in label for w in ('模擬','記録','結果','配置','requirements')): return False
    return label.endswith('.py') or 'コード' in label or bool(re.search(r'(?m)^\s*(?:def |class |import |from |print\()',qc['code']))

def repair(cand, part1, guides):
    body_map=guides.get('body',{})
    q_map={}
    prior_questions=guides.get('questions',{})
    used={}; counts=collections.Counter()
    block=re.compile(r'<pre[^>]*><code[^>]*>(.*?)</code></pre>',re.S)
    # Existing generated or handwritten guides are paired with their code,
    # then updated rather than duplicated. Output/answer panels remain unchanged.
    legacy=re.compile(r'<details class="line-guide">.*?</details>',re.S)
    holder=re.compile(r'\s*(?:<div class="edu-terminal">.*?</div>|<details[^>]*>\s*<summary>[^<]*</summary>\s*(?:<div class="edu-terminal">.*?</div>|<pre>.*?</pre>)\s*</details>)',re.S)
    def add(body):
        spans=list(block.finditer(body))
        for m in reversed(spans):
            code=html.unescape(re.sub(r'<[^>]+>','',m.group(1))).strip()
            if not code or 'traceback-display' in m.group(0).split('>',1)[0] or code.startswith('Traceback (most recent call last):'): continue
            end=m.end()
            if 'class="prediction"' in m.group(0).split('>',1)[0]:
                # The original answer may contain a repeat of this code after
                # another prediction. That copy is already processed.
                repeated=any(
                    other.group(1)==m.group(1) and 'class="prediction"' not in other.group(0).split('>',1)[0]
                    for other in block.finditer(body[end:])
                )
                if repeated: continue
                answer=re.match(r'\s*<details (?=[^>]*(?:data-r7-answer|class="chapter3-layer"))[^>]*>\s*<summary>.*?</summary>',body[end:],re.S)
                guide=used.setdefault(code,make_guide(code,body_map.get(code,'')))
                if answer:
                    start=end+answer.end()
                    body=body[:start]+guide+body[start:]
                else:
                    body=body[:end]+'<details data-r7-answer><summary>考え方を確認</summary>'+guide+'</details>'+body[end:]
                counts['body']+=1
                continue
            h=holder.match(body,end)
            if h:end=h.end()
            old=re.match(r'\s*<details class="line-guide">.*?</details>',body[end:],re.S)
            prior=body_map.get(code,'')
            if not prior and old: prior=old.group()
            guide=used.setdefault(code,make_guide(code,prior))
            body=body[:end]+guide+body[end+(old.end() if old else 0):]
            counts['body']+=1
        return body
    for l in cand:
        if l.get('stable_id') not in part1:continue
        l['body']=add(l['body'])
        if l.get('detail'):l['detail']=add(l['detail'])
        for qi,q in enumerate([l]+l.get('extra_questions',[])):
            chunks=[]
            codes=[qc for qc in (q.get('question_code') or []) if is_question_python(qc)]
            for qc in codes:
                if not is_question_python(qc):continue
                code=qc['code'].strip()
                if not code:continue
                label=qc.get('label')
                if label:chunks.append('<p class="label">'+html.escape(label)+'</p>')
                prior=body_map.get(code,'') or (prior_questions.get(l['id']+'/'+str(qi),'') if len(codes)==1 else '')
                chunks.append(used.get(code) or make_guide(code,prior))
                if qc.get('kind')=='record':qc['kind']='code'
                counts['exercise_blocks']+=1
            if chunks:q_map[l['id']+'/'+str(qi)]=''.join(chunks)
    print('GUIDE COVERAGE',dict(counts),'unique code',len(used),'safe observation',observe.cache_info(),flush=True)
    return cand,q_map
