"""R7.1 pilot helper. No publishing, remote writes, paid API or automatic approval."""
import argparse, hashlib, html, json, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path
import r7_pipeline as r7
ROOT=r7.ROOT
R=r7.R
OPS=R/'r71'
WORK=r7.W/'r71'
CATEGORIES=('readability','accuracy','legacy','assessment','terms_and_figures')
LEGACY={1:[f'1.{i}' for i in range(1,10)],2:['2.1.1','2.1.2','2.2.3','2.3.1','2.3.2','2.3.3','2.3.5','3.2.1','5.1','5.2','5.3','6.1','6.2','1.9']}
RULES=['docs/education/r7/WORKFLOW.md','docs/education/authoring-nonregression-r4.md','docs/education/authoring-depth-r5.md','docs/education/r6-inherited-rules.md','docs/education/feedback-register.md']
RUNTIME=['src/js/03.js','src/js/07.js','src/js/08.js','scripts/build_redesign_r3.py']
def require(ok,message):
    if not ok:raise ValueError(message)
def load(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def save(p,data):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_suffix(p.suffix+'.tmp')
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');tmp.replace(p)
def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT).decode('utf-8')
def hash_bytes(data):return hashlib.sha256(data).hexdigest()
def head():return git('rev-parse','HEAD').strip()
def current_changes():
    return set(git('diff','--name-only','HEAD','--').splitlines())|set(git('ls-files','--others','--exclude-standard').splitlines())
def historic(commit,path):
    return subprocess.check_output(['git','show',f'{commit}:{path}'],cwd=ROOT)
def write_bytes(root,path,content):
    dest=root/path;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(content)
def manifest(folder):
    return {p.relative_to(folder).as_posix():hash_bytes(p.read_bytes()) for p in sorted(folder.rglob('*')) if p.is_file() and p!=folder/'manifest.json'}
def verify_manifest(folder):
    require(load(folder/'manifest.json')==manifest(folder),'review packet changed')
def dedup_defects(prior,ids):
    found={}
    for id in ids:
        for d in prior['lessons'][id]['defects']:
            if d['id'] not in found:found[d['id']]={**d,'lessons':[id]}
            elif id not in found[d['id']]['lessons']:found[d['id']]['lessons'].append(id)
    return list(found.values())
def scopes(packet,prior,baseline):
    old={x['stable_id']:x for x in baseline};reuse=[];review=[]
    for x in packet['lessons']:
        id=x['id'];r=prior['lessons'].get(id,{})
        if r.get('verdict')=='pass' and r.get('fingerprint')==packet['fingerprints'][id] and old.get(id)==x['lesson']:
            reuse.append(id)
        else:review.append(id)
    return review,reuse
def populate(folder,chapter,reader):
    for path in RULES+RUNTIME+[f'src/lessons/{id}.json' for id in LEGACY[chapter]]:
        write_bytes(folder,path,reader(path))
    write_bytes(folder,'review.schema.json',(OPS/'review.schema.json').read_bytes())
    write_bytes(folder,'review-prompt.txt',(OPS/'review-prompt.txt').read_bytes())
# The old full CI can cover an unchanged teaching/runtime/test snapshot.
# Only these metadata and orchestration additions may differ.
OPS_ONLY={'AGENTS.md','HANDOFF.md','docs/education/r7/CONTINUITY.md','docs/education/r7/PROGRESS.json',
          'docs/education/r7/reviews/pilot-status.json','docs/education/r7/reviews/chapter2-rereview-evidence.json',
          'docs/education/r7/reviews/chapter2-round1-evidence.json','scripts/r71.py','tests/test_r71.py','.github/workflows/r71-check.yml'}
def operations_only(paths):
    return all(p in OPS_ONLY or p.startswith('docs/education/r7/r71/') or p.startswith('.codex/') for p in paths)
def ci_matches(ev,fingerprints):
    ci=ev['ci'];candidate=ev['candidate_commit']
    if not ev['fingerprints']==fingerprints or current_changes() or ci['status']!='completed' or ci['conclusion']!='success' or not ci.get('steps') or any(s['status']!='completed' or s['conclusion']!='success' for s in ci['steps']):
        return False
    if not re.fullmatch(r'[0-9a-f]{40}',candidate):return False
    if subprocess.run(['git','merge-base','--is-ancestor',candidate,head()],cwd=ROOT).returncode:return False
    return operations_only(git('diff','--name-only',candidate,head(),'--').splitlines())
