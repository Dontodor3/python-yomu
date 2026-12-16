"""Build an isolated R3 candidate with the existing renderer and retained source data."""
import json, re, subprocess, sys, html
from r7_runtime_evidence import matches_exception
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'src'
cat=json.loads((SRC/'catalog.json').read_text())
def read(group,key):
    return json.loads((SRC/group/(key+'.json')).read_text())
chapter_files=sorted((SRC/'redesign-r3').glob('chapter*.json'),key=lambda p:int(p.stem.removeprefix('chapter')))
pilot=[l for f in chapter_files for l in json.loads(f.read_text())]
plan=json.loads((ROOT/'docs/education/curriculum-r3.json').read_text())
expected=[(stable,f'R3-{i+1}.{j+1}') for i,ch in enumerate(plan['chapters']) for j,stable in enumerate(ch['lessons'])]
assert [(l['stable_id'],l['id']) for l in pilot]==expected[:len(pilot)], 'Candidate lessons must follow the curriculum order and display numbering'
assert pilot
chapter_count=int(pilot[-1]['id'].split('.')[0].removeprefix('R3-'))
chapter_titles=[f'第{i+1}章 {ch["title"]}' for i,ch in enumerate(plan['chapters'])]
terms_extra=json.loads((SRC/'redesign-r3'/'terms.json').read_text())
original=[read('lessons',k) for k in cat['lessons']]
terms={k:read('terms',k) for k in cat['terms']}
terms.update(terms_extra)
for term_file in sorted((SRC/'redesign-r3').glob('terms-chapter*.json')):
    entries=json.loads(term_file.read_text()); assert not set(entries)&set(terms),term_file; terms.update(entries)
# Link the candidate dictionary back to its first new lesson, without modifying archived data on disk.
first={}
for l in pilot:
    for k in l['terms']: first.setdefault(k,l['id'])
for k,ident in first.items(): terms[k]['section']=ident
examples={k:read('examples',k) for k in cat['examples']}
diagrams={k:read('diagrams',k) for k in cat['diagrams']}
introduced=set()
ids=set(cat['lessons'])
for l in pilot:
    assert l['id'] not in ids
    ids.add(l['id'])
    assert set(l['prerequisites'])<=introduced,(l['id'],set(l['prerequisites'])-introduced)
    introduced.update(l['introduces'])
    assert set(l['terms'])==set(l['term_context'])<=set(terms)
    markers=re.findall(r'data-reviewed-term="([^"]+)"',l['body'])
    assert len(markers)==len(set(markers)) and set(markers)==set(l['terms']),(l['id'],markers,l['terms'])
    for q in [l]+l['extra_questions']:
        assert len(q['options'])==len(q['feedback']) and 0<=q['correct']<len(q['options'])
    xs=l.pop('examples')
    for m in re.finditer(r'<pre><code>(.*?)</code></pre>(?:<div class="edu-terminal"><span>画面出力(?:（エラー表示は別）)?</span><pre>(.*?)</pre></div>)?',l['body'],re.S):
        matches=[x for x in xs if x['code']==html.unescape(m.group(1))]
        assert matches,(l['id'],m.group(1))
        if m.group(2) is not None:
            assert matches[0]['stdout'].rstrip('\n')==html.unescape(m.group(2)),(l['id'],m.group(2))
    for x in xs:
        r=subprocess.run([sys.executable,'-c',x['code']],capture_output=True,text=True,timeout=5,input=x.get('stdin',''))
        assert r.stdout==x['stdout'],(l['id'],x,r.stdout,r.stderr)
        if x.get('error'):
            assert matches_exception(r,x['error']),(l['id'],x,r.stderr)
        else:
            assert r.returncode==0,(l['id'],x,r.stderr)
    examples[l['id']]=[{k:x[k] for k in ('title','code','task')} for x in xs if not x.get('external_only')]
# No original JSON file is modified. Preserve math unchanged and legacy ID lookup.
archive=[dict(l,track='archive') for l in original if l['track']=='python']
math=[l for l in original if l['track']=='math']
assert len(archive)==96 and len(math)==17
all_lessons=pilot+archive+math
js=''.join((SRC/'js'/k).read_text() for k in cat['javascript'])
def change(old,new):
    global js
    assert old in js,old
    js=js.replace(old,new)
# Keep both old and new progress isolated (including imports).
for a,b in [('py-v5-progress','py-r6-candidate-v1-progress'),('py-v8-records','py-r6-candidate-v1-records'),('python-yomu-progress-v8','python-yomu-progress-r6-candidate-v1'),('python-progress-v8.json','python-progress-r6-candidate-v1.json')]:
    change(a,b)
