"""Build isolated comparison from pinned old renderer + insertions; never edit checked-in product."""
from pathlib import Path
import json, re, copy, subprocess, sys, hashlib, html, shutil
ROOT=Path(__file__).resolve().parents[4]
HERE=Path(__file__).resolve().parent
SOURCE="cbfe88b3b37b0dec5281a5292a8288455d9d1ab6"
PUBLIC="0a096090599ebfc47fd1119dc6e3e11d6d945383"
PREVIOUS=json.loads((HERE/"representative-patches.json").read_text())
PATCH=json.loads((HERE/"chapter3-revision.json").read_text())
assert PATCH["source"]==SOURCE and PATCH["mode"]=="local-edit"
# Preserve the prior representative additions outside chapter 3.
PATCH["insertions"]=[x for x in PREVIOUS["insertions"] if x["id"] in ("run","deploy")]+PATCH["insertions"]
# Store each rationale once. Verify the unannotated choice against fixed R7 at build time.
ENTRY=json.loads((HERE/"entry-feedback.json").read_text())
assert len(ENTRY)==15
for i,(refs,why,*notes) in enumerate(ENTRY):
    assert len(notes)==3 and notes.count(None)==1 and all(n is None or n.strip() for n in notes)
    PATCH["feedback"].append(dict(id="entry-check",index=i,review=["R3-1."+n for n in refs],
        replace=[why+("\n\n選んだ答えについて："+n if n else "") for n in notes],
        reason="設問の具体物から正答を導き、選んだ誤答の理由を区別"))
REP=json.loads((HERE/"entry-deploy-revision.json").read_text())
assert REP["source"]==SOURCE and REP["mode"]=="local-edit"
assert all(x["id"] in ("run","deploy") for k in ("insertions","replacements","feedback") for x in REP[k])
for k in ("insertions","replacements","feedback"):PATCH[k]+=REP[k]
PATCH["reading_edits"]=json.loads((HERE/"reading-edits.json").read_text())
SEQUENTIAL=json.loads((HERE/"sequential-feedback.json").read_text())
assert [(q["id"],q["index"]) for q in SEQUENTIAL]==[(k,i) for k,n in (("data-flow",6),("language",4),("run-modes",4),("expect",5)) for i in range(n)]
PATCH["feedback"]+=SEQUENTIAL
BATCH=json.loads((HERE/"batch-feedback.json").read_text())
LATER=json.loads((HERE/"a05-a08-feedback.json").read_text())
assert not BATCH.keys() & LATER.keys() and len(LATER)==37 and sum(map(len,LATER.values()))==176
BATCH.update(LATER)
A09_12=json.loads((HERE/"a09-a12-feedback.json").read_text())
assert not BATCH.keys() & A09_12.keys() and len(A09_12)==30 and sum(map(len,A09_12.values()))==155
BATCH.update(A09_12)
A13_16=json.loads((HERE/"a13-a16-feedback.json").read_text())
assert not BATCH.keys() & A13_16.keys() and len(A13_16)==35 and sum(map(len,A13_16.values()))==154
BATCH.update(A13_16)
LATER_REVIEW={
    "control-check": ["if-else","boundary","short-circuit","compare","if-basic","if-else","boolean-logic","short-circuit","nested-if","boundary","if-else"],
    "representation-check": ["format","number-model","rounding","convert","convert","encoding","format","convert","encoding"],
    "sequence-check": ["slice","mutate","method","sequence","index","slice","mutate","mutate","method","method","text-ops"],
    "structure-check": ["structure-check","structure-check","tuple","dictionary","dict-walk","dict-walk","sets","nested-data","choose-structure","sets","dict-walk","nested-data","dict-walk"],
    "loop-check": ["loop-check","loop-check","for-items","range","accumulate","count-filter","while-loop","loop-control","nested-loop","accumulate","loop-control","count-filter"],
    "object-check": ["object-check","object-check","identity","sharing","copy","copy","args-object","typing","hashable","object-model","copy","hashable","copy","object-check"],
    "design-check": ["decompose","decompose","scope","scope","arguments","defaults","args-object","effects","recursion","defaults","defaults","arguments","recursion"],
    "syntax-check": ["syntax-check","syntax-check","token","token","assignment-symbol","syntax","lines","expression-statement","lines","assignment-symbol","syntax","assignment-symbol","assignment-symbol"],
    "syntax2-check": ["conditional-expression","eval-order","truthiness","sharing","conditional-expression","comprehension","iteration","lazy","function-values","eval-order","assign-advanced"],
    "debug-check": ["debug","failure-kinds","failure-kinds","traceback","debug","handle","raise-cleanup","raise-cleanup","validate","handle","traceback","handle","validate"],
    "core-gate": ["test-oracle","failure-kinds","partition","assertion","debug","partition","ai-test","args-object","test-oracle","validate"],
    "class-check": ["instance","identity","class-method","class-attributes","class-method","composition","inheritance","dataclass","class-purpose"],
    "file-check": ["csv","csv","json","csv","validate","file-io","with-file","json","json"],
    "multi-file-check": ["module","module","import-execution","docs-api","docs-api","standard-tools","assertion","annotations","docs-api","regex"],
    "development-base-gate": ["test-oracle","partition","docs-api","debug-check","standard-tools","short-circuit","encoding","module","file-io","class-attributes","annotations"],
}
assert all(len(v)==len(LATER[k]) for k,v in LATER_REVIEW.items() if k in LATER)
assert all(len(v)==len(A09_12[k]) for k,v in LATER_REVIEW.items() if k in A09_12)
assert all(len(v)==len(A13_16[k]) for k,v in LATER_REVIEW.items() if k in A13_16)
PATCH["insertions"]+=json.loads((HERE/"a05-a08-body.json").read_text())
PATCH["insertions"]+=json.loads((HERE/"a09-a12-body.json").read_text())
PATCH["insertions"]+=json.loads((HERE/"a13-a16-body.json").read_text())
PATCH["insertions"]+=json.loads((HERE/"part1-cross-polish.json").read_text())
# Expand once from fixed R7 feedback, preserving each original incorrect-answer explanation.