def prepare(folder):
    # Scope is derived from manuscript and previous independent version, not author claims.
    p=r7.r6.Project();packet=r7.prepare(p,'2')
    prior=load(R/'reviews/chapter2-independent.json')
    baseline=load(R/'baselines/chapter2-round1.json')
    require(prior['round']==1,'pilot requires original round 1 record; use a new plan for later rounds')
    ids,reused=scopes(packet,prior,baseline)
    require(set(ids)==set(load(OPS/'pilot.json')['scope']['review']),'pilot scope broadened: require coordinator review')
    folder.mkdir(parents=True,exist_ok=False)
    # All relevant dictionary definitions, source files and preceding concepts.
    for x in packet['lessons']:
        x['full_dictionary']=p.packet(x['id'])['dictionary']
    packet['asset_index']='see legacy source files and asset-index.md'
    save(folder/'packet.json',packet)
    populate(folder,2,lambda path:(ROOT/path).read_bytes())
    write_bytes(folder,'asset-index.md',(R/'assets/chapter2.md').read_bytes())
    write_bytes(folder,'prerequisite-chapter.json',(ROOT/'src/redesign-r3/chapter1.json').read_bytes())
    scope={'mode':'rereview','required_ids':ids,'reused_ids':reused,'prior_defects':dedup_defects(prior,ids),'deferred_assets':load(R/'reviews/chapter2-rereview-evidence.json')['deferred_assets'],'fingerprints':packet['fingerprints']}
    save(folder/'scope.json',scope)
    ev=load(R/'reviews/chapter2-rereview-evidence.json')
    # Never present a stale success as current CI.
    ci=ev['ci'] if ci_matches(ev,packet['fingerprints']) else {'status':'not_verified_for_this_packet'}
    save(folder/'mechanical.json',ci)
    save(folder/'manifest.json',manifest(folder))
    return scope
def benchmark_packet(case,folder):
    # Do not copy the repository, historical review records, author checklists, answer labels or Git history.
    chapter=case['chapter'];commit=case['commit'];reader=lambda path:historic(commit,path)
    lessons=json.loads(reader(f'src/redesign-r3/chapter{chapter}.json'))
    plan=json.loads(reader('docs/education/curriculum-r3.json'))
    new_terms=json.loads(reader('src/redesign-r3/terms.json'))
    plans={x['id']:x for x in plan['lessons']}
    rows=[]
    for l in lessons:
        terms={k:new_terms[k] if k in new_terms else json.loads(reader(f'src/terms/{k}.json')) for k in l['terms']}
        rows.append({'id':l['stable_id'],'lesson':l,'plan':plans[l['stable_id']],'full_dictionary':terms})
    fps={x['id']:hash_bytes(json.dumps(x,sort_keys=True,ensure_ascii=False).encode()) for x in rows}
    folder.mkdir(parents=True,exist_ok=False)
    populate(folder,chapter,reader)
    if chapter==2:write_bytes(folder,'prerequisite-chapter.json',reader('src/redesign-r3/chapter1.json'))
    save(folder/'packet.json',{'chapter':chapter,'lessons':rows,'fingerprints':fps})
    save(folder/'scope.json',{'mode':'independent_chapter_review','required_ids':list(fps),'reused_ids':[],'prior_defects':[],'fingerprints':fps})
    save(folder/'mechanical.json',{'status':'historical case; no current CI claim; inspect actual code'})
    save(folder/'manifest.json',manifest(folder))
def review_shape(packet,scope,answer):
    require(set(answer)=={'rows','resolutions','limitations'} and isinstance(answer['limitations'],list) and all(isinstance(v,str) for v in answer['limitations']),'invalid review envelope')
    ids=scope['required_ids'];rows=answer['rows']
    require(len(rows)==len(ids) and {x['id'] for x in rows}==set(ids),'missing, duplicate or extra required review rows')
    actual={x['id']:x['lesson'] for x in packet['lessons']}
    for x in rows:
        id=x['id'];require(x['fingerprint']==packet['fingerprints'][id],f'{id}: stale review')
        require(x['verdict'] in ('pass','fail','blocked'),f'{id}: invalid verdict')
        require(set(x['checks'])==set(CATEGORIES),f'{id}: missing categories')
        l=actual[id];hay=html.unescape(re.sub(r'<[^>]+>','',l['body']))+'\n'+json.dumps(l,ensure_ascii=False)
        for ck in x['checks'].values():
            require(ck['status'] in ('pass','fail','blocked') and bool(ck['evidence'].strip()) and bool(ck['anchor']) and ck['anchor'] in hay,f'{id}: invalid check/anchor')
        for d in x['defects']:
            require(d['severity'] in ('major','medium','minor') and d['anchor'] and d['anchor'] in hay and all(d[k].strip() for k in ('id','reason','impact','required_fix')),f'{id}: invalid defect')
        if x['verdict']=='pass':
            require(not x['defects'] and all(z['status']=='pass' for z in x['checks'].values()),f'{id}: pass with defect')
        else:require(bool(x['defects']),f'{id}: missing defect or blocker')
    expected={d['id'] for d in scope['prior_defects']};res=answer['resolutions']
    require(len(res)==len(expected) and {d['id'] for d in res}==expected,'missing or extra prior-defect resolution')
    for d in res:require(d['status'] in ('resolved','unresolved','blocked') and d['evidence'].strip(),'invalid resolution')
    return all(x['verdict']=='pass' for x in rows) and all(d['status']=='resolved' for d in res)