change("python: 0,","python: 0,\n        archive: lessons.findIndex(x => x.track === 'archive'),")
change("track === 'math' ? '情報数学｜独立コース' : 'Python本編'","track === 'math' ? '情報数学｜独立コース' : track === 'archive' ? '旧教材（参照）' : '再設計R6・第1〜4章'")
change("track === 'python' && (j === 0","track === 'archive' && (j === 0")
# Candidate chapter labels and IDs are independent of archive numbering.
change("function learningLabel(l) {","function learningLabel(l) {\n        if(l.id.startsWith('R3-'))return l.id.slice(3);")
change("track === 'archive' && (j === 0","track === 'python' && (j === 0 || group[j-1][0].id.split('.')[0]!==x.id.split('.')[0]) ? '<h2 class=\"mathhead\">'+(@@R6_CHAPTER_TITLES@@[Number(x.id.slice(3).split('.')[0])-1])+'</h2>' : track === 'archive' && (j === 0")
change("Python｜第${l.id.split('.')[0]}章","Python｜第${l.id.startsWith('R3-')?l.id.slice(3).split('.')[0]:l.id.split('.')[0]}章")
change(':l.id}</div><h1>',':learningLabel(l)}</div><h1>')
# Separate chapter-end assessment and preserve its first attempt in the candidate only.
change("<h2>理解確認</h2><p>${l.question}</p>","<h2>${l.practice_count?\"復習 1\":\"理解確認\"}</h2><p>${l.question}</p>")
change("<h2>理解確認 ${i + 2}</h2>","<h2>${q.assessment?\"章末評価 \"+(i+2-lessons[index].practice_count):lessons[index].practice_count?\"復習 \"+(i+2):\"理解確認 \"+(i+2)}</h2>${q.assessment && i+1===lessons[index].practice_count ? '<p class=\"small\">ここから初見の8問です。解答や実行結果を先に見ず、答えと理由を考えて選びます。初回に正解できた問いを数え、理由も説明できるか確認します。誤答・解答確認は初回正答に含めません。後のやり直しは復習として記録します。</p>' : \"\"}")
change("y[k] = { status: v.status };","y[k] = { status: v.status, ...(question.assessment && ['correct','wrong','revealed'].includes(v.first_status) ? {first_status:v.first_status}: {}) };")
change("        records[l.id + '/' + i] = {\n          status: revealed ? 'revealed' : j === q.correct ? 'correct' : 'wrong',\n        };","        const key=l.id+'/'+i, status=revealed?'revealed':j===q.correct?'correct':'wrong';\n        const first=records[key]?.first_status;\n        records[key]={status,...(q.assessment?{first_status:first||status}:{})};")
change("}[r.status];","}[r.status] + (r.first_status ? ' ｜ 初回：'+({correct:'正解',wrong:'誤答',revealed:'解答確認'}[r.first_status]) : '');")
change("}[records[l.id + '/' + i].status];","}[records[l.id + '/' + i].status] + (q.assessment ? ' ｜ 初回：'+({correct:'正解',wrong:'誤答',revealed:'解答確認'}[records[l.id+'/'+i].first_status]) : '');")
# Retain unversioned answers to the corrected question separately from current answers.
change("      function cleanRecords(x) {","      const retiredAnswerRecords={};\n      function cleanRecords(x) {")
change("            )\n              y[k] = { status: v.status, ...(question.assessment && ['correct','wrong','revealed'].includes(v.first_status) ? {first_status:v.first_status}: {}) };","            ) {\n              if(question.revision && v.revision!==question.revision){\n                const version=typeof v.revision==='string' && v.revision.length<=100?v.revision:'unversioned';\n                retiredAnswerRecords['r7:retired-answer:'+k+':'+version+':'+v.status]={questionKey:k,version,status:v.status};\n                continue;\n              }\n              y[k] = {status:v.status,...(question.revision?{revision:question.revision}:{}),...(question.assessment && ['correct','wrong','revealed'].includes(v.first_status)?{first_status:v.first_status}:{})};\n            }")
change("      if (validMap(importedArchive))\n        legacyArchive = { ...importedArchive, ...legacyArchive };","      if (validMap(importedArchive))\n        legacyArchive = { ...importedArchive, ...legacyArchive };\n      legacyArchive={...legacyArchive,...retiredAnswerRecords};")
change("            if (validMap(x.legacyArchive))\n              legacyArchive = { ...legacyArchive, ...x.legacyArchive };","            if (validMap(x.legacyArchive))\n              legacyArchive = { ...legacyArchive, ...x.legacyArchive };\n            legacyArchive={...legacyArchive,...retiredAnswerRecords};")
change("records[key]={status,...(q.assessment?{first_status:first||status}:{})};","records[key]={status,...(q.assessment?{first_status:first||status}:{}),...(q.revision?{revision:q.revision}:{})};")
change("          const r = records[key];","          const r = records[key];\n          if(!r && Object.keys(legacyArchive).some(k=>k.startsWith('r7:retired-answer:'+key+':'))){\n            const p=document.createElement('p');p.className='small';p.textContent='この問題は訂正済みです。版を確認できない以前の回答は履歴として保存し、現在の回答とは区別しています。';q.querySelector('h2').after(p);\n          }")
# Candidate-only assessment record aggregation and import conflict handling.
change("(question.assessment && ['correct','wrong','revealed'].includes(v.first_status)?{first_status:v.first_status}:{})", "(question.assessment?{first_status:['correct','wrong','revealed','unknown'].includes(v.first_status)?v.first_status:'unknown'}:{})")
change("retiredAnswerRecords['r7:retired-answer:'+k+':'+version+':'+v.status]={questionKey:k,version,status:v.status};", "const priorFirst=question.assessment?(['correct','wrong','revealed','unknown'].includes(v.first_status)?v.first_status:'unknown'):null;\n                retiredAnswerRecords['r7:retired-answer:'+k+':'+version+':'+v.status+(priorFirst?':'+priorFirst:'')]={questionKey:k,version,status:v.status,...(priorFirst?{first_status:priorFirst}:{})};")
# Persist startup migration even on the course guide (no lesson navigation).
# Keep the previous lastId and leave unrelated progress state untouched.
change("      let storageOK = true;", """      let storageOK = true;
      if(Object.keys(retiredAnswerRecords).length){
        try {
          localStorage.setItem(recordKey,JSON.stringify({answers:records,last:lastId,legacyArchive}));
        } catch {
          storageOK=false;
        }
      }""")