def shared_cards(s, part2_bundle=None):
    cards=json.loads((HERE/"cards.json").read_text())
    tm,terms=data(s,"term-data")
    extra=json.loads((HERE/"extra-term-data.json").read_text())
    # One shared path: both the comparison and the 70-page candidate use
    # the same authored dictionary. The original R7 export remains untouched.
    assert terms.keys() & extra.keys() <= {"tolerance"}
    terms.update(extra)
    details=json.loads((HERE/"part1-details.json").read_text())
    if part2_bundle:
        p2_terms=part2_bundle.get("terms", {})
        p2_brief=part2_bundle.get("brief", {})
        p2_details=part2_bundle.get("details", {})
        overlap=set(terms.keys()) & set(p2_terms.keys())
        assert not overlap, f"Part II term key collision with existing dictionary: {sorted(overlap)}"
        for k, t in p2_terms.items():
            for req in ("name", "en", "kind", "category", "definition", "explain", "example", "section", "level", "related"):
                assert req in t, f"Part II term {k} missing field {req}"
            assert t["definition"].strip() and t["explain"].strip(), f"Part II term {k} has empty definition/explain"
            assert k in p2_brief and p2_brief[k].strip(), f"Part II term {k} missing brief card"
            assert p2_brief[k].strip() != t["definition"].strip(), f"Part II term {k} brief card must be distinct from definition"
            assert p2_brief[k].count(chr(96))%2==0, f"Part II term {k} brief has unbalanced backticks"
            assert k in p2_details and p2_details[k].strip(), f"Part II term {k} missing detail text"
            assert p2_details[k].strip() != p2_brief[k].strip(), f"Part II term {k} detail must be distinct from brief"
            assert p2_details[k].count(chr(96))%2==0, f"Part II term {k} detail has unbalanced backticks"
            # Preserve explain_html so full-tab rendering stays consistent
            if "explain_html" not in t:
                t["explain_html"] = "<p>" + html.escape(t["explain"]) + "</p>"
        terms.update(p2_terms)
        cards.update(p2_brief)
        details.update(p2_details)
        for k, t in p2_terms.items():
            assert all(r in terms for r in t["related"]), f"Part II term {k} has unknown related key: {t['related']}"
    s=s[:tm.start(2)]+encode(terms)+s[tm.end(2):]
    assert details.keys() <= terms.keys() and all(s.strip() and s.count(chr(96))%2==0 for s in details.values())
    assert cards.keys() <= terms.keys()
    assert all(t["definition"] and t["explain"] for t in terms.values())
    assert all(t["section"] and t["level"] and all(r in terms for r in t["related"]) for t in extra.values())
    start=s.index("        historyTerms.push({key:k")
    end=s.index("\n",start)
    s=s[:start]+"        historyTerms.push({key:k || '', face:'brief'});"+s[end:]
    start=s.index("        const lesson=lessons.find(l=>l.id===entry.lessonId);")
    end=s.index('        b.innerHTML = `<h2>${esc(t.name)}',start)
    s=s[:start]+(HERE/"card-render.js").read_text().replace("__SUMMARY_DATA__",encode(cards)).replace("__PART1_DETAILS__",encode(details))+s[end:]
    assert "この節での意味" not in s and "この節での定義" not in s
    return s