def chatgpt_login():
    require(not any(os.environ.get(k) for k in ('OPENAI_API_KEY','CODEX_API_KEY')),'API key present; pilot uses ChatGPT login only')
    require(shutil.which('codex'),'Codex CLI unavailable')
    s=subprocess.run(['codex','login','status'],text=True,capture_output=True,timeout=30)
    require(s.returncode==0 and 'chatgpt' in (s.stdout+s.stderr).lower(),'ChatGPT login not verified; do not use paid API')
def events_meta(stdout):
    threads=[];usage=[];done=False
    for line in stdout.splitlines():
        try:x=json.loads(line)
        except ValueError:continue
        if x.get('type')=='thread.started' and x.get('thread_id'):threads.append(x['thread_id'])
        if x.get('type')=='turn.completed':done=True;usage.append(x.get('usage'))
    require(len(set(threads))==1 and done,'missing actual thread/completion event')
    return {'session_ref':'codex-exec:'+threads[0],'usage':usage or None}
def execute(cwd,prompt,out,*,sandbox,schema=None,model=None,effort='high'):
    chatgpt_login();out=Path(out).resolve();out.parent.mkdir(parents=True,exist_ok=True)
    require(not out.exists(),'output already exists')
    cmd=['codex','exec','--json','--ephemeral','--ignore-user-config','--sandbox',sandbox,'--skip-git-repo-check','-c','approval_policy="never"','-c',f'model_reasoning_effort="{effort}"','-c','agents.max_depth=1','-c','agents.max_threads=2','-o',str(out)]
    if model:cmd+=['--model',model]
    if schema:cmd+=['--output-schema',str(schema)]
    cmd+=['-']
    t=time.monotonic()
    # No raw stderr/events committed: they may include local paths or tool output.
    result=subprocess.run(cmd,cwd=cwd,input=prompt,text=True,capture_output=True,timeout=1800)
    require(result.returncode==0 and out.is_file(),'Codex task failed/stopped; inspect client and local state; no retry escalation')
    meta=events_meta(result.stdout);meta.update({'elapsed_seconds':round(time.monotonic()-t,1),'model_requested':model,'reasoning_requested':effort,'sandbox':sandbox,'auth':'ChatGPT','cli_version':subprocess.check_output(['codex','--version'],text=True).strip()})
    return meta
def run_review(folder,out,model=None,effort='high'):
    verify_manifest(folder)
    out.mkdir(parents=True,exist_ok=False)
    with tempfile.TemporaryDirectory(prefix='r71-review-') as temp:
        scratch=Path(temp)/'input';shutil.copytree(folder,scratch)
        raw=out/'review.json'
        meta=execute(scratch,(scratch/'review-prompt.txt').read_text(encoding='utf-8'),raw,sandbox='read-only',schema=scratch/'review.schema.json',model=model,effort=effort)
        verify_manifest(scratch)
    meta['packet_manifest_sha256']=hash_bytes((folder/'manifest.json').read_bytes());meta['review_sha256']=hash_bytes(raw.read_bytes())
    meta['separation']='fresh exec, read-only, copied packet without .git; not a confidentiality boundary'
    save(out/'provenance.json',meta)
    answer=load(raw)
    passed=review_shape(load(folder/'packet.json'),load(folder/'scope.json'),answer)
    return answer,meta,passed
def load_bound_review(folder,out):
    verify_manifest(folder)
    answer=load(out/'review.json');meta=load(out/'provenance.json')
    require(meta['packet_manifest_sha256']==hash_bytes((folder/'manifest.json').read_bytes()) and meta['review_sha256']==hash_bytes((out/'review.json').read_bytes()),'review/packet evidence mismatch')
    require(meta.get('session_ref','').strip() and meta.get('separation','').strip(),'missing independent provenance (not machine-certified)')
    return answer,meta
