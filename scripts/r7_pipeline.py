"""R7: reuse R6 deterministic candidate detection; track distinct evidence layers.
No author self-approval, no semantic judgment inferred from string matching.
"""
import argparse, json, sys, re, hashlib, html
from pathlib import Path
import r6_pipeline as r6
from r7_runtime_evidence import matches_exception
ROOT=r6.ROOT; R=ROOT/'docs/education/r7'; W=ROOT/'r7-work'
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def dump(p,x):r6.dump(p,x)
def text_hash(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def fingerprint(p,id,packet=None):
    x=packet if packet is not None else p.packet(id)
    chapter=next((str(i+1) for i,ch in enumerate(p.plan['chapters']) if id in ch['lessons']),'math')
    asset=R/'assets'/f'chapter{chapter}.md'
    return r6.digest({'lesson':x['lesson'],'plan':x['plan'],'dictionary':x['dictionary'],'dependency':x['plan_hash'],'policy':text_hash(R/'WORKFLOW.md'),'chapter_assets':text_hash(asset) if asset.exists() else None})
def chapter_ids(p,chapter):
    return p.plan['chapters'][int(chapter)-1]['lessons'] if chapter!='math' else [i for i in p.ids if i.startswith('math-')]
def check_cards(x,decisions):
    """Require every detected term group to be decided, with real chosen marker. Earlier homonyms need reasons."""
    groups=x['links']['groups']; errs=list(x['links']['structural_errors'])
    if set(groups)!=set(decisions):errs.append({'missing_decisions':sorted(set(groups)-set(decisions)),'stale_decisions':sorted(set(decisions)-set(groups))})
    for k,hs in groups.items():
        if k not in decisions:continue
        d=decisions[k]; actual=[h for h in hs if h['linked']]
        if not d.get('reason','').strip():errs.append({'no_reason':k})
        if d['status']=='linked':
            if len(actual)!=1 or actual[0]['id']!=d.get('occurrence'):errs.append({'wrong_marker':k})
            elif any((h['block'],h['start'])<(actual[0]['block'],actual[0]['start']) for h in hs) and not d.get('earlier_reason'):errs.append({'earlier_occurrence':k})
        elif d['status']=='excluded':
            if actual:errs.append({'excluded_has_marker':k})
        else:errs.append({'unresolved':k})
    return errs

def question_signature(q):
    """A choice permutation must keep every option paired with its feedback and correctness."""
    options=q['options']; feedback=q['feedback']; correct=q['correct']
    assert len(options)==len(feedback) and len(set(options))==len(options) and 0<=correct<len(options)
    return (q['question'],sorted((o,feedback[i],i==correct) for i,o in enumerate(options)))

def verify_legacy_examples(before,after,repairs=(),allow_reorder=False):
    """Retain all pilot assets except exact, recorded defect corrections."""
    slots={}
    for repair in repairs:
        key=(repair['stable_id'],repair['extra_index'])
        assert key not in slots and repair['defect'] and repair['reason'].strip(),('invalid repair',key)
        slots[key]=repair
    used=set()
    for l in before:
        n=next(z for z in after if z['stable_id']==l['stable_id'])
        if allow_reorder:
            assert question_signature(n)==question_signature(l),(l['stable_id'],'main question changed')
        else:
            for field in ('question','options','correct','feedback'):
                assert n[field]==l[field],(l['stable_id'],field,'changed/removed pilot asset')
        assert n['examples'][:len(l['examples'])]==l['examples'],(l['stable_id'],'examples','changed/removed pilot asset')
        expected=list(l['extra_questions'])
        for j,q in enumerate(expected):
            key=(l['stable_id'],j)
            if key in slots:
                repair=slots[key]
                assert repair['before']==q and repair['after']!=q,(key,'repair does not match baseline')
                expected[j]=repair['after'];used.add(key)
        actual=n['extra_questions'][:len(expected)]
        if allow_reorder:
            assert len(actual)==len(expected) and all(question_signature(a)==question_signature(b) for a,b in zip(actual,expected)),(l['stable_id'],'extra questions changed')
        else:
            assert actual==expected,(l['stable_id'],'extra_questions','changed/removed pilot asset')
    assert used==set(slots),('unused or invalid repair',set(slots)-used)

def verify_assessment_revision(before,after,ledger):
    """Exact assessment-only diff; preserve all teaching content and old assessment provenance."""
    import copy
    expected=copy.deepcopy(before)
    by_id={l['stable_id']:l for l in expected}
    keys=('question','options','correct','feedback','revision')
    def fields(q):return {k:q[k] for k in keys if k in q}
    seen=set()
    for row in ledger:
        key=(row['stable_id'],row['index'])
        assert key not in seen,key
        seen.add(key)
        l=by_id[key[0]]
        q=l if key[1]==0 else l['extra_questions'][key[1]-1]
        assert fields(q)==row['before'],key
        assert row['before']['question']==row['after']['question'] and row['before']['correct']==row['after']['correct'],key
        for k in keys:q.pop(k,None)
        q.update(row['after'])
        question_signature(q)
    assert expected==after,'unrecorded change outside assessment revision'

def choice_cue_audit(questions):
    from collections import Counter
    n=len(questions)
    assert n
    def size(s):return len(s.encode('utf-16-le'))//2
    def score(kind,tie):
        count=0
        for q in questions:
            sizes=list(map(size,q['options']))
            target=(max if kind=='longest' else min)(sizes)
            matches=[i for i,x in enumerate(sizes) if x==target]
            count+=int(matches[0 if tie=='first' else -1]==q['correct'])
        return count
    return {'n':n,'positions':dict(Counter(q['correct'] for q in questions)),
            **{kind+'_'+tie:score(kind,tie) for kind in ('longest','shortest') for tie in ('first','last')}}

def check_choice_cues(questions):
    result=choice_cue_audit(questions)
    # Screening threshold, not proof of educational validity.
    assert max(result[k] for k in ('longest_first','longest_last','shortest_first','shortest_last'))<=result['n']*0.625,result
    return result

def prepare(p,chapter):
    ids=chapter_ids(p,chapter);packets=[p.packet(i) for i in ids]; terms={k:v for x in packets for k,v in x['dictionary'].items()}
    new_terms=load(r6.SRC/'redesign-r3/terms.json')
    scoped_sources={k:'src/redesign-r3/terms-chapter'+str(n)+'.json' for n,d in p.chapter_terms.items() for k in d}
    # Human/AI reading packet: full prose and questions once, dictionary definition once.
    # Exact occurrence details remain available in the deterministic source packet.
    lessons=[]
    for x in packets:
        l=x['lesson']; links=x['links']; summary={}
        for k,hs in links['groups'].items():
            chosen=next((h for h in hs if h['linked']),hs[0]); b=links['blocks'][chosen['block']]['text']
            summary[k]={'count':len(hs),'chosen':chosen,'excerpt':b[max(0,chosen['start']-24):chosen['end']+24], 'first':hs[0]}
        lessons.append({'id':x['id'],'path':x['path'],'lesson':l,'plan':x['plan'],'candidate_summary':summary,'structural_errors':links['structural_errors']})
    data={'chapter':chapter,'fingerprints':{x['id']:fingerprint(p,x['id'],x) for x in packets},'lessons':lessons,'dictionary':{k:{'name':v['name'],'definition':v['definition'],'related':v.get('related',[]),'source_path':scoped_sources.get(k,'src/redesign-r3/terms.json' if k in new_terms else 'src/terms/'+k+'.json')} for k,v in terms.items()},'asset_index':str((R/'assets'/f'chapter{chapter}.md').relative_to(ROOT)),'review_instruction':'独立セッションで全文を読む。章の資料・読解・非退行・辞典・図・演習・依存の実質を評価。著者の合格宣言を根拠にしない。各節の具体的な根拠と重大/軽微欠陥を記録。候補の詳細と辞典全文は原典を必要時に開く。未確認を合格にしない。機械合格と人間試読は別。'}
    dump(W/f'chapter{chapter}-packet.json',data);print('Review packet bytes:',(W/f'chapter{chapter}-packet.json').stat().st_size);return data

def validate_review(p,review):
    """Validate scope/version/anchors, not the truth or independence of reviewer claims."""
    ids=chapter_ids(p,str(review['chapter'])); rows=review['lessons']; assert review.get('session_ref') and review.get('role')=='independent_ai', 'independent session reference required'
    assert len(rows)==len(ids) and set(rows)==set(ids),'missing/extra review rows'
    for id in ids:
        row=rows[id];x=p.packet(id)
        assert x['lesson'] and row['fingerprint']==fingerprint(p,id),(id,'stale or missing lesson')
        assert row['verdict'] in ('pass','fail','blocked')
        assert set(row['checks'])=={'readability','accuracy','legacy','assessment','terms_and_figures'},(id,'missing review category')
        hay=html.unescape(re.sub(r'<[^>]+>','',x['lesson']['body']))+'\n'+json.dumps(x['lesson'],ensure_ascii=False)
        for v in row['checks'].values():
            assert v['status'] in ('pass','fail','blocked') and v['evidence'].strip()
            assert v['anchor'] and v['anchor'] in hay,(id,'anchor not in manuscript')
        if row['verdict']=='pass':assert all(v['status']=='pass' for v in row['checks'].values()) and not row['defects'],(id,'unresolved review')
        else:assert row['defects'],(id,'missing defect')
    return review

def check_integrated_approval(p,rec=None):
    """Validate the current integrated six-chapter gate against actual fingerprints."""
    if rec is None:rec=load(R/'reviews'/'assessment-f25-f27-final-independent.json')
    assert rec['role']=='independent_ai' and rec['session_ref'] and rec['approval']=='approved_all_six' and rec['verdict']=='pass'
    assert rec['ci']['conclusion']=='success' and rec['ci']['all_steps_success']
    ids=[id for ch in range(1,7) for id in chapter_ids(p,str(ch))]
    assert len(ids)==42 and rec['fingerprints']=={id:fingerprint(p,id) for id in ids},'integrated gate stale'
    assert [c['chapter'] for c in rec['chapters']]==list(range(1,7))
    for ch in rec['chapters']:
        assert ch['gate']=='approved' and ch['verdict']=='pass'
        assert [x['id'] for x in ch['lessons']]==chapter_ids(p,str(ch['chapter']))
        assert all(x['verdict']=='pass' and not x['defects'] and x['fingerprint']==rec['fingerprints'][x['id']] for x in ch['lessons'])
    return rec


def check_chapter111213141516_corrections(p, historical_ref=None):
    """Check exact manuscript deltas against the reviewed candidate."""
    import subprocess
    ledger=load(R/'reviews'/'chapter111213141516-corrections.json')
    base=ledger['baseline']
    assert base=='93137a7fa3f69febc6fbeb239cb6ce3dc9e238a3'
    rows={x['id']:x for x in ledger['changes']}
    assert len(rows)==len(ledger['changes'])
    qkeys={'question','options','correct','feedback','revision','assessment','assessment_cases','question_code','required','requirement_reason','practice_cases'}
    pick=lambda q:{k:v for k,v in q.items() if k in qkeys}
    old=lambda path:json.loads(subprocess.check_output(['git','show',base+':'+path],cwd=ROOT,text=True))
    current_at=lambda rel:json.loads(subprocess.check_output(['git','show',historical_ref+':'+rel],cwd=ROOT,text=True)) if historical_ref else load(ROOT/rel)
    changed=set()
    for ch in range(13,17):
        rel=f'src/redesign-r3/chapter{ch}.json'
        orig=old(rel)
        current=current_at(rel)
        assert [l['stable_id'] for l in orig]==[l['stable_id'] for l in current]
        for a,b in zip(orig,current):
            ident=a['stable_id']
            fields={k for k in set(a)|set(b) if a.get(k)!=b.get(k)}
            if not fields:
                assert ident not in rows
                continue
            changed.add(ident)
            assert ident in rows and fields==set(rows[ident]['fields']),(ident,fields)
            aq=[a]+a['extra_questions']; bq=[b]+b['extra_questions']
            assert len(aq)==len(bq)
            qdelta=[{'index':i,'before':pick(x),'after':pick(y)} for i,(x,y) in enumerate(zip(aq,bq)) if pick(x)!=pick(y)]
            assert qdelta==rows[ident]['questions'],ident
            for delta in qdelta:
                assert delta['before'].get('assessment')==delta['after'].get('assessment'),ident
                assert delta['after'].get('revision') and delta['before'].get('revision')!=delta['after']['revision'],ident
        rel=f'src/redesign-r3/terms-chapter{ch}.json'
        a=old(rel); b=current_at(rel)
        keys={k for k in set(a)|set(b) if a.get(k)!=b.get(k)}
        assert keys==set(next(x['keys'] for x in ledger['dictionary_changes'] if x['chapter']==ch))
    assert changed==set(rows)
    for ch in (11,12):
        for name in (f'chapter{ch}.json',f'terms-chapter{ch}.json'):
            rel='src/redesign-r3/'+name
            assert old(rel)==current_at(rel),rel
    print("R7 aggregate correction ledger checked:",len(changed),"directly changed sections")


def check_chapter11121314151617181920_corrections(p):
    """Exact current deltas against the preliminary reviewed manuscript; no approval inferred."""
    import subprocess
    ledger=load(R/'reviews'/'chapter11121314151617181920-corrections.json')
    assert ledger['baseline']=='19bb0376751048b868219ee942965c4a45da6922'
    rows={x['id']:x for x in ledger['changes']}
    assert len(rows)==len(ledger['changes'])
    qkeys={'question','options','correct','feedback','revision','assessment','assessment_cases','question_code','required','requirement_reason','practice_cases'}
    pick=lambda q:{k:v for k,v in q.items() if k in qkeys}
    old=lambda rel:json.loads(subprocess.check_output(['git','show',ledger['baseline']+':'+rel],cwd=ROOT,text=True))
    changed=set()
    for ch in range(11,21):
        rel=f'src/redesign-r3/chapter{ch}.json'
        a,b=old(rel),load(ROOT/rel)
        assert [x['stable_id'] for x in a]==[x['stable_id'] for x in b]
        for x,y in zip(a,b):
            ident=x['stable_id']
            delta={k:{'before':x.get(k),'after':y.get(k)} for k in set(x)|set(y) if x.get(k)!=y.get(k)}
            if not delta:
                assert ident not in rows
                continue
            changed.add(ident)
            row=rows[ident]
            assert set(delta)==set(row['fields']) and delta==row['field_values'],ident
            aq=[x]+x['extra_questions']; bq=[y]+y['extra_questions']
            assert len(aq)==len(bq)
            qdelta=[{'index':i,'before':pick(u),'after':pick(v)} for i,(u,v) in enumerate(zip(aq,bq)) if pick(u)!=pick(v)]
            assert qdelta==row['questions'],ident
            for d in qdelta:
                assert d['before'].get('assessment')==d['after'].get('assessment')
                assert d['after'].get('revision') and d['after']['revision']!=d['before'].get('revision')
        rel=f'src/redesign-r3/terms-chapter{ch}.json'
        a,b=old(rel),load(ROOT/rel)
        delta={k:{'before':a.get(k),'after':b.get(k)} for k in set(a)|set(b) if a.get(k)!=b.get(k)}
        row=next((r for r in ledger['dictionary_changes'] if r['chapter']==ch),{'keys':[],'values':{}})
        assert set(delta)==set(row['keys']) and delta==row['values'],ch
    assert changed==set(rows)
    print('R7 preliminary correction ledger checked:',len(changed),'directly changed sections')

def check_chapter21222324_corrections(p):
    """Verify exact correction ledger, including unchanged locally passed manuscripts."""
    import subprocess
    ledger=load(R/'reviews'/'chapter21222324-corrections.json')
    assert ledger['baseline']=='0aa0ef32a780bf42d2146306ea6992ed20186265'
    rows={x['id']:x for x in ledger['changes']}
    assert len(rows)==len(ledger['changes'])
    assert set(rows).isdisjoint(ledger['previous_local_pass'])
    qkeys={'question','options','correct','feedback','revision','assessment','assessment_cases','question_code','required','requirement_reason','practice_cases'}
    pick=lambda q:{k:v for k,v in q.items() if k in qkeys}
    old=lambda rel:json.loads(subprocess.check_output(['git','show',ledger['baseline']+':'+rel],cwd=ROOT,text=True))
    changed=set()
    for ch in range(21,25):
        rel=f'src/redesign-r3/chapter{ch}.json'
        a,b=old(rel),load(ROOT/rel)
        assert [x['stable_id'] for x in a]==[x['stable_id'] for x in b]
        for x,y in zip(a,b):
            ident=x['stable_id']
            delta={k:{'before':x.get(k),'after':y.get(k)} for k in set(x)|set(y) if x.get(k)!=y.get(k)}
            if not delta:
                assert ident not in rows
                continue
            changed.add(ident)
            row=rows[ident]
            assert set(delta)==set(row['fields']) and delta==row['field_values'],ident
            aq=[x]+x['extra_questions']; bq=[y]+y['extra_questions']
            assert len(aq)==len(bq)
            qdelta=[{'index':i,'before':pick(u),'after':pick(v)} for i,(u,v) in enumerate(zip(aq,bq)) if pick(u)!=pick(v)]
            assert qdelta==row['questions'],ident
            for d in qdelta:
                assert d['before'].get('assessment')==d['after'].get('assessment')
                assert d['after'].get('revision') and d['after']['revision']!=d['before'].get('revision')
        rel=f'src/redesign-r3/terms-chapter{ch}.json'
        a,b=old(rel),load(ROOT/rel)
        delta={k:{'before':a.get(k),'after':b.get(k)} for k in set(a)|set(b) if a.get(k)!=b.get(k)}
        row=next((r for r in ledger['dictionary_changes'] if r['chapter']==ch),{'keys':[],'values':{}})
        assert set(delta)==set(row['keys']) and delta==row['values'],ch
    assert changed==set(rows)
    print('R7 chapter21–24 correction ledger checked:',len(changed),'directly changed sections')

def check_chapter25262728_corrections(p):
    """Verify exact correction ledger, including unchanged locally passed manuscripts."""
    import subprocess
    ledger=load(R/'reviews'/'chapter25262728-corrections.json')
    assert ledger['baseline']=='01bfdc5ba9802b061f03a9018a0f6a3ab06591c5'
    rows={x['id']:x for x in ledger['changes']}
    assert len(rows)==len(ledger['changes'])
    assert set(rows).isdisjoint(ledger['previous_local_pass'])
    qkeys={'question','options','correct','feedback','revision','assessment','assessment_cases','question_code','required','requirement_reason','practice_cases'}
    pick=lambda q:{k:v for k,v in q.items() if k in qkeys}
    old=lambda rel:json.loads(subprocess.check_output(['git','show',ledger['baseline']+':'+rel],cwd=ROOT,text=True))
    changed=set()
    for ch in range(25,29):
        rel=f'src/redesign-r3/chapter{ch}.json'
        a,b=old(rel),load(ROOT/rel)
        assert [x['stable_id'] for x in a]==[x['stable_id'] for x in b]
        for x,y in zip(a,b):
            ident=x['stable_id']
            delta={k:{'before':x.get(k),'after':y.get(k)} for k in set(x)|set(y) if x.get(k)!=y.get(k)}
            if not delta:
                assert ident not in rows
                continue
            changed.add(ident)
            row=rows[ident]
            assert set(delta)==set(row['fields']) and delta==row['field_values'],ident
            aq=[x]+x['extra_questions']; bq=[y]+y['extra_questions']
            assert len(aq)==len(bq)
            qdelta=[{'index':i,'before':pick(u),'after':pick(v)} for i,(u,v) in enumerate(zip(aq,bq)) if pick(u)!=pick(v)]
            assert qdelta==row['questions'],ident
            for d in qdelta:
                assert d['before'].get('assessment')==d['after'].get('assessment')
                assert d['after'].get('revision') and d['after']['revision']!=d['before'].get('revision')
        rel=f'src/redesign-r3/terms-chapter{ch}.json'
        a,b=old(rel),load(ROOT/rel)
        delta={k:{'before':a.get(k),'after':b.get(k)} for k in set(a)|set(b) if a.get(k)!=b.get(k)}
        row=next((r for r in ledger['dictionary_changes'] if r['chapter']==ch),{'keys':[],'values':{}})
        assert set(delta)==set(row['keys']) and delta==row['values'],ch
    assert changed==set(rows)
    print('R7 chapter25–28 correction ledger checked:',len(changed),'directly changed sections')

def check_pair_approval(p,chapters,evidence_name):
    """Validate the current pair against its actual CI and independent review evidence."""
    evidence=load(R/'reviews'/evidence_name)
    ci=evidence['ci']
    assert ci['status']=='completed' and ci['conclusion']=='success'
    assert ci['steps'] and all(step['conclusion']=='success' for step in ci['steps'])
    assert evidence['verification']['approved_mismatch']==[]
    ids=[id for chapter in chapters for id in chapter_ids(p,chapter)]
    assert evidence['fingerprints']=={id:fingerprint(p,id) for id in ids}
    for chapter in chapters:
        review=validate_review(p,load(R/'reviews'/f'chapter{chapter}-independent.json'))
        assert review['verdict']=='pass' and not review['defects']
        assert all(row['verdict']=='pass' for row in review['lessons'].values())
        assert review['mechanical_run']==ci['run_id'] and review['manuscript_commit']==evidence['candidate_commit']
    return evidence

def status(p,write=True):
    path=R/'reviews'/'pilot-status.json'; saved=load(path) if path.exists() else {}; rows=[]; independent={}
    for f in (R/'reviews').glob('chapter*-independent.json'):
        try:
            rec=validate_review(p,load(f));independent.update({k:v['verdict'] for k,v in rec['lessons'].items()})
        except (AssertionError,KeyError,ValueError,TypeError):continue
    integrated_path=R/'reviews'/'assessment-f25-f27-final-independent.json'
    integrated=None
    if integrated_path.exists():
        for id in [id for ch in range(1,7) for id in chapter_ids(p,str(ch))]:independent.pop(id,None)
        try:
            integrated=check_integrated_approval(p);independent.update({id:'pass' for id in integrated['fingerprints']})
        except (AssertionError,KeyError,ValueError,TypeError):pass
    for i in p.ids:
        implemented= i in p.current or i.startswith('math-')
        cur=fingerprint(p,i) if implemented else None
        s=saved.get('lessons',{}).get(i,{})
        fresh=cur is not None and s.get('fingerprint')==cur
        rows.append({'id':i,'implemented':implemented,'fingerprint':cur,'author':'reviewed' if fresh and s.get('author')=='reviewed' else 'pending','independent_ai':{'pass':'passed','fail':'failed','blocked':'blocked'}.get(independent.get(i),'pending'),'mechanical':s.get('mechanical','pending') if fresh else 'pending','human_trial':s.get('human_trial','not_run') if fresh else 'not_run'})
    data={'workflow':'R7-pilot','planned_python':len(p.order),'implemented_python':len(p.current),'math':len(p.ids)-len(p.order),'independent_approved':sum(r['independent_ai']=='passed' for r in rows),'human_tested':sum(r['human_trial']=='passed' for r in rows),'next':'第1章の統合独立教育審査（未実施なら保留）。CIの結果と差戻しを確認後、修正・再審査。','rows':rows}
    if (R/'reviews'/'chapter1-gate.json').exists():
        try:
            check_chapter1_gate(p)
            data['chapter_gates']={'1':{'status':'approved','evidence':'docs/education/r7/reviews/chapter1-gate.json'}}
        except (AssertionError,KeyError,ValueError,TypeError):
            data['chapter_gates']={'1':{'status':'pending','reason':'stored gate does not match current version'}}
    if (R/'reviews'/'chapter2-gate.json').exists():
        try:
            check_chapter2_gate(p)
            data.setdefault('chapter_gates',{})['2']={'status':'approved','evidence':'docs/education/r7/reviews/chapter2-gate.json'}
        except (AssertionError,KeyError,ValueError,TypeError):
            data.setdefault('chapter_gates',{})['2']={'status':'pending','reason':'stored gate does not match current version'}
    for chapter in ('3','4'):
        if (R/'reviews'/f'chapter{chapter}-gate.json').exists():
            try:
                check_chapter34_gate(p,chapter)
                data.setdefault('chapter_gates',{})[chapter]={'status':'approved','evidence':f'docs/education/r7/reviews/chapter{chapter}-gate.json'}
            except (AssertionError,KeyError,ValueError,TypeError):
                data.setdefault('chapter_gates',{})[chapter]={'status':'pending','reason':'stored gate does not match current version'}
    previous=load(R/'PROGRESS.json') if (R/'PROGRESS.json').exists() else {}
    if integrated_path.exists():
        if 'prior_chapter_gates' in previous:data['prior_chapter_gates']=previous['prior_chapter_gates']
        if 'assessment_review' in previous:data['assessment_review']=dict(previous['assessment_review'])
        for ch in range(1,7):
            data.setdefault('chapter_gates',{})[str(ch)]=({'status':'approved','evidence':str(integrated_path.relative_to(ROOT)),'candidate_commit':integrated['candidate_commit'],'ci_run':integrated['ci']['run']} if integrated else {'status':'pending','reason':'integrated approval is stale or invalid','evidence':str(integrated_path.relative_to(ROOT))})
        if not integrated and 'assessment_review' in data:
            data['assessment_review'].update(status='stale',approval='withheld')
        elif integrated:
            data['assessment_review']=dict(previous.get('assessment_review',{}),status='approved',approval='approved_all_six',review=str(integrated_path.relative_to(ROOT)))
        for pair,evidence_name,review_key in ((('7','8'),'chapter78-evidence.json','chapter78_review'),(('9','10'),'chapter910-evidence.json','chapter910_review'),(('11','12'),'chapter1112-evidence.json','chapter1112_review')):
            if review_key in previous:data[review_key]=previous[review_key]
            for ch in pair:
                if all(id in p.current for id in chapter_ids(p,ch)):
                    gate={'status':'pending','reason':'independent chapter gate not yet certified'}
                    try:
                        evidence=check_pair_approval(p,pair,evidence_name)
                        gate={'status':'approved','evidence':f'docs/education/r7/reviews/chapter{ch}-independent.json','candidate_commit':evidence['candidate_commit'],'ci_run':evidence['ci']['run_id']}
                    except (AssertionError,KeyError,ValueError,TypeError,FileNotFoundError):pass
                    data.setdefault('chapter_gates',{})[ch]=gate
        # A batch gate is certified only by matching current independent records
        # and mechanical evidence. Local passes alone never promote a chapter.
        for path in sorted((R/'reviews').glob('chapter*-evidence.json')):
            e=load(path)
            if not isinstance(e.get('batch'),dict) or 'new_chapters' not in e['batch']:continue
            chapters=tuple(map(str,e['scope']['chapters']))
            try:
                from r7_batch import scope
                scope(e['scope']['chapters'],e['batch'])
                assert all(data['chapter_gates'].get(str(ch),{}).get('status')=='approved' for ch in range(1,int(chapters[0])))
                assert e['status']=='approved'
                cert=check_pair_approval(p,chapters,path.name)
                for ch in chapters:
                    data['chapter_gates'][ch]={'status':'approved','evidence':str(path.relative_to(ROOT)),'candidate_commit':cert['candidate_commit'],'ci_run':cert['ci']['run_id']}
            except (AssertionError,KeyError,ValueError,TypeError,FileNotFoundError):
                for ch in chapters:
                    data['chapter_gates'].setdefault(ch,{'status':'pending','reason':'aggregate independent gate pending'})
        data['next']=previous.get('next',data['next']) if integrated else '統合承認の版不一致を解決する。'
    if write:dump(R/'PROGRESS.json',data);print({k:v for k,v in data.items() if k!='rows'})
    return data

def check_assessment(lessons, expected_assessment_ids=None):
    """Check placement, choice distribution, and exact-code non-reuse. Not a learning-effect test."""
    from collections import Counter
    questions=[q for l in lessons for q in [l]+l['extra_questions']]
    for q in questions: question_signature(q)
    counts=Counter(q['correct'] for q in questions if len(q['options'])>=3)
    assert min(counts.get(i,0) for i in range(3))>=len(questions)//5,counts
    assert max(counts.values())<=len(questions)*0.45,counts
    groups=[l for l in lessons if l.get('practice_count')]
    if expected_assessment_ids is None:
        assert groups==[lessons[-1]],'unexpected assessment placement'
    else:
        assert [l['stable_id'] for l in groups]==expected_assessment_ids,'assessment scope differs from curriculum'
    fresh=[]
    for section in groups:
        n=section['practice_count']; assert n>=1
        practice=([section]+section['extra_questions'])[:n]
        block=([section]+section['extra_questions'])[n:]
        assert all(not q.get('assessment') for q in practice)
        assert len(block)>=8 and all(q.get('assessment') for q in block)
        assert len(set(q['correct'] for q in block))>=3
        check_choice_cues(block)
        fresh.extend(block)
    assert len({q['assessment'] for q in fresh})==len(fresh)
    assert fresh==[q for q in questions if q.get('assessment')],'assessment outside declared section'
    normalize=lambda s:re.sub(r'\s+','',html.unescape(s))
    prior=normalize('\n'.join(l['body']+'\n'+'\n'.join(x['code'] for x in l['examples']) for l in lessons))
    prior+=normalize('\n'.join(q['question']+'\n'+'\n'.join(q['options'])+'\n'+'\n'.join(q['feedback']) for q in questions if not q.get('assessment')))
    seen=set()
    for q in fresh:
        codes={normalize(case['code']) for case in q.get('assessment_cases',[])}
        for code in codes:
            assert code not in prior and code not in seen,(q['assessment'],code,'reused code')
        seen.update(codes)
    check_choice_cues(questions);check_choice_cues(fresh)
    return dict(Counter(q['correct'] for q in questions)),len(fresh)

def pilot(p):
    ids=chapter_ids(p,'1');before=load(R/'baselines/chapter1-r63.json');after=[p.current[i][1] for i in ids];round2=load(R/'baselines/chapter1-round2.json');verify_legacy_examples(before,round2,load(R/'reviews/chapter1-question-repairs.json')['repairs'],allow_reorder=True);verify_assessment_revision(round2,after,load(R/'reviews/chapter1-assessment-revision.json')['changes'])
    distribution,assessment_count=check_assessment(after)
    decisions=load(R/'reviews/term-decisions.json');errs=[]
    for i in ids:
        x=p.packet(i);es=check_cards(x,decisions[i]);errs.extend([{'id':i,'issue':e} for e in es])
    report={'chapter':1,'fingerprints':{i:fingerprint(p,i) for i in ids},'examples_preserved':sum(len(x['examples']) for x in before),'questions_preserved':sum(1+len(x['extra_questions']) for x in before),'examples_total':sum(len(x['examples']) for x in after),'questions_total':sum(1+len(x['extra_questions']) for x in after),'answer_positions':distribution,'choice_cues':choice_cue_audit([q for l in after for q in [l]+l['extra_questions']]),'initial_choice_cues':choice_cue_audit([q for l in after for q in l['extra_questions'] if q.get('assessment')]),'unseen_assessment_count':assessment_count,'cards':sum(len(x['terms']) for x in after),'candidate_decisions':sum(len(x) for x in decisions.values()),'errors':errs,'scope':'structural and pilot nondeletion only; not education approval'}
    dump(W/'pilot-structure.json',report);print(report);assert not errs,errs

def check_chapter2_gate(p):
    gate=load(R/'reviews'/'chapter2-gate.json')
    review=validate_review(p,load(R/'reviews'/'chapter2-independent.json'))
    assert gate['gate']=='approved' and gate['mechanical']['conclusion']=='success' and gate['mechanical']['all_steps_success']
    assert all(row['verdict']=='pass' for row in review['lessons'].values())
    assert gate['fingerprints']=={id:fingerprint(p,id) for id in chapter_ids(p,'2')},'chapter 2 gate stale'
    return gate

def check_chapter34_gate(p,chapter):
    gate=load(R/'reviews'/f'chapter{chapter}-gate.json')
    review=validate_review(p,load(R/'reviews'/f'chapter{chapter}-independent.json'))
    assert gate['gate']=='approved' and gate['mechanical']['conclusion']=='success' and gate['mechanical']['all_steps_success']
    assert all(row['verdict']=='pass' for row in review['lessons'].values())
    assert gate['fingerprints']=={id:fingerprint(p,id) for id in chapter_ids(p,chapter)},'prior gate stale'
    return gate

def check_chapter1_gate(p):
    gate=load(R/'reviews'/'chapter1-gate.json')
    review=validate_review(p,load(R/'reviews'/'chapter1-independent.json'))
    assert gate['gate']=='approved' and gate['mechanical']['conclusion']=='success'
    assert all(row['verdict']=='pass' for row in review['lessons'].values())
    assert gate['fingerprints']=={id:fingerprint(p,id) for id in chapter_ids(p,'1')},'chapter 1 gate stale'
    return gate

def chapter2_batch(p):
    """Batch A non-regression, question-cue audit and candidates for human/AI decisions."""
    check_chapter1_gate(p)
    ids=chapter_ids(p,'2')
    old=load(R/'baselines/chapter2-r63.json')
    current=[p.current[i][1] for i in ids]
    reviewed=load(R/'baselines/chapter2-round1.json')
    for i in (0,1,3,4):
        assert reviewed[i]==current[i], ('unaffected approved lesson changed', ids[i])
    assert old[6]['examples']==current[6]['examples'][:len(old[6]['examples'])], 'chapter-end examples changed'
    for a,b in zip(old[:3],current[:3]):
        assert a['stable_id']==b['stable_id'] and a['examples']==b['examples'][:len(a['examples'])]
        assert [q['question'] for q in [a]+a['extra_questions']]==[q['question'] for q in ([b]+b['extra_questions'])[:1+len(a['extra_questions'])]]
    questions=[q for l in current[:3] for q in [l]+l['extra_questions']]
    for q in questions:question_signature(q)
    cues=check_choice_cues(questions)
    assert max(cues['positions'].values())<=len(questions)*0.5,cues
    candidates={}; resolved={}; pending=[]
    authored=load(R/'reviews/chapter2-batch-a-term-decisions.json')
    for id in ids[:3]:
        x=p.packet(id)
        assert not x['links']['structural_errors'],(id,x['links']['structural_errors'])
        candidates[id]={k:{'first':hs[0],'marked':next((h for h in hs if h['linked']),None),'count':len(hs)} for k,hs in x['links']['groups'].items()}
        resolved[id]={}
        for k,d in authored[id].items():
            if k not in candidates[id]:
                pending.append({'id':id,'stale_decision':k});continue
            d=dict(d);m=candidates[id][k]['marked']
            if d['status']=='linked':
                if not m or m['surface']!=d.pop('surface'):
                    pending.append({'id':id,'marker_mismatch':k});continue
                d['occurrence']=m['id']
            resolved[id][k]=d
        pending.extend({'id':id,'issue':err} for err in check_cards(x,resolved[id]))
    report={'chapter':2,'batch':'A','fingerprints':{id:fingerprint(p,id) for id in ids[:3]},'choice_cues':cues,'candidate_groups':candidates,'resolved_term_decisions':resolved,'term_errors':pending,'scope':'mechanical coverage and author candidate decisions only; not independent approval'}
    dump(W/'chapter2-batch-a.json',report)
    print('CHAPTER2_BATCH_A',json.dumps(report,ensure_ascii=False))
    pending_a=pending[:]
    for a,b in zip(old[3:6],current[3:6]):
        assert a['stable_id']==b['stable_id'] and a['examples']==b['examples'][:len(a['examples'])]
        assert [q['question'] for q in [a]+a['extra_questions']]==[q['question'] for q in ([b]+b['extra_questions'])[:1+len(a['extra_questions'])]]
    questions=[q for l in current[3:6] for q in [l]+l['extra_questions']]
    for q in questions:question_signature(q)
    cues=check_choice_cues(questions)
    assert max(cues['positions'].values())<=len(questions)*0.5,cues
    for a,b in zip(old,current):
        assert a['stable_id']==b['stable_id']
        assert a['examples']==b['examples'][:len(a['examples'])]
        assert [q['question'] for q in [a]+a['extra_questions']]==[q['question'] for q in ([b]+b['extra_questions'])[:1+len(a['extra_questions'])]]
    for a,b in zip(reviewed,current):
        assert a['examples']==b['examples'][:len(a['examples'])], ('reviewed examples changed',a['stable_id'])
        before=[a]+a['extra_questions']; after=[b]+b['extra_questions']
        for i,(q,r) in enumerate(zip(before,after)):
            if q.get('assessment')=='type-purpose':
                assert q['feedback'][2]=='掛け算では合計個数78となってしまいます。'
                q={**q,'feedback':q['feedback'][:2]+['掛け算の結果は78で、求める合計19とは一致しません。']}
            assert question_signature(q)==question_signature(r), ('reviewed question changed',a['stable_id'],i)
            for key in ('revision','assessment','assessment_cases','practice_cases'):
                assert q.get(key)==r.get(key), (a['stable_id'],i,key)
    check_assessment(current)
    authored=load(R/'reviews/chapter2-bc-term-decisions.json')
    groups={}; resolved={}; pending=[]
    for id in ids[3:]:
        x=p.packet(id)
        groups[id]={k:{'first':hs[0],'marked':next((h for h in hs if h['linked']),None),'count':len(hs)} for k,hs in x['links']['groups'].items()}
        resolved[id]={}
        for k,d in authored[id].items():
            if k not in groups[id]:
                pending.append({'id':id,'stale_decision':k});continue
            d=dict(d);m=groups[id][k]['marked']
            if d['status']=='linked':
                if not m or m['surface']!=d.pop('surface'):
                    pending.append({'id':id,'marker_mismatch':k});continue
                d['occurrence']=m['id']
            resolved[id][k]=d
        pending.extend({'id':id,'issue':err} for err in check_cards(x,resolved[id]))
    report={'chapter':2,'batch':'BC','fingerprints':{id:fingerprint(p,id) for id in ids},'choice_cues':check_choice_cues([q for l in current for q in [l]+l['extra_questions']]),'initial_cues':check_choice_cues([q for q in current[-1]['extra_questions'] if q.get('assessment')]),'candidate_groups':groups,'resolved_term_decisions':resolved,'term_errors':pending}
    dump(W/'chapter2-bc.json',report)
    print('CHAPTER2_BC',json.dumps(report,ensure_ascii=False))
    assert not pending_a and not pending,pending_a+pending

def chapter34(p):
    import subprocess
    check_chapter1_gate(p);check_chapter2_gate(p)
    reports=[]
    authored=load(R/'reviews'/'chapter34-term-decisions.json')
    repair=load(R/'reviews'/'chapter34-repair-round1.json')
    for chapter in ('3','4'):
        ids=chapter_ids(p,chapter);lessons=[p.current[id][1] for id in ids]
        before=load(R/'baselines'/f'chapter{chapter}-r7-start.json')
        verify_legacy_examples(before,lessons,allow_reorder=True)
        reviewed=load(R/'baselines'/f'chapter{chapter}-round1.json')
        verify_legacy_examples(reviewed,lessons,allow_reorder=True)
        for l in lessons:
            if l['stable_id'] not in repair['changed_lessons']:
                assert l==next(x for x in reviewed if x['stable_id']==l['stable_id']),'unchanged lesson modified'
        for l in lessons:
            for q in [l]+l['extra_questions']:
                for case in q.get('assessment_cases',[])+q.get('practice_cases',[]):
                    run=subprocess.run([sys.executable,'-c',case['code']],capture_output=True,text=True,timeout=10)
                    assert run.stdout==case['stdout'],(l['stable_id'],case,run.stdout)
                    assert (run.returncode!=0 and case['error'] in run.stderr) if case.get('error') else run.returncode==0,(case,run.stderr)
        groups={};errors=[]
        for id in ids:
            x=p.packet(id);errors.extend({'id':id,'issue':e} for e in x['links']['structural_errors'])
            groups[id]={k:{'first':hs[0],'marked':next((h for h in hs if h['linked']),None),'count':len(hs),'excerpt':x['links']['blocks'][hs[0]['block']]['text'][max(0,hs[0]['start']-15):hs[0]['end']+15]} for k,hs in x['links']['groups'].items()}
        term_errors=[]
        for id in ids:
            x=p.packet(id); decisions={}
            for k,hs in x['links']['groups'].items():
                if k not in authored[id]:
                    term_errors.append({'id':id,'unclassified':k,'first':hs[0]});continue
                d=dict(authored[id][k]);m=next((h for h in hs if h['linked']),None)
                if d['status']=='linked':
                    if not m or m['surface']!=d.pop('surface'):
                        term_errors.append({'id':id,'marker_mismatch':k});continue
                    d['occurrence']=m['id']
                decisions[k]=d
            for k in sorted(set(authored[id])-set(x['links']['groups'])):
                term_errors.append({'id':id,'stale_decision':k})
            term_errors.extend({'id':id,'issue':e} for e in check_cards(x,decisions))
        report={'chapter':chapter,'fingerprints':{id:fingerprint(p,id) for id in ids},'candidate_groups':groups,'structural_errors':errors,'choice_cues':choice_cue_audit([q for l in lessons for q in [l]+l['extra_questions']]),'initial_cues':choice_cue_audit([q for q in lessons[-1]['extra_questions'] if q.get('assessment')]),'examples':sum(len(l['examples']) for l in lessons),'term_errors':term_errors,'author_semantic_term_review':'recorded; not independent approval'}
        dump(W/f'chapter{chapter}-r7.json',report);print('CHAPTER'+chapter+'_R7',json.dumps(report,ensure_ascii=False));reports.append(report)
        check_assessment(lessons)
    assert not any(x['structural_errors'] or x['term_errors'] for x in reports),[(x['structural_errors'],x['term_errors']) for x in reports]

def chapter56(p):
    import subprocess
    check_chapter1_gate(p);check_chapter2_gate(p)
    for chapter in ('3','4'):check_chapter34_gate(p,chapter)
    authored=load(R/'reviews'/'chapter56-term-decisions.json');reports=[]
    for chapter in ('5','6'):
        ids=chapter_ids(p,chapter);lessons=[p.current[id][1] for id in ids]
        errors=[];groups={}
        for l in lessons:
            id=l['stable_id'];x=p.packet(id);decisions={}
            groups[id]={k:{'first':hs[0],'marked':next((h for h in hs if h['linked']),None),'count':len(hs),'excerpt':x['links']['blocks'][hs[0]['block']]['text'][max(0,hs[0]['start']-18):hs[0]['end']+18]} for k,hs in x['links']['groups'].items()}
            for k,hs in x['links']['groups'].items():
                if k not in authored[id]:continue
                d=dict(authored[id][k]);m=next((h for h in hs if h['linked']),None)
                if d['status']=='linked':
                    if not m or m['surface']!=d.pop('surface'):
                        errors.append({'id':id,'marker_mismatch':k});continue
                    d['occurrence']=m['id']
                decisions[k]=d
            for k in sorted(set(authored[id])-set(x['links']['groups'])):errors.append({'id':id,'stale_decision':k})
            errors.extend({'id':id,'issue':e} for e in check_cards(x,decisions))
            cases=[c for q in [l]+l['extra_questions'] for c in q.get('assessment_cases',[])+q.get('practice_cases',[])]
            cases+=l.get('r7_model',{}).get('rows',[])
            for case in cases:
                run=subprocess.run([sys.executable,'-c',case['code']],capture_output=True,text=True,timeout=10)
                assert run.stdout==case['stdout'],(id,case,run.stdout)
                assert (run.returncode!=0 and case['error']+':' in run.stderr) if case.get('error') else run.returncode==0,(id,case,run.stderr)
        report={'chapter':chapter,'fingerprints':{id:fingerprint(p,id) for id in ids},'candidate_groups':groups,'term_errors':errors,'choice_cues':choice_cue_audit([q for l in lessons for q in [l]+l['extra_questions']]),'initial_cues':choice_cue_audit([q for q in lessons[-1]['extra_questions'] if q.get('assessment')]),'examples':sum(len(l['examples']) for l in lessons),'model_cases':sum(len(l.get('r7_model',{}).get('rows',[])) for l in lessons)}
        dump(W/f'chapter{chapter}-r7.json',report);print('CHAPTER'+chapter+'_R7',json.dumps(report,ensure_ascii=False));reports.append(report)
        check_assessment(lessons)
    assert not any(x['term_errors'] for x in reports),[(x['chapter'],x['term_errors']) for x in reports]


# F25-F27: exact historical baseline preservation plus current all-item checks.
ASSESSMENT_BASELINE='5363f89eb489aed3ef8f09d49fa7073736a11e43'
def historical_lessons(chapter):
    import subprocess
    return json.loads(subprocess.check_output(['git','show',ASSESSMENT_BASELINE+':src/redesign-r3/chapter'+str(chapter)+'.json'],cwd=ROOT,text=True))
def validate_assessment_delta(before,after,ledger):
    import copy
    expected=copy.deepcopy(before)
    fields={'question','options','feedback','question_code','required','requirement_reason'}
    by={x['stable_id']:x for x in expected}
    seen=set()
    for row in ledger:
        if row['lesson'] not in by:continue
        l=by[row['lesson']];i=row['index'];key=(row['lesson'],i)
        assert key not in seen and 0<=i<=len(l['extra_questions']),key
        seen.add(key)
        q=l if i==0 else l['extra_questions'][i-1]
        assert set(row['after'])<=fields,key
        assert len(q['options'])==len(row['after']['options']),key
        q.update(row['after'])
        question_signature(q)
        assert q['question'].strip() and all(x.strip() for x in q['options']+q['feedback']),key
        assert isinstance(q['required'],bool) and q['requirement_reason'].strip(),key
        for code in q.get('question_code',[]):
            assert set(code)<= {'label','code'} and code['code'].strip(),key
    for l in expected:
        assert all((l['stable_id'],i) in seen for i in range(1+len(l['extra_questions']))),l['stable_id']
        l['body']=l['body'].replace('選択肢を開く前に','回答する前に')
    last=expected[-1]
    last['body']=re.sub(r'<h3>([^<]+)</h3>',lambda m:m.group(0) if m.group(1)=='復習と章末評価' else '<h3>'+m.group(1)+'（任意・飛ばしてよい）</h3>',last['body'])
    # Preserve the original refresh check against its immutable reviewed candidate.
    prior=json.loads(__import__('subprocess').check_output(['git','show','641c6486cbefe66440df4d48c2a80ec5dfa7d395:src/redesign-r3/chapter'+str(expected[0]['id'].split('-')[1].split('.')[0])+'.json'],cwd=ROOT,text=True))
    assert expected==prior,'Original refresh delta changed'
    corrections=load(R/'reviews'/'assessment-f25-f27-corrections.json')
    assert corrections['baseline']=='641c6486cbefe66440df4d48c2a80ec5dfa7d395'
    for row in corrections['rows']:
        if row['lesson'] not in by: continue
        l=by[row['lesson']]
        assert set(row['fields'])<={'body','detail','requirement_reason'}
        l.update(row['fields'])
        for fix in row['questions']:
            q=l['extra_questions'][fix['index']-1]
            assert set(fix['after'])<={'question','options','feedback','correct','question_code','required','requirement_reason','revision','assessment_cases','practice_cases'}
            if 'correct' in fix['after'] or 'assessment_cases' in fix['after']:
                assert fix['after'].get('revision') and fix['after']['revision']!=q.get('revision')
            q.update(fix['after'])
        l['extra_questions'].extend(row['appended'])
    assert expected==after,'Unrecorded change (nonassessment content or question identity)'
def assessment_refresh(p):
    import subprocess
    ledger=load(R/'reviews'/'assessment-f25-f27-ledger.json')
    assert ledger['baseline']==ASSESSMENT_BASELINE
    # Immutable comparison of all reference source files and concept data.
    for path in ['src/catalog.json','src/redesign-r3/terms.json','docs/education/curriculum-r3.json']:
        assert (ROOT/path).read_bytes()==subprocess.check_output(['git','show',ASSESSMENT_BASELINE+':'+path],cwd=ROOT),path
    corrections=load(R/'reviews'/'assessment-f25-f27-corrections.json')
    body_changes={row['lesson'] for row in corrections['rows'] if 'body' in row['fields']}
    reports=[]
    # Old machine evidence applies to unchanged content; no old approval is granted.
    for ch in range(1,7):
        old=historical_lessons(ch)
        ids=chapter_ids(p,str(ch));current=[p.current[id][1] for id in ids]
        validate_assessment_delta(old,current,ledger['rows'])
        check_assessment(current)
        prior='\n'.join(l['body']+'\n'+'\n'.join(x['code'] for x in l['examples']) for l in current)
        prior+='\n'.join(x['code'] for l in current for q in [l]+l['extra_questions'] if not q.get('assessment') for x in q.get('question_code',[]))
        normalized=lambda s:re.sub(r'\s+','',html.unescape(s))
        for l in current:
            id=l['stable_id'];x=p.packet(id)
            assert not x['links']['structural_errors'],(id,x['links']['structural_errors'])
            old_l=next(z for z in old if z['stable_id']==id)
            old_links=r6.candidates(old_l['body'],p.terms)
            shape=lambda groups:{k:[(h['surface'],h['linked']) for h in hs] for k,hs in groups.items()}
            if id not in body_changes:
                assert shape(x['links']['groups'])==shape(old_links['groups']),(id,'technical term candidates changed')
            # Changed bodies have exact delta checks above; independently review changed term candidates.
            for q in [l]+l['extra_questions']:
                if q.get('assessment'):
                    for code in q.get('question_code',[]):
                        assert normalized(code['code']) not in normalized(prior),(id,q['assessment'],'visible question code reused')
                for case in q.get('assessment_cases',[])+q.get('practice_cases',[]):
                    mode=case.get('mode','exec')
                    run=subprocess.run([sys.executable,'-c',f'exec(compile({case["code"]!r}, "<assessment>", {mode!r}))'],capture_output=True,text=True,timeout=10)
                    assert run.stdout==case['stdout'],(id,case,run.stdout)
                    assert (run.returncode!=0 and case['error'] in run.stderr) if case.get('error') else run.returncode==0,(id,case,run.stderr)
            for case in l.get('r7_model',{}).get('rows',[]):
                run=subprocess.run([sys.executable,'-c',case['code']],capture_output=True,text=True,timeout=10)
                assert run.stdout==case['stdout'],(id,case,run.stdout)
                assert (run.returncode!=0 and case['error'] in run.stderr) if case.get('error') else run.returncode==0,(id,case,run.stderr)
        qs=[q for l in current for q in [l]+l['extra_questions']]
        fresh=[q for q in qs if q.get('assessment')]
        required=[q for q in fresh if q['required']]
        assert len(required)>=6 and len(required)<len(fresh)
        reports.append({'chapter':ch,'fingerprints':{id:fingerprint(p,id) for id in ids},'questions':len(qs),'required':sum(q['required'] for q in qs),'fresh':len(fresh),'fresh_required':len(required),'choice_cues':choice_cue_audit(qs),'fresh_cues':choice_cue_audit(fresh)})
    assert len(ledger['rows'])==237
    assert sum(x['questions'] for x in reports)==corrections['questions']==239
    assert sum(x['required'] for x in reports)==corrections['required']==150
    assert all(q['requirement_reason']!='この節または章の到達目標に必要な基本理解・判断を確認する。' for ch in range(1,7) for id in chapter_ids(p,str(ch)) for l in [p.current[id][1]] for q in [l]+l['extra_questions'] if q['required'])
    dump(W/'assessment-refresh.json',reports)
    print('ASSESSMENT_REFRESH',json.dumps(reports,ensure_ascii=False))

def check_chapter78_corrections(p):
    """Check the author delta against actual manuscripts, not against verdict claims."""
    import subprocess
    ledger=load(R/'reviews'/'chapter78-corrections.json')
    fields=('question','question_code','options','correct','feedback','required','requirement_reason','practice_cases','assessment','assessment_cases','revision')
    question=lambda q:{k:q[k] for k in fields if k in q}
    for chapter in (7,8):
        path=f'src/redesign-r3/chapter{chapter}.json'
        before=json.loads(subprocess.check_output(['git','show',ledger['baseline']+':'+path],cwd=ROOT,text=True))
        after=load(ROOT/path)
        assert len(before)==len(after)
        for a,b in zip(before,after):
            assert a['id']==b['id'] and a['stable_id']==b['stable_id']
            row=next(x for x in ledger['changes'] if x['lesson']==b['stable_id'])
            assert set(row['fields'])=={k for k in set(a)|set(b) if a.get(k)!=b.get(k)},b['id']
            old=[a]+a['extra_questions']; new=[b]+b['extra_questions']
            assert len(new)>=len(old)
            actual=[]
            for i,q in enumerate(new):
                prior=question(old[i]) if i<len(old) else None
                current=question(q)
                if prior!=current:
                    actual.append({'index':i,'before':prior,'after':current})
                    if prior is not None:
                        assert prior.get('assessment')==current.get('assessment'),(b['id'],i)
                        signature=lambda z:{k:z.get(k) for k in ('question','question_code','options','correct','assessment_cases','practice_cases')}
                        if signature(prior)!=signature(current):
                            assert current.get('revision') and current.get('revision')!=prior.get('revision'),(b['id'],i,'stale revision')
            assert actual==row['questions'],b['id']
            assert a['examples']==b['examples'][:len(a['examples'])],b['id']
            assert [x['title'] for x in b['examples'][len(a['examples']):]]==row['examples_added']
    return ledger

def chapter78(p):
    import subprocess
    approved=check_integrated_approval(p)
    baseline='9182328da8e543015cde2cf85dfb421a9d755326'
    # Strong byte-level protection of all existing lesson and glossary assets.
    for path in [f'src/redesign-r3/chapter{i}.json' for i in range(1,7)]+['src/redesign-r3/terms.json','docs/education/r7/reviews/assessment-f25-f27-final-independent.json','docs/education/curriculum-r3.json']:
        assert (ROOT/path).read_bytes()==subprocess.check_output(['git','show',baseline+':'+path],cwd=ROOT),path
    if (R/'reviews'/'chapter78-corrections.json').exists():check_chapter78_corrections(p)
    reports=check_new_pair(p,('7','8'))
    assert len(p.current)>=57
    data={'approved_fingerprints':approved['fingerprints'],'reports':reports,'approved_count':42,'new_count':15}
    dump(W/'chapter78-report.json',data)
    print('CHAPTER78',json.dumps(data,ensure_ascii=False))

def check_new_pair(p,chapters):
    import subprocess
    reports=[]
    for chapter in chapters:
        ids=chapter_ids(p,chapter); lessons=[p.current[id][1] for id in ids]
        expected=[x['id'] for x in p.plan['lessons'] if x['id'] in ids and x.get('routeRole')=='assessment']
        # The historical chapters used a single terminal assessment. New chapters
        # can declare several assessments or a final optional practice.
        check_assessment(lessons, expected if int(chapter)>=17 else None)
        allq=[q for lesson in lessons for q in [lesson]+lesson['extra_questions']]
        fresh=[q for q in allq if q.get('assessment')]
        assert all(isinstance(q['required'],bool) and q['requirement_reason'].strip() and q['question'].strip() and all(x.strip() for x in q['options']+q['feedback']) for q in allq)
        for section in lessons:
            if section.get('practice_count'):
                rows=[section]+section['extra_questions']
                assert all(not q['required'] for q in rows[:section['practice_count']])
                block=rows[section['practice_count']:]
                assert 6<=sum(q['required'] for q in block)<len(block),section['id']
            if int(chapter)>=17 and any(x['id']==section['stable_id'] and x.get('routeRole')=='optional' for x in p.plan['lessons']):
                assert all(not q['required'] for q in [section]+section['extra_questions']),section['id']
        visible=lambda s:re.sub(r'\s+','',html.unescape(s))
        prior=visible('\n'.join(lesson['body']+'\n'+'\n'.join(x['code'] for x in lesson['examples']) for lesson in lessons))
        prior+=visible('\n'.join(c['code'] for q in allq if not q.get('assessment') for c in q.get('question_code',[])))
        for q in fresh:
            assert q.get('revision') and q.get('question_code'),q['assessment']
            assert all(visible(c['code']) not in prior for c in q['question_code']),q['assessment']
        cases=0
        for lesson in lessons:
            packet=p.packet(lesson['stable_id'])
            assert not packet['links']['structural_errors'],(lesson['id'],packet['links']['structural_errors'])
            assert len(lesson['terms'])==len(set(lesson['terms'])) and set(lesson['terms'])==set(lesson['term_context'])
            for q in [lesson]+lesson['extra_questions']:
                assert len(q['options'])==3
                for c in q.get('question_code',[]):assert c['code'].strip()
            rows=[c for q in [lesson]+lesson['extra_questions'] for c in q.get('assessment_cases',[])+q.get('practice_cases',[])]+lesson.get('r7_model',{}).get('rows',[])
            for case in rows:
                mode=case.get('mode','exec')
                result=subprocess.run([sys.executable,'-c',f'exec(compile({case["code"]!r}, "<chapter78>", {mode!r}))'],capture_output=True,text=True,timeout=10)
                assert result.stdout==case['stdout'],(lesson['id'],case,result.stdout)
                assert matches_exception(result,case['error']) if case.get('error') else result.returncode==0,(lesson['id'],case,result.stderr)
                cases+=1
        reports.append({'chapter':int(chapter),'fingerprints':{id:fingerprint(p,id) for id in ids},'questions':len(allq),'required':sum(q['required'] for q in allq),'fresh':len(fresh),'fresh_required':sum(q['required'] for q in fresh),'choice_cues':choice_cue_audit(allq),'fresh_cues':choice_cue_audit(fresh),'executed_question_model_cases':cases,'examples':sum(len(l['examples']) for l in lessons),'terms':sum(len(l['terms']) for l in lessons)})
    return reports

def check_chapter910_corrections(p):
    """Check the author delta against actual manuscripts, not against verdict claims."""
    import subprocess
    ledger=load(R/'reviews'/'chapter910-corrections.json')
    fields=('question','question_code','options','correct','feedback','required','requirement_reason','practice_cases','assessment','assessment_cases','revision')
    question=lambda q:{k:q[k] for k in fields if k in q}
    for chapter in (9,10):
        path=f'src/redesign-r3/chapter{chapter}.json'
        before=json.loads(subprocess.check_output(['git','show',ledger['baseline']+':'+path],cwd=ROOT,text=True))
        after=load(ROOT/path)
        assert len(before)==len(after)
        for a,b in zip(before,after):
            assert a['id']==b['id'] and a['stable_id']==b['stable_id']
            row=next(x for x in ledger['changes'] if x['lesson']==b['stable_id'])
            assert set(row['fields'])=={k for k in set(a)|set(b) if a.get(k)!=b.get(k)},b['id']
            old=[a]+a['extra_questions']; new=[b]+b['extra_questions']
            assert len(new)>=len(old)
            actual=[]
            for i,q in enumerate(new):
                prior=question(old[i]) if i<len(old) else None
                current=question(q)
                if prior!=current:
                    actual.append({'index':i,'before':prior,'after':current})
                    if prior is not None:
                        assert prior.get('assessment')==current.get('assessment'),(b['id'],i)
                        signature=lambda z:{k:z.get(k) for k in ('question','question_code','options','correct','assessment_cases','practice_cases')}
                        if signature(prior)!=signature(current):
                            assert current.get('revision') and current.get('revision')!=prior.get('revision'),(b['id'],i,'stale revision')
            assert actual==row['questions'],b['id']
            assert a['examples']==b['examples'][:len(a['examples'])],b['id']
            assert [x['title'] for x in b['examples'][len(a['examples']):]]==row['examples_added']
    return ledger

def chapter910(p):
    import subprocess
    if (R/'reviews'/'chapter910-corrections.json').exists():check_chapter910_corrections(p)
    prior=check_integrated_approval(p)['fingerprints']
    prior={**prior,**check_pair_approval(p,('7','8'),'chapter78-evidence.json')['fingerprints']}
    assert len(prior)==57
    baseline='81cf1dc08a1641cfb32a81e715c2637215e7cb68'
    paths=[f'src/redesign-r3/chapter{i}.json' for i in range(1,9)]+['src/redesign-r3/terms.json','src/redesign-r3/terms-chapter7.json','src/redesign-r3/terms-chapter8.json','docs/education/r7/reviews/assessment-f25-f27-final-independent.json','docs/education/r7/reviews/chapter7-independent.json','docs/education/r7/reviews/chapter8-independent.json','docs/education/r7/reviews/chapter78-evidence.json','docs/education/curriculum-r3.json']
    for path in paths:
        assert (ROOT/path).read_bytes()==subprocess.check_output(['git','show',baseline+':'+path],cwd=ROOT),path
    assert prior=={id:fingerprint(p,id) for id in prior}
    state=status(p,write=False)
    assert all(state['chapter_gates'][str(ch)]['status']=='approved' for ch in range(1,9)),state['chapter_gates']
    reports=check_new_pair(p,('9','10'))
    assert len(p.current)>=72
    data={'approved_fingerprints':prior,'reports':reports,'approved_count':57,'new_count':15}
    dump(W/'chapter910-report.json',data)
    print('CHAPTER910',json.dumps(data,ensure_ascii=False))

def check_chapter1112_corrections(p):
    """Check the author delta against actual manuscripts, not against verdict claims."""
    import subprocess
    ledger=load(R/'reviews'/'chapter1112-corrections.json')
    fields=('question','question_code','options','correct','feedback','required','requirement_reason','practice_cases','assessment','assessment_cases','revision')
    question=lambda q:{k:q[k] for k in fields if k in q}
    for chapter in (11,12):
        path=f'src/redesign-r3/chapter{chapter}.json'
        before=json.loads(subprocess.check_output(['git','show',ledger['baseline']+':'+path],cwd=ROOT,text=True))
        after=load(ROOT/path)
        assert len(before)==len(after)
        for a,b in zip(before,after):
            assert a['id']==b['id'] and a['stable_id']==b['stable_id']
            row=next(x for x in ledger['changes'] if x['lesson']==b['stable_id'])
            assert set(row['fields'])=={k for k in set(a)|set(b) if a.get(k)!=b.get(k)},b['id']
            old=[a]+a['extra_questions']; new=[b]+b['extra_questions']
            assert len(new)>=len(old)
            actual=[]
            for i,q in enumerate(new):
                prior=question(old[i]) if i<len(old) else None
                current=question(q)
                if prior!=current:
                    actual.append({'index':i,'before':prior,'after':current})
                    if prior is not None:
                        assert prior.get('assessment')==current.get('assessment'),(b['id'],i)
                        signature=lambda z:{k:z.get(k) for k in ('question','question_code','options','correct','assessment_cases','practice_cases')}
                        if signature(prior)!=signature(current):
                            assert current.get('revision') and current.get('revision')!=prior.get('revision'),(b['id'],i,'stale revision')
            assert actual==row['questions'],b['id']
            assert a['examples']==b['examples'][:len(a['examples'])],b['id']
            assert [x['title'] for x in b['examples'][len(a['examples']):]]==row['examples_added']
    # The second correction is an exact nested-field mutation, not a new review.
    if 'round2' in ledger:
        r=ledger['round2']
        assert r['lesson']=='validate' and r['path']=='term_context.specification.example'
        for chapter in (11,12):
            path=f'src/redesign-r3/chapter{chapter}.json'
            before=json.loads(subprocess.check_output(['git','show',r['baseline']+':'+path],cwd=ROOT,text=True))
            if chapter==11:
                target=next(x for x in before if x['stable_id']=='validate')
                assert target['term_context']['specification']['example']==r['before']
                target['term_context']['specification']['example']=r['after']
            assert before==load(ROOT/path),('round2 unexpected delta',chapter)
    return ledger

def chapter1112(p):
    import subprocess
    if (R/'reviews'/'chapter1112-corrections.json').exists():check_chapter1112_corrections(p)
    prior=check_integrated_approval(p)['fingerprints']
    for pair,name in ((('7','8'),'chapter78-evidence.json'),(('9','10'),'chapter910-evidence.json')):
        prior={**prior,**check_pair_approval(p,pair,name)['fingerprints']}
    assert len(prior)==72
    baseline='27d5257b3ac3e8570c3fe2b69a4856312b5ebca8'
    paths=[f'src/redesign-r3/chapter{i}.json' for i in range(1,11)]+['src/redesign-r3/terms.json']+[f'src/redesign-r3/terms-chapter{i}.json' for i in range(7,11)]+['docs/education/curriculum-r3.json','docs/education/r7/reviews/assessment-f25-f27-final-independent.json','docs/education/r7/reviews/chapter78-evidence.json','docs/education/r7/reviews/chapter910-evidence.json']+[f'docs/education/r7/reviews/chapter{i}-independent.json' for i in range(7,11)]
    for path in paths:
        assert (ROOT/path).read_bytes()==subprocess.check_output(['git','show',baseline+':'+path],cwd=ROOT),path
    assert prior=={id:fingerprint(p,id) for id in prior}
    state=status(p,write=False)
    assert all(state['chapter_gates'][str(ch)]['status']=='approved' for ch in range(1,11)),state['chapter_gates']
    reports=check_new_pair(p,('11','12'))
    assert len(p.current)>=86
    data={'approved_fingerprints':prior,'reports':reports,'approved_count':72,'new_count':14}
    dump(W/'chapter1112-report.json',data)
    print('CHAPTER1112',json.dumps(data,ensure_ascii=False))

def main():
    a=argparse.ArgumentParser();a.add_argument('cmd',choices=['scan','prepare','pilot','record','gate','chapter2-batch','chapter34','chapter56','chapter78','chapter910','chapter1112','assessment-refresh']);a.add_argument('--chapter',default='1');a.add_argument('--input',type=Path);args=a.parse_args();p=r6.Project()
    if args.cmd=='prepare':prepare(p,args.chapter)
    elif args.cmd=='pilot':pilot(p)
    elif args.cmd=='chapter2-batch':chapter2_batch(p)
    elif args.cmd=='chapter34':chapter34(p)
    elif args.cmd=='chapter56':chapter56(p)
    elif args.cmd=='chapter78':chapter78(p)
    elif args.cmd=='chapter910':chapter910(p)
    elif args.cmd=='chapter1112':chapter1112(p)
    elif args.cmd=='assessment-refresh':assessment_refresh(p)
    elif args.cmd=='record':
        assert args.input is not None,'--input required'; review=validate_review(p,load(args.input));dump(R/'reviews'/f"chapter{review['chapter']}-independent.json",review);print('Review format and current fingerprints verified; independent provenance not machine-certified.');status(p)
    else:
        s=status(p)
        if args.cmd=='gate':
            # The independent review record format is checked; provenance and release evidence require separate validation.
            # A later release implementation needs current independent records and all technical CI evidence.
            print('R7 pilot: formal release remains blocked. Independent review/import and final approval required.');raise SystemExit(1)
if __name__=='__main__':main()