def data(s,k):
    m=re.search(r'(<script type="application/json" id="'+k+r'">)(.*?)(</script>)',s,re.S)
    assert m,k
    return m,json.loads(m[2])
def encode(v):return json.dumps(v,ensure_ascii=False).replace("</script","<\\/script")
def sha(x):return hashlib.sha256(x.encode()).hexdigest()
WALK=json.loads((HERE/"walkthrough.json").read_text())
NOTES=json.loads((HERE/"choice-notes.json").read_text())
def steps(code):
    rows=[(i,s) for i,s in enumerate(code.splitlines(),1) if s.strip()]
    notes=WALK[code]
    assert len(notes)==len(rows)
    return '<details class="line-guide"><summary>行ごとの働きを確認</summary>'+''.join(
        f'<p><b>{i}行目</b> <code>{html.escape(s.strip())}</code><br>{html.escape(note)}。</p>'
        for (i,s),note in zip(rows,notes))+'</details>'
def guides(ls):
    seen=set()
    def append(m):
        code=html.unescape(m[1])
        if '\n' not in code:return m[0]
        seen.add(code)
        return m[0]+steps(code)
    before={
      'expr':'表は左から読みます。まず右側の記述が欠けていないかを調べ、式が成り立つ場合だけ、次にその型の組み合わせで計算できるかを考えます。',
      'arith':'左の個数を「5個ずつの組」と「残り」に分けた表です。各行で真ん中の数を5倍し、右の数を足すと、元の個数に戻ります。',
      'call':'括弧のすぐ左を見てください。関数の名前がある行では何を渡すのか、それ以外の行ではどこを一まとまりにするのかを読み分けます。',
      'return-value':'代入した変数を調べるには中央の列を読みます。右端はその呼び出しだけで画面に出た内容です。あとで変数を表示した結果は含めません。',
      'function-contract':'この表は実行前の予想です。左の数を渡したときに、計算に使える値が中央の列と合うか、余分な表示がないかを別々に確認します。',
      'input-convert':'変換が失敗した行では、まず渡したものが文字列なのかを見ます。文字列なら、その中身を整数として読めるかが次の判断点です。'}
    for l in ls:
        b=l['body']
        if l['stable_id'] in before:
            b,count=re.subn(r'(?:<div class="edu-table">)?<table>',lambda m:'<p>'+before[l['stable_id']]+'</p>'+m[0],b,count=1)
            assert count
        l['body']=re.sub(r'<pre[^>]*><code>([^<]*)</code></pre>\s*(?:<details><summary>[^<]+</summary>)?<div class="edu-terminal"><span>[^<]*</span>\s*<pre>.*?</pre></div>',append,b,flags=re.S)
    assert len(seen)==84,len(seen)
def question_guides(ls):
    result={}
    for l in ls:
        for i,q in enumerate([l]+l.get("extra_questions",[])):
            trace=''.join(steps(a['code']) for a in q.get('question_code',[]) if '\n' in a['code'])
            if trace:result[l['id']+'/'+str(i)]=trace
    return result