def capture_cloud(folder,out,answer_file,session_ref,activity_ref):
    """Import an actual separate Cloud thread result; a coordinator must inspect activity."""
    verify_manifest(folder)
    require(session_ref.strip() and activity_ref.strip(),'actual thread and activity reference required')
    require(not session_ref.startswith('codex-exec:'),'cannot claim CLI provenance for a Cloud thread')
    answer=load(answer_file)
    review_shape(load(folder/'packet.json'),load(folder/'scope.json'),answer)
    out.mkdir(parents=True,exist_ok=False)
    shutil.copy2(answer_file,out/'review.json')
    meta={'session_ref':'cloud:'+session_ref,'activity_ref':activity_ref,'separation':'separate Cloud thread reported by coordinator; parent tools/permissions shared; not machine-certified','auth':'Cloud; coordinator attestation','packet_manifest_sha256':hash_bytes((folder/'manifest.json').read_bytes()),'review_sha256':hash_bytes((out/'review.json').read_bytes()),'usage':None}
    save(out/'provenance.json',meta)
    return meta
def verify_live_inputs(folder):
    for path in RULES+RUNTIME+[f'src/lessons/{id}.json' for id in LEGACY[2]]:
        require((folder/path).read_bytes()==(ROOT/path).read_bytes(),f'review input changed: {path}')
    require((folder/'prerequisite-chapter.json').read_bytes()==(ROOT/'src/redesign-r3/chapter1.json').read_bytes(),'prerequisite chapter changed')
def assemble(folder,out):
    packet=load(folder/'packet.json');scope=load(folder/'scope.json');answer,meta=load_bound_review(folder,out)
    require(scope['mode']=='rereview','historical benchmark cannot produce production approval')
    verify_live_inputs(folder)
    passed=review_shape(packet,scope,answer)
    p=r7.r6.Project();now={id:r7.fingerprint(p,id) for id in r7.chapter_ids(p,'2')}
    require(now==packet['fingerprints'],'current manuscript/dependency fingerprint changed')
    prior=load(R/'reviews/chapter2-independent.json');base=load(R/'baselines/chapter2-round1.json')
    ids,reused=scopes(packet,prior,base)
    require(ids==scope['required_ids'] and reused==scope['reused_ids'],'review scope differs')
    rows={x['id']:{k:v for k,v in x.items() if k!='id'} for x in answer['rows']}
    for id in reused:
        rows[id]=prior['lessons'][id]
    review={'chapter':2,'round':2,'role':'independent_ai','session_ref':meta['session_ref'],'reviewed_commit':head(),'scope':'R7.1 pilot changed/dependency scope; previous exact fingerprint rows reused','lessons':rows,'prior_defect_resolution':answer['resolutions'],'chapter_verdict':'pass' if passed else 'fail','limitations':answer['limitations'],'reused_ids':reused,'provenance':meta,'publication':'not_authorized','mechanical_gate':'not_certified_by_assemble'}
    r7.validate_review(p,review)
    save(out/'review-candidate.json',review)
    return review
def local_checks(folder):
    folder.mkdir(parents=True,exist_ok=True);results=[]
    for args in [('tests/test_r6_pipeline.py',),('tests/test_r7_pipeline.py',),('scripts/r7_pipeline.py','pilot'),('scripts/r7_pipeline.py','chapter2-batch'),('scripts/build_redesign_r3.py',)]:
        result=subprocess.run([sys.executable,*args],cwd=ROOT,text=True,capture_output=True,timeout=300)
        results.append({'command':list(args),'returncode':result.returncode})
        (folder/('check-'+str(len(results))+'.txt')).write_text(result.stdout+'\n'+result.stderr,encoding='utf-8')
        save(folder/'checks.json',results)
        require(result.returncode==0,'local mechanical check failed; preserve diff and stop')
    return results
def enforce_changes(base,allowed):
    require(head()==base,'HEAD changed by child agent')
    require(current_changes()<=set(allowed),'unexpected change outside author allowlist')