change("records = { ...records, ...cleanRecords(x.answers) };", "records = mergeCandidateRecords(records,cleanRecords(x.answers));")
change("      function mountRecord() {", """      function mergeCandidateRecords(current,incoming) {
        const merged={...current};
        for(const [key,record] of Object.entries(incoming)){
          const prior=current[key];
          if(prior?.first_status && record.first_status){
            // Import cannot establish which of two devices attempted the item first.
            // Keep the local first result, archive the conflicting snapshots.
            if(prior.first_status!==record.first_status || prior.status!==record.status){
              const stem='r7:import-conflict:'+key+':'+(prior.revision||'unversioned');
              legacyArchive[stem+':'+prior.status+':'+prior.first_status]={questionKey:key,...prior};
              legacyArchive[stem+':'+record.status+':'+record.first_status]={questionKey:key,...record};
            }
            merged[key]={...record,first_status:prior.first_status};
          }else merged[key]=record;
        }
        return merged;
      }
      function assessmentRecordSummary(l){
        const qs=[l,...(l.extra_questions||[])];
        const items=qs.map((q,i)=>({q,i,key:l.id+'/'+i}));
        const assess=items.filter(x=>x.q.assessment);
        const practice=items.filter(x=>!x.q.assessment);
        const required=items.filter(x=>x.q.required!==false);
        const optional=items.filter(x=>x.q.required===false);
        const tally=(xs,first=false)=>{const c={correct:0,wrong:0,revealed:0,unknown:0,unanswered:0};for(const {key} of xs){const rec=records[key];c[rec?(first?(rec.first_status||'unknown'):rec.status):'unanswered']++}return c};
        const format=(c,n)=>'正解 '+c.correct+'/'+n+'・誤答 '+c.wrong+'・解答確認 '+c.revealed+'・未回答 '+c.unanswered+(c.unknown?'・初回不明 '+c.unknown:'');
        const countRequired=assess.length?assess.filter(x=>x.q.required!==false):required;
        const countOptional=assess.length?assess.filter(x=>x.q.required===false):optional;
        const mandatory='<span data-required-summary="'+esc(l.id)+'">必須'+(assess.length?'章末評価（初回）':'問題（最新）')+'：'+format(tally(countRequired,!!assess.length),countRequired.length)+(assess.length?' ｜ 最新 '+tally(countRequired).correct+'/'+countRequired.length+' 正解':'')+'</span>';
        const opt='<span data-optional-summary="'+esc(l.id)+'">任意'+(assess.length?'章末評価（初回）':'問題（最新）')+'：'+format(tally(countOptional,!!assess.length),countOptional.length)+(assess.length?' ｜ 任意章末評価（最新）：'+format(tally(countOptional),countOptional.length):'')+'（未回答は必須の成績に含めない）</span>';
        if(!assess.length)return l.id.startsWith('R3-')?mandatory+'<br>'+opt:null;
        const counts={correct:0,wrong:0,revealed:0,unknown:0,unanswered:0};
        let exposed=0;
        for(const {key} of assess){
          const v=records[key];
          counts[v?(v.first_status||'unknown'):'unanswered']++;
          if(Object.keys(legacyArchive).some(k=>k.startsWith('r7:retired-answer:'+key+':')))exposed++;
        }
        const currentCorrect=items=>items.filter(x=>records[x.key]?.status==='correct').length;
        return '<span class="assessment-record-summary" data-assessment-summary="'+esc(l.id)+'">'+mandatory+'<br>'+opt+'<br>全問（任意含む）・章末評価（現版初回）：正解 '+counts.correct+'/'+assess.length+'・誤答 '+counts.wrong+'・解答確認 '+counts.revealed+'・未回答 '+counts.unanswered+(counts.unknown?'・初回不明 '+counts.unknown:'')+'<br>旧版回答履歴あり '+exposed+'問（初見とは限らない）<br>全問（任意含む）の最新回答：章末評価 '+currentCorrect(assess)+'/'+assess.length+' 正解・復習 '+currentCorrect(practice)+'/'+practice.length+' 正解</span>';
      }
      function mountRecord() {""")