def expected(base,patch):
    out=copy.deepcopy(base)
    by={l.get("stable_id"):l for l in out if l.get("stable_id")}
    def plain(s):return re.sub(r'\s+','',html.unescape(re.sub(r'<[^>]+>','',s)))
    def assets(s):
        return (re.findall(r'data-reviewed-term="([^"]+)"',s),
                re.findall(r'<(?:pre|figure|svg|details)\b.*?</(?:pre|figure|svg|details)>',s,re.S),
                re.findall(r'<div[^>]*\bid="[^"]+"[^>]*>',s))
    def replace_body(p):
        assert set(p)=={"id","old","html","reason","retained"}
        assert p["reason"].strip() and p["retained"].strip()
        l=by[p["id"]];a=p["old"];z=p["html"]
        assert a and l["body"].count(a)==1 and z.strip()
        assert len(plain(z))>=len(plain(a)),("local compression",p["id"])
        assert assets(a)==assets(z),("changed educational asset or term",p["id"])
        assert not re.search(r'<(?:script|style|iframe|object|link)\b|\b(?:hidden|style|on\w+)\s*=',z,re.I)
        l["body"]=l["body"].replace(a,z,1)
    for p in patch["replacements"]:
        replace_body(p)
    for p in patch["insertions"]:
        assert set(p)=={"id","anchor","html","reason"} and p["reason"].strip()
        l=by[p["id"]];a=p["anchor"]
        assert a and l["body"].count(a)==1 and p["html"].strip()
        assert not re.search(r'<(?:script|style|iframe|object|link)\b|(?:hidden|display\s*:\s*none|data-reviewed-term\s*=|on\w+\s*=)',p["html"],re.I),p
        l["body"]=l["body"].replace(a,p["html"]+a,1)
    # Reader edits use the complete previous reading as the anchor.
    for p in patch.get("reading_edits",[]):
        assert p["id"] in ("run","deploy","rebind","entry-check","expect","name-rules","object-min","unbound","state-check")
        replace_body(p)
    # Reuse the actual preceding diagram without copying a second authored version.
    fig=re.findall(r'<figure[^>]*>.*?</figure>',by["object-min"]["body"],re.S)
    shared,=[f for f in fig if '名前aとbが同じ整数3を参照' in f]
    assert ' id="' not in shared
    mark='<p>次の <code>a = 8</code> で'
    page=by['rebind']
    assert page['body'].count(mark)==1 and shared not in page['body']
    guide='<p>ここでいったん、<code>b = a</code> まで実行した直後の状態を図で確かめましょう。左の a と b は名前、右の枠はその名前が指す対象です。矢印を左から右へたどると、どちらも同じ整数 3 に行き着きます。枠の中の int は整数の型を表します。</p>'
    page['body']=page['body'].replace(mark,guide+shared+mark)
    for p in patch["feedback"]:
        assert set(p) in ({"id","index","add","review"},{"id","index","replace","review","reason"})
        l=by[p["id"]];i=p["index"]
        assert 0<=i<=len(l.get("extra_questions",[]))
        l=l if i==0 else l["extra_questions"][i-1]
        assert p["review"] and all(any(t["id"]==sid for t in out) for sid in p["review"])
        if "replace" in p:
            assert p["reason"].strip()
            assert len(p["replace"])==len(l["feedback"])==len(l["options"])
            assert all(x.strip() for x in p["replace"])
            assert all(len(x)>=len(y) for x,y in zip(p["replace"],l["feedback"]))
            correct=l["correct"]
            if p["id"]=="entry-check":assert ENTRY[i][2+correct] is None
            common=p["replace"][correct]
            assert all(common in x for x in p["replace"]), "All answers must include correct reasoning"
            l["feedback"]=["正解："+l["options"][correct]+"\n\n"+x for x in p["replace"]]
        else:
            assert len(p["add"])==len(l["feedback"])
            assert all(x.strip() for x in p["add"])
            l["feedback"]=[a+" "+b for a,b in zip(l["feedback"],p["add"])]
    guides(out[:27])
    return out