def repair(folder,out,model,effort,base,allowed):
    before={p:hash_bytes((ROOT/p).read_bytes()) for p in allowed if (ROOT/p).is_file()}
    findings=load(out/'review.json')
    prompt='R7.1 bounded author repair. Read R7 rules, actual manuscript and old assets. Fix only the following independent defects. Never edit tests/gates/approved unaffected lessons, commit, push or change branch. Allowed paths: '+json.dumps(allowed)+'\n'+json.dumps(findings,ensure_ascii=False)
    meta=execute(ROOT,prompt,out/'author-result.txt',sandbox='workspace-write',model=model,effort=effort)
    enforce_changes(base,allowed)
    after={p:hash_bytes((ROOT/p).read_bytes()) for p in allowed if (ROOT/p).is_file()}
    require(before!=after,'repair produced no changed file')
    save(out/'author-provenance.json',meta)
    (out/'repair.diff').write_text(git('diff','HEAD','--',*allowed),encoding='utf-8')
    local_checks(out/'local')
def cycle(args):
    require(git('branch','--show-current').strip()=='rebuild/r7','use dedicated rebuild/r7 checkout')
    require(not current_changes(),'start from clean checkpoint; do not overwrite uncommitted work')
    base=head();allowed=load(OPS/'pilot.json')['repair_paths'];run=WORK/('cycle-'+time.strftime('%Y%m%d-%H%M%S'))
    run.mkdir(parents=True,exist_ok=False)
    state={'base':base,'status':'running','rounds':[],'published':False,'approval':False}
    save(run/'state.json',state)
    previous=set();sessions=set()
    try:
        for n in range(1,4):
            packet=run/f'packet-{n}';out=run/f'round-{n}'
            prepare(packet);answer,meta,passed=run_review(packet,out,args.model,args.effort)
            require(meta['session_ref'] not in sessions,'review session reused');sessions.add(meta['session_ref'])
            review=assemble(packet,out)
            state['rounds'].append({'n':n,'review':str(out.relative_to(ROOT)),'passed':passed,'session_ref':meta['session_ref']})
            save(run/'state.json',state)
            if passed:
                state['status']='review_candidate_ready_ci_and_calibration_required';break
            if any(x['verdict']=='blocked' for x in answer['rows']) or any(d['status']=='blocked' for d in answer['resolutions']):
                state['status']='blocked_evidence';break
            unresolved={d['id'] for d in answer['resolutions'] if d['status']!='resolved'}|{d['id'] for x in answer['rows'] for d in x['defects']}
            if not args.repair or n==3 or (previous and unresolved==previous):
                state['status']='unresolved_review_stop';break
            previous=unresolved;repair(packet,out,args.model,args.effort,base,allowed)
            require(load(out/'author-provenance.json')['session_ref'] not in sessions,'author session reused reviewer thread')
        enforce_changes(base,allowed)
    except Exception as e:
        state['status']='blocked';state['reason']=str(e)
        raise
    finally:
        state['changes']=sorted(current_changes());save(run/'state.json',state);print(run/'state.json')
    return run
def score(case,answer,adjudication):
    # Adjudication is performed *after* the raw answer is frozen; not automated semantic grading.
    findings={(x['id'],i) for x in answer['rows'] for i,_ in enumerate(x['defects'])}
    expected={d['id']:d for d in case['expected']}
    seen=set();detected=set();false_positives=0;unknown=0;negative=set(case.get('negative_controls',[]));negative_failures=set()
    for x in adjudication:
        key=(x['lesson'],x['index']);require(key in findings and key not in seen and x['reason'].strip(),'invalid adjudication reference');seen.add(key)
        label=x['label'];require(label in ('match','partial','valid_new','false_positive','unresolved','negative_control'),'invalid adjudication label')
        if label in ('match','partial'):
            require(x['gold_id'] in expected,'unknown gold ID')
            if label=='match':detected.add(x['gold_id'])
        elif label=='negative_control':
            require(x['gold_id'] in negative,'unknown negative control');negative_failures.add(x['gold_id'])
        elif label=='false_positive':false_positives+=1
        elif label=='unresolved':unknown+=1
    require(seen==findings,'every finding needs adjudication')
    missing=sorted(set(expected)-detected)
    return {'detected':sorted(detected),'missing':missing,'missed_major_medium':sorted(k for k in missing if expected[k]['severity'] in ('major','medium')),'false_positives':false_positives,'unresolved':unknown,'negative_control_failures':sorted(negative_failures),'adjudication_is_semantic_not_machine_proof':True}