change("正解 ${a.filter(([, v]) => v.status === 'correct').length}/${1 + (l.extra_questions?.length || 0)}", "${assessmentRecordSummary(l) || ('正解 '+a.filter(([,v])=>v.status==='correct').length+'/'+(1+(l.extra_questions?.length||0)))}")
change("旧教材の記録は保存しても、新版の学習済みには自動変換しません。", "旧教材の記録は保存しても、新版の学習済みには自動変換しません。章末評価の現版初回と最新回答は別集計です。理由の自己説明は採点しません。記録の読み込みで初回結果が競合した場合はこの端末の初回を保持し、双方を履歴に残します。")
change("correct:'正解',wrong:'誤答',revealed:'解答確認'", "correct:'正解',wrong:'誤答',revealed:'解答確認',unknown:'不明'")
change("ここから初見の8問です。解答や実行結果を先に見ず、答えと理由を考えて選びます。初回に正解できた問いを数え、理由も説明できるか確認します。誤答・解答確認は初回正答に含めません。後のやり直しは復習として記録します。", "ここから章末評価です。必須問題で基本の理解を確認します。任意の問題や上の復習は飛ばして次章へ進めます。初めて解く場合は解答や実行結果を見ずに予測してください。答える前に理由も考えてください。理由の自己説明は採点しません。初回と最新回答は学習記録で別々に集計します。旧版を解いたことがある場合は初見評価とは限りません。")
change("<p>${esc(q.question)}</p><div class=\"options\">","${exercisePrompt(q)}<div class=\"options\">")
change("<div id=\"lesson-prose\">${bodyWithDemo(l)}</div>","${l.practice_count?chapterEndGuide(l):\"\"}<div id=\"lesson-prose\">${bodyWithDemo(l)}</div>")
change("<section class=\"exercise extra-exercise\"><h2>","<section class=\"exercise extra-exercise\" id=\"exercise-${i+1}\"><h2>")
change("      function extraQuestions(qs) {","      function chapterEndGuide(l){\n        const a=l.extra_questions.filter(q=>q.assessment), n=a.filter(q=>q.required!==false).length;\n        return '<aside class=\"worked chapter-assessment-guide\"><strong>この章の確認</strong><p>解答付き例題と復習問題は任意です。章末評価は必須'+n+'問、任意'+(a.length-n)+'問。任意の問題は飛ばして構いません。</p><button type=\"button\" onclick=\"document.getElementById(\\'exercise-'+l.practice_count+'\\').scrollIntoView({block:\\'start\\'})\">章末評価の最初へ移動</button></aside>';\n      }\n      function exercisePrompt(q){\n        const kind=typeof q.required==='boolean'?'<p class=\"question-requirement\" data-required=\"'+q.required+'\">'+(q.required?'必須':'任意・飛ばしてよい')+'</p>':'';\n        const blocks=(q.question_code||[]).map(x=>(x.label?'<div class=\"label\">'+(x.kind==='record'?'資料 ':'コード ')+esc(x.label)+'</div>':'')+'<pre class=\"question-code\"><code>'+esc(x.code)+'</code></pre>').join('');\n        return kind+'<p class=\"question-text\">'+esc(q.question)+'</p>'+blocks;\n      }\n      function extraQuestions(qs) {")
# Escape candidate question text; the legacy renderer expects some markup.
change("<p>${l.question}</p>","${l.id.startsWith('R3-')?exercisePrompt(l):'<p>'+l.question+'</p>'}")
change("l.track==='python' && l.body.includes","l.track!=='math' && l.body.includes")
change("const groups = ['python', 'math'];","const groups = ['python', 'archive', 'math'];")
change("t === 'python' ? 'Python本編' : '情報数学'","t === 'python' ? '再設計R3' : t === 'archive' ? '旧教材（参照）' : '情報数学'")
change("l.id === '1.5'","l.id === 'R3-1.1'")
change("l.id==='1.5'","l.id==='R3-1.1'")
change("if (l.demo) demo(l.demo);","if (l.demo) demo(l.demo); if(l.trace) pilotTrace(l.trace); if(l.stable_id==='data-flow') pilotDataModels(); if(l.stable_id==='operator'||l.stable_id==='arith') pilotArithmeticModels(); pilotNameFunctionModels(); if(l.r7_model) pilotChoiceModel(l.r7_model);")
change('shopping.py（保存したコード）','calc.py（保存したコード）')
js=js+"""

function pilotDataModels(){
  const m=document.getElementById('r7-meaning'), f=document.getElementById('r7-flow');
  if(!m||!f)return;
  m.innerHTML='<div class="label">操作図解｜同じ数と異なる意味</div><label>見出し <select id="r7-context"><option>見出しなし</option><option>室温（℃）</option><option>商品数（個）</option><option>年齢（歳）</option></select></label><div class="two"><div><b>記録</b><p id="r7-record"></p></div><div><b>読み取れる内容</b><p id="r7-meaning-out" aria-live="polite"></p></div></div>';
  const context=m.querySelector('select');
  const meaning=()=>{const i=context.selectedIndex;
    m.querySelector('#r7-record').textContent=(i?context.value+'：':'')+'21';
    m.querySelector('#r7-meaning-out').textContent=['数は21。何についての数か不明。','室温の記録は21℃。','商品の個数の記録は21個。','年齢の記録は21歳。'][i];
  };context.onchange=meaning;meaning();
  f.innerHTML='<div class="label">操作図解｜電卓の三つの段階</div><div class="actions"><label>朝 <select id="r7-morning"><option>18</option><option selected>21</option><option>24</option></select> ℃</label><label>昼 <select id="r7-noon"><option>21</option><option selected>24</option><option>27</option></select> ℃</label></div><div class="edu-calculator"><div class="edu-device-title">電卓の画面</div><div class="edu-calc-display" id="r7-display"></div></div><p id="r7-internal" aria-live="polite"></p><div class="actions"><button id="r7-next" type="button"></button><button id="r7-reset" type="button">最初に戻る</button></div>';
  const morning=f.querySelector('#r7-morning'), noon=f.querySelector('#r7-noon'), next=f.querySelector('#r7-next');
  let step=0;
  function paint(){const a=Number(morning.value), b=Number(noon.value), diff=b-a;
    f.querySelector('#r7-display').textContent=step===2?String(diff):b+' − '+a;
    f.querySelector('#r7-internal').textContent=['入力：二つの数と引き算の指定を受け取った。まだ計算していない。','処理：'+b+' − '+a+' = '+diff+'。内部で差を求めたが、画面にはまだ答えを表示していない。','出力：画面に '+diff+' を表示した。'][step];
    next.textContent=['計算へ進む','表示へ進む','完了'][step];next.disabled=step===2;
  }
  const reset=()=>{step=0;paint();};morning.onchange=noon.onchange=reset;
  next.onclick=()=>{if(step<2)step++;paint();};f.querySelector('#r7-reset').onclick=reset;paint();
}

function pilotArithmeticModels(){
  const op=document.getElementById('r7-operator-model');
  if(op){
    op.innerHTML='<label>演算子 <select><option>+</option><option>-</option><option>*</option></select></label><div class="actions" style="justify-content:center"><span style="padding:8px;border:1px solid #7297c5">8</span><span style="padding:8px;border:1px solid #bc8849" id="r7-op"></span><span style="padding:8px;border:1px solid #7297c5">5</span></div><output aria-live="polite"></output>';
    const select=op.querySelector('select');const paint=()=>{const s=select.value;op.querySelector('#r7-op').textContent=s;op.querySelector('output').textContent='8 '+s+' 5 → '+({'+':13,'-':3,'*':40}[s]);};select.onchange=paint;paint();
  }
  const pack=document.getElementById('r7-packing');
  if(pack){
    pack.innerHTML='<label>品物の個数 <select>'+[0,4,12,17,23].map(n=>'<option '+(n===17?'selected':'')+'>'+n+'</option>').join('')+'</select></label><div id="r7-boxes" style="display:flex;flex-wrap:wrap;gap:8px;margin:12px 0"></div><p id="r7-left"></p><output aria-live="polite"></output>';
    const select=pack.querySelector('select');const paint=()=>{const n=Number(select.value),q=Math.floor(n/5),r=n%5;pack.querySelector('#r7-boxes').innerHTML=Array.from({length:q},(_,i)=>'<span class="r7-packed-box" style="border:1px solid #7297c5;border-radius:5px;padding:6px;color:#447ab9;white-space:nowrap" aria-label="満杯の箱 '+(i+1)+'">●●●●●</span>').join('');pack.querySelector('#r7-left').innerHTML='余り：'+(r?'<span class="r7-leftover" style="color:#b77932">●</span>'.repeat(r):'なし');pack.querySelector('output').textContent=n+' // 5 → '+q+'、'+n+' % 5 → '+r;};select.onchange=paint;paint();
  }
}
function pilotNameFunctionModels(){
  function model(id,label,choices,paint,step=false){
    const el=document.getElementById(id); if(!el)return;
    el.innerHTML='<label></label><select aria-label="'+label+'"></select><pre><code></code></pre><div class="r7-model-text" style="white-space:pre-wrap"></div><output aria-live="polite" style="white-space:pre-wrap"></output>'+(step?'<div class="actions"><button type="button">次の段階</button></div>':'');
    el.querySelector('label').textContent=label;
    const select=el.querySelector('select');choices.forEach(v=>{const opt=document.createElement('option');opt.value=v;opt.textContent=v;select.append(opt)});
    let phase=0;const btn=el.querySelector('button');
    const render=()=>{const data=paint(select.value,phase);el.querySelector('code').textContent=data[0];el.querySelector('.r7-model-text').textContent=data[1];el.querySelector('output').textContent=data[2];if(btn)btn.disabled=phase>=2;};
    select.onchange=()=>{phase=0;render()};if(btn)btn.onclick=()=>{phase=Math.min(2,phase+1);render()};render();
  }
  model('r7-width','横幅（m）',['8','10'],s=>{const w=Number(s);return ['width = '+s+'\\nheight = 5\\nprint(width * height)\\nprint(2 * (width + height))\\nprint("width")','width → 整数'+s,'画面出力：\\n'+w*5+'\\n'+2*(w+5)+'\\nwidth']});
  model('r7-rebind-stage','段階',['右辺評価前','右辺評価直後','代入完了'],s=>['x = 3\\nx = x + 1',['x → 3、右辺：未評価','x → 3、右辺：4','x → 4、右辺：4'][['右辺評価前','右辺評価直後','代入完了'].indexOf(s)],'画面出力なし']);
  model('r7-line-model','記述',['括弧内で改行','セミコロンで区切る'],s=>s==='括弧内で改行'?['x = (\\n    2 + 3\\n)','物理行3・論理行1・代入文1','画面出力なし']:['x = 2; y = 3','物理行1・論理行1・代入文2','画面出力なし']);
  model('r7-name-status','名前の状態',['未設定','None','0','空文字列'],s=>{const v=s==='空文字列'?'""':s;return [(s==='未設定'?'':'total = '+v+'\\n')+'print(total)',s==='未設定'?'total → 対応なし':'total → '+v,s==='未設定'?'画面出力なし／NameError':s==='空文字列'?'画面出力：改行1個':'画面出力：'+s]});
  model('r7-call-model','文字列',['cat','apple','banana'],(s,p)=>['print(len("'+s+'"))','文字： '+Array.from(s).map(c=>'['+c+']').join(' ')+'\\nlenの戻り値：'+(p?s.length:'未評価'),'画面出力：'+(p===2?s.length:'なし')+'\\nprint全体の戻り値：'+(p===2?'None':'未評価')],true);
  model('r7-return-model','呼び出し',['abs(-3)','print(3)'],s=>['x = '+s+'\\nprint(x)','右辺の戻り値・xの参照先：'+(s==='abs(-3)'?'整数3':'None'),'画面出力：\\n'+(s==='abs(-3)'?'3':'3\\nNone')]);
  model('r7-fee-model','入力文字列',['3','4','0','-2','3.5','abc'],s=>{const invalid=s==='abc'||s==='3.5';const failed=invalid||s==='0';return ['text = "'+s+'"\\npeople = int(text)\\nprint(1200 / people)','変換結果：'+(invalid?'ValueError':s)+'\\n除算の評価結果：'+(invalid?'未実行':s==='0'?'ZeroDivisionError':(1200/Number(s)).toFixed(1))+'\\n人数の仕様：'+(invalid?'不適合（整数の表記でない）':Number(s)>0?'適合':'不適合（正の整数でない）'),'画面出力：'+(failed?'なし':(1200/Number(s)).toFixed(1))]});
}
function pilotChoiceModel(model){
 const root=document.getElementById('r7-choice-model');if(!root)return;
 root.innerHTML='<div class="label"></div><div class="r7-model-choices actions" role="group" style="display:flex;flex-wrap:wrap;gap:6px"></div><pre><code></code></pre><div class="r7-cells" style="display:flex;gap:6px;flex-wrap:wrap"></div><div class="r7-model-text" style="white-space:pre-wrap"></div><output aria-live="polite" style="white-space:pre-wrap"></output>';
 const choices=root.querySelector('.r7-model-choices');root.querySelector('.label').textContent=model.label;choices.setAttribute('aria-label',model.label);
 model.rows.forEach((row,i)=>{const button=document.createElement('button');button.type='button';button.textContent=row.choice;button.dataset.modelChoice=String(i);button.setAttribute('aria-pressed','false');button.addEventListener('click',()=>paint(i));choices.append(button)});
 function paint(i){
  const row=model.rows[i];for(const button of choices.children)button.setAttribute('aria-pressed',String(Number(button.dataset.modelChoice)===i));root.querySelector('code').textContent=row.code;
  const cells=root.querySelector('.r7-cells');cells.replaceChildren();
  (row.cells||[]).forEach(c=>{const box=document.createElement('div');box.style.cssText='border:1px solid currentColor;border-radius:4px;padding:6px;text-align:center;min-width:50px';if(c.selected)box.style.borderWidth='3px';const label=document.createElement('div');label.textContent=c.label;const value=document.createElement('strong');value.textContent=c.value;box.append(label,value);if(c.selected){const picked=document.createElement('div');picked.textContent='取得';box.append(picked)}cells.append(box)});
  root.querySelector('.r7-model-text').textContent=row.state;
  root.querySelector('output').textContent='画面出力：'+(row.stdout==='\\n'?'改行1個':row.stdout?'\\n'+row.stdout.replace(/\\n$/,''):'なし')+(row.error?'\\nエラー：'+row.error:'');
 }paint(0);
}
function pilotTrace(trace){
  const el=document.getElementById('pilot-trace');
  if(!el)return;
  let n=0;
  function paint(){
    el.innerHTML='<div class="edu-table"><table><thead><tr>'+trace.headers.map(x=>'<th>'+esc(x)+'</th>').join('')+'</tr></thead><tbody>'+trace.rows.slice(0,n+1).map(row=>'<tr>'+row.map(x=>'<td>'+esc(x)+'</td>').join('')+'</tr>').join('')+'</tbody></table></div><div class="actions"><button type="button" id="pilot-prev" '+(!n?'disabled':'')+'>前の段階</button><button type="button" id="pilot-next" '+(n===trace.rows.length-1?'disabled':'')+'>次の段階</button></div><p aria-live="polite">'+(n+1)+' / '+trace.rows.length+' 段階</p>';
    el.querySelector('#pilot-prev').onclick=()=>{n--;paint()};
    el.querySelector('#pilot-next').onclick=()=>{n++;paint()};
  }paint();
}
"""
# Replace just the guide template in the candidate build, not the authoritative app.
a=js.index("        document.getElementById('lesson').innerHTML = `<article id=\"course-guide\">")
b=js.index("        if(push && location.hash",a)
js=js[:a]+"""        document.getElementById('lesson').innerHTML = `<article id="course-guide">
<h1>Pythonを読む — 全体再設計 R6（候補）</h1>
<p>第1〜4章の27節の試読版です。コードの実行、値・型・式、名前と代入、関数の利用と定義、比較と条件分岐、リストと文字列の読解を学びます。後続の新課程は未実装です。旧96節は参照用の別コースとして残し、情報数学17節は変更していません。</p>
<div class="guide-actions"><button class="primary" onclick="switchTrack('python')">新第1〜4章を学ぶ</button><button onclick="switchTrack('archive')">旧96節を参照する</button><button onclick="switchTrack('math')">情報数学</button></div>
<p>本文の初出用語を押すと、その節の説明と辞典を確認できます。実行欄は実際のPythonを使います（初回通信が必要）。学習記録はR6第1〜4章専用で旧版を上書きしません。</p>
<h2>新しい学習順</h2><ol class="guide-chapters">${lessons.filter(l=>l.track==='python').map(l=>`<li><a href="#lesson/${l.id}">${esc(l.title)}</a></li>`).join('')}</ol>
<h2>比較と参照</h2><p>新経路と旧経路を切り替えて比較できます。新経路の終了後は旧章を続けて読むことを必須としません。</p>
<p><a href="https://dontodor3.github.io/python-yomu/preview/">元のalpha.8プレビュー</a></p></article>`;
"""+js[b:]
js=js.replace('@@R6_CHAPTER_TITLES@@',json.dumps(chapter_titles,ensure_ascii=False))
js=js.replace('第1〜4章の27節',f'第1〜{chapter_count}章の{len(pilot)}節').replace('第1〜4章',f'第1〜{chapter_count}章')
js=js.replace('後続の新課程は未実装です。', '後続の新課程は未実装です。' if len(pilot)<len(expected) else '新課程の全節を収録しています。')
revision=json.loads((ROOT/'site/version.json').read_text())['reviewCandidate']
shell=(SRC/'shell.html').read_text().replace('v14.0-alpha.8',f'R6・第1〜4章 改訂候補（{revision}）').replace('Python本編96節・情報数学17節','新第1〜4章27節・旧参照96節・情報数学17節')
shell=shell.replace('Python本編</button','新第1〜4章</button><button data-track="archive" onclick="switchTrack(\'archive\')" type="button">旧教材（参照）</button',1)
shell=shell.replace('第1〜4章27節',f'第1〜{chapter_count}章{len(pilot)}節').replace('第1〜4章',f'第1〜{chapter_count}章')
shell=re.sub(r'<script>if\(\'serviceWorker\'.*?</script>','',shell)
shell=re.sub(r'<link rel="manifest"[^>]*>','',shell)
groups={'LESSONS':all_lessons,'TERMS':terms,'EXAMPLES':examples,'DIAGRAMS':diagrams}
replace={k:json.dumps(v,ensure_ascii=False) for k,v in groups.items()}
replace.update(STYLE=(SRC/'style.css').read_text()+'\n.question-requirement{font-size:13px;font-weight:600;color:var(--muted);margin:2px 0 8px}.question-code{max-width:100%;overflow-x:auto;white-space:pre}.exercise{scroll-margin-top:100px}.chapter-assessment-guide{margin-top:8px}.r3-no-output,.r3-error{font-size:.9em;color:inherit}.edu-canvas svg{max-width:100%;height:auto} ',WORKER=(SRC/'worker.js').read_text(),APP=js)
for k,v in replace.items():
    assert shell.count('@@'+k+'@@')==1,k
    shell=shell.replace('@@'+k+'@@',v)
dest=ROOT/'r3-build'
dest.mkdir(exist_ok=True)
(dest/'index.html').write_text(shell,encoding='utf-8')
# Comprehensive machine-generated inventory, not a pedagogical pass.
inventory=[]
for l in original:
    if l['track']!='python':continue
    body=l['body']
    inventory.append({'id':l['id'],'title':l['title'],'goal':l['goal'],'terms':l['terms'],
      'headings':re.findall(r'<h3[^>]*>(.*?)</h3>',body,re.S),
      'body_chars':len(re.sub(r'<[^>]+>','',re.sub(r'<svg.*?</svg>','',body,flags=re.S))),
      'authored_links':re.findall(r'data-reviewed-term="([^"]+)"',body),
      'demo':l.get('demo'),'example_count':len(examples.get(l['id'],[])),
      'question_count':1+len(l.get('extra_questions',[]))})
(dest/'legacy-inventory.json').write_text(json.dumps(inventory,ensure_ascii=False,indent=2),encoding='utf-8')
print(f'R3: {len(pilot)} new lessons, {sum(len(examples[l["id"]]) for l in pilot)} verified examples, 96 retained reference lessons, 17 unchanged math lessons; CPython {sys.version.split()[0]}.')