def verify(base,candidate,patch):
    assert candidate==expected(base,patch),"Unauthorized deletion, rewrite, added/removed item or asset change"
    # Explicit adversarial tests run against the same gate.
def selftest(base,cand):
    verify(base,cand,PATCH)
    for mutation in ("body","remove","figure","feedback","question","terms"):
        x=copy.deepcopy(cand)
        l=next(l for l in x if l.get("stable_id")=="name")
        if mutation=="body":l["body"]="short summary"
        elif mutation=="remove":x.remove(l)
        elif mutation=="figure":l["body"]=re.sub(r"<figure.*?</figure>","",l["body"],flags=re.S)
        elif mutation=="feedback":l["feedback"][0]="short"
        elif mutation=="question":l["question"]="changed"
        else:l["terms"]=[]
        try:verify(base,x,PATCH)
        except AssertionError:pass
        else:raise AssertionError("undetected "+mutation)
    print("PASS six destructive mutations rejected",flush=True)
def worktree(path,ref):
    if subprocess.run(["git","cat-file","-e",f"{ref}^{{commit}}"],cwd=ROOT,capture_output=True).returncode!=0:
        branch="archive/r8-r7-preview-source-00e94a2" if ref==SOURCE else ("main" if ref==PUBLIC else None)
        if branch:subprocess.run(["git","fetch","origin",branch],cwd=ROOT,check=True)
    subprocess.run(["git","worktree","add","--detach",str(path),ref],cwd=ROOT,check=True)
def run_build(path,script):
    subprocess.run([sys.executable,script],cwd=path,check=True,timeout=480)