def calibrate(adjudication):
    """Adjudicator reads gold only after all three separate raw answers are frozen."""
    data=load(adjudication);cases=load(OPS/'benchmarks.json')['cases'];refs=set();scores={}
    require(set(data['cases'])=={c['id'] for c in cases},'three benchmark cases required')
    require(data.get('adjudicator_session_ref','').strip(),'independent post-review adjudicator reference required')
    for case in cases:
        id=case['id'];folder=WORK/'bench'/id/'packet';out=folder.parent/'result'
        answer,meta=load_bound_review(folder,out);scope=load(folder/'scope.json')
        require(scope['mode']=='independent_chapter_review' and not scope['prior_defects'],'not a blind-packet benchmark')
        review_shape(load(folder/'packet.json'),scope,answer)
        require(meta['session_ref'] not in refs,'benchmark sessions must be distinct');refs.add(meta['session_ref'])
        mapping=data['cases'][id];require(mapping['review_sha256']==meta['review_sha256'],'adjudication for wrong raw answer')
        scores[id]={'score':score(case,answer,mapping['findings']),'session_ref':meta['session_ref'],'review_sha256':meta['review_sha256'],'packet_manifest_sha256':meta['packet_manifest_sha256']}
    require(data['adjudicator_session_ref'] not in refs,'adjudicator must be separate from test reviewers')
    values=[x['score'] for x in scores.values()]
    accepted=all(not x['missed_major_medium'] and not x['unresolved'] and not x['negative_control_failures'] for x in values) and sum(x['false_positives'] for x in values)<=1
    return {'accepted':accepted,'scores':scores,'adjudicator_session_ref':data['adjudicator_session_ref'],'adjudication_sha256':hash_bytes(Path(adjudication).read_bytes()),'limits':'known historical sample, semantic adjudication not machine-certified; at most one other adjudicated false positive allowed; no claim of human learning'}
def seal(folder,out,adjudication,attestation):
    """Internal pilot gate. Writes files only after all evidence checks; no Git/network writes."""
    require(git('branch','--show-current').strip()=='rebuild/r7' and not current_changes(),'seal only from a clean canonical branch checkpoint')
    review=assemble(folder,out);require(review['chapter_verdict']=='pass','independent review has not passed')
    calibration=calibrate(adjudication);require(calibration['accepted'],'benchmark calibration failed')
    refs={v['session_ref'] for v in calibration['scores'].values()}|{calibration['adjudicator_session_ref']}
    require(review['session_ref'] not in refs,'production review must be separate from benchmark and adjudication')
    # Human/AI controller attestation is evidence, not something the script can certify.
    att=load(attestation)
    require(att['review_session_ref']==review['session_ref'] and att['review_sha256']==review['provenance']['review_sha256'] and att['adjudication_sha256']==calibration['adjudication_sha256'],'attestation refers to another run')
    for k in ('coordinator_session_ref','independence_evidence','benchmark_evidence','mechanical_evidence'):
        require(isinstance(att.get(k),str) and att[k].strip(),f'missing attestation {k}')
    require(att['coordinator_session_ref']!=review['session_ref'] and att.get('author_is_not_reviewer') is True,'author/reviewer separation not affirmed')
    ev=load(R/'reviews/chapter2-rereview-evidence.json')
    require(ci_matches(ev,{id:row['fingerprint'] for id,row in review['lessons'].items()}),'new or mismatched CI evidence; stop and verify latest full GitHub Actions run before sealing')
    # The pinned pilot CI was verified against actual GitHub API/logs before this program was committed.
    # For a new manuscript, the coordinator must first save a new verified CI record and attestation.
    require(att.get('ci_run')==ev['ci']['run'] and att.get('ci_commit')==ev['candidate_commit'],'attestation CI mismatch')
    root=R/'reviews';old=root/'chapter2-independent.json';archive=root/'chapter2-independent-round1.json'
    require(load(old)['round']==1 and not archive.exists(),'round 1 already archived or changed; do not overwrite')
    evidence=root/'r71-chapter2-pilot';require(not evidence.exists(),'pilot evidence directory already exists')
    progress=load(R/'PROGRESS.json');status=load(root/'pilot-status.json')
    require(progress['chapter_gates']['1']['status']=='approved','chapter 1 gate missing')
    before=head()
    for id,row in review['lessons'].items():
        state={'fingerprint':row['fingerprint'],'author':'reviewed','mechanical':'structure_passed','independent_ai':'passed','human_trial':'not_run'}
        next(p for p in progress['rows'] if p['id']==id).update(state);status['lessons'][id]=state
    progress['independent_approved']=sum(r['independent_ai']=='passed' for r in progress['rows'])
    progress['chapter_gates']['2']={'status':'approved','evidence':'docs/education/r7/reviews/chapter2-gate.json'}
    progress['next']='第2章内部承認、R7.1試行結果を統括確認後に第3章へ。正式公開禁止。'
    gate={'chapter':2,'gate':'approved','scope':'internal R7.1 pilot, not publication','reviewed_commit':before,'manuscript_blob':git('rev-parse',f'{before}:src/redesign-r3/chapter2.json').strip(),'independent_verdict':'pass','fingerprints':ev['fingerprints'],'mechanical':{'run':ev['ci']['run'],'job':ev['ci']['job'],'conclusion':'success','all_steps_success':True,'candidate_commit':ev['candidate_commit']},'calibration':'docs/education/r7/reviews/r71-chapter2-pilot/calibration.json','human_trial':'not_run','publication':'not_authorized'}
    review['mechanical_gate']='verified CI '+str(ev['ci']['run']);review['mechanical_run']=ev['ci']['run'];review['manuscript_blob']=gate['manuscript_blob']
    # All validation precedes writes. Commit all files together; interruptions leave visible uncommitted files.
    archive.write_bytes(old.read_bytes());evidence.mkdir()
    for name in ('review.json','provenance.json'):shutil.copy2(out/name,evidence/name)
    shutil.copy2(folder/'manifest.json',evidence/'production-packet-manifest.json')
    for case in load(OPS/'benchmarks.json')['cases']:
        id=case['id'];d=evidence/id;d.mkdir()
        for name in ('review.json','provenance.json'):shutil.copy2(WORK/'bench'/id/'result'/name,d/name)
        shutil.copy2(WORK/'bench'/id/'packet'/'manifest.json',d/'packet-manifest.json')
    save(evidence/'calibration.json',calibration);shutil.copy2(adjudication,evidence/'adjudication.json');shutil.copy2(attestation,evidence/'attestation.json')
    save(old,review);save(root/'chapter2-gate.json',gate);save(root/'pilot-status.json',status);save(R/'PROGRESS.json',progress)
    (ROOT/'HANDOFF.md').write_text('# Pythonを読む — 最新引き継ぎ\n第1章・第2章内部承認済み。第2章R7.1試行の独立審査、較正、CI '+str(ev['ci']['run'])+' と全指紋を照合。reviews/chapter2-gate.json と reviews/r71-chapter2-pilot/ を参照。統括が試行の限界・実測を確認後、第3章の制作を開始。第4章input-convertの旧模型移管未実装。人間試読0、正式公開・mainマージ禁止。\n',encoding='utf-8')
    print('Internal gate files written. Review and commit together; no push or deployment performed.')
def existing_review(folder,out):
    # Incomplete results are not approvals; preserve them before an explicit rerun.
    if not out.exists():return False
    if not (out/'review.json').is_file() or not (out/'provenance.json').is_file():
        archived=out.with_name(out.name+'-incomplete-'+time.strftime('%Y%m%d-%H%M%S'))
        out.rename(archived);return False
    answer,meta=load_bound_review(folder,out)
    review_shape(load(folder/'packet.json'),load(folder/'scope.json'),answer)
    return True
def run_adjudicator(cases,out,model,effort):
    # Gold and raw answers are provided only to this new scoring session.
    out.mkdir(parents=True,exist_ok=False)
    with tempfile.TemporaryDirectory(prefix='r71-adjudication-') as tmp:
        folder=Path(tmp)
        write_bytes(folder,'benchmarks.json',(OPS/'benchmarks.json').read_bytes())
        for case in cases:
            id=case['id'];src=WORK/'bench'/id
            shutil.copytree(src/'packet',folder/id/'packet')
            shutil.copytree(src/'result',folder/id/'result')
        write_bytes(folder,'adjudication.schema.json',(OPS/'adjudication.schema.json').read_bytes())
        m=execute(folder,'Independently adjudicate the already-frozen benchmark raw reviews. Read benchmarks.json, all actual packets and raw results. Do not grade by matching words only: verify the same concrete conceptual defect and its impact. For each finding use lesson ID and zero-based index in its defects array, label match/partial/valid_new/false_positive/unresolved/negative_control, gold_id if relevant, and concrete reason in Japanese. Do not classify an unknown but real issue as a false positive. Copy each review_sha256 from provenance.json. Return only the schema JSON. Do not edit files.',out/'adjudication-raw.json',sandbox='read-only',schema=folder/'adjudication.schema.json',model=model,effort=effort)
    answer=load(out/'adjudication-raw.json')
    answer['adjudicator_session_ref']=m['session_ref']
    save(out/'adjudication.json',answer);save(out/'provenance.json',m)
    return out/'adjudication.json'