def main():
    import tempfile
    out=Path(sys.argv[1]).resolve();out.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        old=Path(tmp)/"r7";public=Path(tmp)/"public"
        worktree(old,SOURCE);worktree(public,PUBLIC)
        try:
            run_build(old,"scripts/build_redesign_r3.py")
            original=(old/"r3-build/index.html").read_text()
            m,base=data(original,"data")
            # Verify the renderer data is the exact original authored body/fields.
            src=[l for i in range(1,29) for l in json.loads((old/f"src/redesign-r3/chapter{i}.json").read_text())]
            assert len(src)==202
            for a,b in zip(src,base[:202]):
                assert a["body"]==b["body"] and all(a[k]==b[k] for k in a if k!="examples"),a["id"]
            for l in base:
                if l.get("stable_id") not in BATCH:continue
                qs=[l]+l.get("extra_questions",[])
                assert len(qs)==len(BATCH[l["stable_id"]])
                for i,(q,why) in enumerate(zip(qs,BATCH[l["stable_id"]])):
                    PATCH["feedback"].append(dict(id=l["stable_id"],index=i,
                        replace=[why+("" if j==q["correct"] else "\n\n選んだ答えについて："+NOTES.get(l["stable_id"]+"/"+str(i)+"/"+str(j),fb.removeprefix("正解。"))) for j,fb in enumerate(q["feedback"])],
                        review=[next(t["id"] for t in base if t.get("stable_id")==LATER_REVIEW[l["stable_id"]][i])] if l["stable_id"] in LATER_REVIEW else [l["id"]],reason="実際のコードに対応した正答への導出を補う"))
            cand=expected(base,PATCH);selftest(base,cand)
            part1=set(json.loads((HERE/"part1-ids.json").read_text()))
            frozen=json.loads((HERE/"part2-frozen.json").read_text())
            assert len(part1)==129
            for l in cand:
                if l.get("stable_id") not in part1:
                    assert hashlib.sha256(json.dumps(l,ensure_ascii=False,sort_keys=True).encode()).hexdigest()==frozen[l["id"]]
            print("PASS Part II and mathematics frozen at v7",flush=True)
            result=original[:m.start(2)]+encode(cand)+original[m.end(2):]
            # Keep the original UI/CSS/JS and all other embedded assets byte-identical.
            n,rendered=data(result,"data");verify(base,rendered,PATCH)
            assert original[:m.start(2)]==result[:n.start(2)] and original[m.end(2):]==result[n.end(2):]
            for k in ("term-data","runner-data","chapter3-demos"):
                assert data(original,k)[1]==data(result,k)[1],k
            # Recovery links only on revealed feedback, not before answering.
            review={next(l["id"] for l in base if l.get("stable_id")==p["id"])+"/"+str(p["index"]):p["review"] for p in PATCH["feedback"]}
            addon="""<script>
(()=>{
const traces=TRACES, targets=REVIEW, stack=[];
const feedbackAt=i=>document.getElementById(i===0?'feedback':'extra-'+(i-1));
const cardAt=i=>feedbackAt(i)?.closest('.exercise');
const rec=(id,i)=>JSON.stringify(records[id+'/'+i]??null);
function snapshot(id){
 return [...document.querySelectorAll('main .exercise')].map((card,i)=>{
  const f=feedbackAt(i);
  return {i,text:f?.textContent||'',pressed:[...card.querySelectorAll('.answer-option')].map(b=>b.getAttribute('aria-pressed')),record:rec(id,i),label:card.querySelector('.previous-answer')?.textContent||''};
 }).filter(x=>x.text.trim());
}
function restore(frame){
 for(const a of frame.answers){
  const f=feedbackAt(a.i), card=cardAt(a.i);
  if(!f||!card||f.textContent.trim()||rec(frame.id,a.i)!==a.record)continue;
  // Display restoration only: never call answer/recordAnswer or regrade.
  [...card.querySelectorAll('.answer-option')].forEach((b,j)=>b.setAttribute('aria-pressed',a.pressed[j]||'false'));
  f.textContent=a.text;
  const label=card.querySelector('.previous-answer');
  if(label&&a.label)label.textContent=a.label;
 }
}
function navigate(id,i){
 const l=lessons[index];
 stack.push({id:l.id,i,answers:snapshot(l.id)});
 if(id!==l.id)go(lessons.findIndex(x=>x.id===id));
 draw();
 const ret=document.getElementById(id===l.id?'recovery-self-back':'recovery-back');
 if(ret){ret.focus({preventScroll:true});ret.scrollIntoView({block:'start'});}
}
function back(){
 const frame=stack.pop();
 if(!frame)return;
 if(lessons[index].id!==frame.id)go(lessons.findIndex(x=>x.id===frame.id));
 restore(frame);
 draw();
 const card=cardAt(frame.i);
 if(card){
  const focus=card.querySelector('.answer-option[aria-pressed="true"]')||card.querySelector('.answer-option');
  focus?.focus({preventScroll:true});
  card.scrollIntoView({block:'start'});
 }
}
function draw(){
 const l=lessons[index],prose=document.getElementById('lesson-prose');
 if(!l||!prose)return;
 [l,...(l.extra_questions||[])].forEach((q,i)=>{
  const f=feedbackAt(i), trace=traces[l.id+'/'+i];
  if(trace&&f?.textContent.trim()&&!f.parentElement.querySelector('[data-lines="'+i+'"]')){
   const box=document.createElement('div');box.dataset.lines=i;box.innerHTML=trace;f.after(box);
  }
 });
 for(const [k,ids] of Object.entries(targets)){
  if(!k.startsWith(l.id+'/'))continue;
  const i=Number(k.split('/')[1]),f=feedbackAt(i);
  if(!f||!f.textContent.trim()||document.getElementById('recovery-links-'+i))continue;
  const d=document.createElement('div');d.id='recovery-links-'+i;d.className='actions';
  const p=document.createElement('p');p.textContent='復習する節（本文の説明に戻る）';d.append(p);
  for(const id of ids){
   const t=lessons.find(x=>x.id===id),b=document.createElement('button');
   b.type='button';b.textContent=id.replace('R3-','')+' '+t.title;
   b.onclick=()=>navigate(id,i);
   d.append(b);
  }
  f.after(d);
 }
 const frame=stack.at(-1), wanted=frame?(frame.id===l.id?'recovery-self-back':'recovery-back'):null;
 for(const id of ['recovery-back','recovery-self-back']){
  if(id!==wanted)document.getElementById(id)?.remove();
 }
 if(frame&&!document.getElementById(wanted)){
  const b=document.createElement('button');b.id=wanted;b.type='button';
  b.textContent='元の問題に戻る（'+frame.id.replace('R3-','')+'）';
  b.onclick=back;prose.before(b);
 }
}
new MutationObserver(draw).observe(document.getElementById('lesson'),{childList:true,subtree:true,characterData:true});draw();
})();
</script>""".replace("REVIEW",encode(review)).replace("TRACES",encode(question_guides(cand[:27])))
            assert result.count("</body>")==1
            result=result.replace("</body>",addon+"</body>")
            # Different storage namespace for candidate; don't share with original or public copy.
            for key in ("py-r6-candidate-v1-progress","py-r6-candidate-v1-records","python-yomu-progress-r6-candidate-v1","python-progress-r6-candidate-v1.json"):
                assert key in result,key
                result=result.replace(key,key+"-recovery-example")
            # Compact mobile menu without removing any controls; label this representative truthfully.
            result=result.replace("</head>",'<style>.line-guide{margin:.6em 0;min-width:0;max-width:100%;overflow-wrap:anywhere}.line-guide summary{cursor:pointer;color:inherit}.line-guide code{white-space:pre;display:block;overflow-x:auto;max-width:100%}.line-guide br{display:none}.feedback{white-space:pre-line;overflow-wrap:anywhere;line-height:1.7}@media(max-width:600px){.course-switch{display:flex!important;flex-wrap:wrap!important;gap:4px!important;align-items:center!important}.course-switch button{flex:0 0 auto!important;width:auto!important;min-width:0!important;white-space:nowrap!important;font-size:12px!important;padding:5px 8px!important;line-height:1.45!important}}</style></head>',1)
            assert '<span class="brand">Pythonを読む ｜ R6・第1〜28章 改訂候補（R7-pilot1）</span' in result
            result=result.replace('<span class="brand">Pythonを読む ｜ R6・第1〜28章 改訂候補（R7-pilot1）</span','<span class="brand">Pythonを読む ｜ 回復試読版</span',1)
            (out/"r7.html").write_text(original)
            result=shared_cards(result)
            (out/"recovery.html").write_text(result)
            trial=result.replace("-recovery-example","-recovery-h1").replace("</body>",(HERE/"trial-controls.html").read_text()+"</body>")
            (out/"trial.html").write_text(trial)
            frozen=(ROOT/"docs/education/r8/prototype/integrated-v7-headings.html").read_text()
            (out/"r8.html").write_text(frozen)
            run_build(public,"scripts/build.py")
            old_public=(public/"site/index.html").read_text()
            # Disable service-worker registration in the downloadable comparison; leave original data and renderer.
            old_public=re.sub(r"<script>if\('serviceWorker'.*?</script>","",old_public,flags=re.S)
            old_public=re.sub(r'<link rel="manifest"[^>]*>','',old_public)
            (out/"public.html").write_text(old_public)
            evidence={"source":SOURCE,"public_source":PUBLIC,"r7_lessons":len(src),"all_lessons_including_archive_math":len(base),"modified_bodies":[a["stable_id"] for a,b in zip(base,cand) if a["body"]!=b["body"]],"removed_bodies":0,"reading_edits":len(PATCH["reading_edits"]),"replacements":len(PATCH["replacements"]),"feedback_edits":len(PATCH["feedback"]),"question_count":sum(1+len(l.get("extra_questions",[])) for l in src),"original_data_assets_exact":True,"candidate_gate":"passed","browser":"pending","files":{x:sha((out/x).read_text()) for x in ("r7.html","recovery.html","r8.html","public.html","trial.html")}}
            (out/"evidence.json").write_text(json.dumps(evidence,ensure_ascii=False,indent=2))
            shutil.copy(HERE/"comparison.html",out/"index.html")
            print("PASS source 202 sections, authorized local revisions, unchanged assets, six destructive mutations rejected",flush=True)
        finally:
            for p in (old,public):subprocess.run(["git","worktree","remove","--force",str(p)],cwd=ROOT,check=False)
if __name__=="__main__":main()