def trial(args):
    # One explicit invocation, no polling or hidden API spending; completed cases are reused.
    require(git('branch','--show-current').strip()=='rebuild/r7' and not current_changes(),'trial starts from a clean rebuild/r7 checkpoint')
    chatgpt_login()
    cases=load(OPS/'benchmarks.json')['cases'];statepath=WORK/'trial-state.json'
    old_state=load(statepath) if statepath.exists() else None
    if old_state and old_state.get('status') in ('calibration_failed','production_finished'):
        print('Previous trial is finished or failed calibration. Preserve evidence; coordinator must evaluate before starting a new trial.')
        return
    state={'status':'calibrating','base':head(),'cases':{},'approval':False,'published':False}
    save(statepath,state)
    try:
        for case in cases:
            id=case['id'];folder=WORK/'bench'/id/'packet';out=folder.parent/'result'
            if not folder.exists():benchmark_packet(case,folder)
            verify_manifest(folder)
            if not existing_review(folder,out):run_review(folder,out,args.model,args.effort)
            _,meta=load_bound_review(folder,out)
            state['cases'][id]={'session_ref':meta['session_ref'],'review_sha256':meta['review_sha256']};save(statepath,state)
        out=WORK/'adjudication';adj=out/'adjudication.json'
        if not adj.exists():
            if out.exists():out.rename(out.with_name(out.name+'-incomplete-'+time.strftime('%Y%m%d-%H%M%S')))
            adj=run_adjudicator(cases,out,args.model,args.effort)
        result=calibrate(adj);save(WORK/'calibration.json',result)
        state['calibration']=result['accepted']
        if not result['accepted']:
            state['status']='calibration_failed';return
        state['status']='production_review';save(statepath,state)
        # If an earlier production run exists, do not silently restart it and consume more allowance.
        prior_cycles=sorted(WORK.glob('cycle-*/state.json'))
        if prior_cycles:
            state['status']='existing_production_checkpoint';state['production']=str(prior_cycles[-1].relative_to(ROOT));return
        args.repair=True
        run=cycle(args);state['production']=str((run/'state.json').relative_to(ROOT))
        state['status']='production_finished'
    except Exception as e:
        state['status']='blocked';state['reason']=str(e);raise
    finally:
        save(statepath,state);print(statepath)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('command',choices=['prepare','review','capture-cloud','assemble','cycle','benchmark','score','calibrate','seal','trial'])
    ap.add_argument('--packet',type=Path,default=WORK/'packet');ap.add_argument('--out',type=Path,default=WORK/'review')
    ap.add_argument('--case');ap.add_argument('--run',action='store_true');ap.add_argument('--repair',action='store_true');ap.add_argument('--model');ap.add_argument('--effort',choices=['medium','high','xhigh'],default='high');ap.add_argument('--adjudication',type=Path);ap.add_argument('--answer',type=Path);ap.add_argument('--session-ref');ap.add_argument('--activity-ref');ap.add_argument('--attestation',type=Path)
    a=ap.parse_args()
    require(load(OPS/'pilot.json').get('status')!='paused_by_user','R7.1 paused by user; use normal ChatGPT two-chapter workflow')
    if a.command=='prepare':print(prepare(a.packet))
    elif a.command=='review':print(run_review(a.packet,a.out,a.model,a.effort)[2])
    elif a.command=='capture-cloud':
        require(a.answer and a.session_ref and a.activity_ref,'answer and actual Cloud session/activity references required')
        print(capture_cloud(a.packet,a.out,a.answer,a.session_ref,a.activity_ref))
    elif a.command=='assemble':print(assemble(a.packet,a.out)['chapter_verdict'])
    elif a.command=='calibrate':
        require(a.adjudication,'post-review adjudication file required')
        result=calibrate(a.adjudication);save(WORK/'calibration.json',result);print(json.dumps(result,ensure_ascii=False))
    elif a.command=='seal':
        require(a.adjudication and a.attestation,'post-review adjudication and coordinator attestation required')
        seal(a.packet,a.out,a.adjudication,a.attestation)
    elif a.command=='cycle':cycle(a)
    elif a.command=='trial':trial(a)
    else:
        case=next((x for x in load(OPS/'benchmarks.json')['cases'] if x['id']==a.case),None);require(case,'select case-a, case-b or case-c')
        if a.command=='benchmark':
            folder=WORK/'bench'/a.case/'packet';benchmark_packet(case,folder);print(folder)
            if a.run:run_review(folder,folder.parent/'result',a.model,a.effort)
        else:
            require(a.adjudication,'supply independent post-review mapping')
            raw=WORK/'bench'/a.case/'result'/'review.json'
            print(json.dumps(score(case,load(raw),load(a.adjudication)),ensure_ascii=False))
if __name__=='__main__':main()
