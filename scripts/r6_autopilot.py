"""Run separate Codex author/reviewer sessions, with bounded retries and persistent evidence.
Requires installed/authenticated Codex CLI. Does not publish, push, or authorize elevated commands.
"""
import argparse,json,shutil,subprocess
import r6_pipeline as p
import r6_focus as focus

def schema(role):
 return {'type':'object','additionalProperties':False,'properties':{
 'id':{'type':'string'},'role':{'type':'string','enum':[role]},'fingerprint':{'type':'string'},
 'verdict':{'type':'string','enum':['pass','fail','blocked']},
 'checks':{'type':'array','items':{'type':'object','additionalProperties':False,'properties':{'id':{'type':'integer'},'status':{'type':'string','enum':['done','na','fail','blocked']},'anchor':{'type':'string'},'evidence':{'type':'string'},'repair':{'type':'string'}},'required':['id','status','anchor','evidence','repair']}},
 'link_decisions':{'type':'array','items':{'type':'object','additionalProperties':False,'properties':{'term':{'type':'string'},'status':{'type':'string','enum':['linked','excluded','missing']},'occurrence':{'type':'string'},'reason':{'type':'string'}},'required':['term','status','occurrence','reason']}},
 'summary':{'type':'string'}},'required':['id','role','fingerprint','verdict','checks','link_decisions','summary']}

def agent(prompt,folder,role=None,*,batch=False):
 folder.mkdir(parents=True,exist_ok=True);(folder/'prompt.txt').write_text(prompt,encoding='utf-8')
 cmd=['codex','--ask-for-approval','never','exec','--sandbox','read-only' if role else 'workspace-write']
 if role:
  spec=folder/'schema.json';answer=folder/'answer.json';shape=schema(role)
  if batch:
   shape={'type':'object','additionalProperties':False,'required':['reviews'],
          'properties':{'reviews':{'type':'array','items':shape}}}
  p.dump(spec,shape);answer.unlink(missing_ok=True)
  cmd+=['--output-schema',str(spec),'--output-last-message',str(answer)]
 with (folder/'agent.log').open('w',encoding='utf-8') as log:
  r=subprocess.run(cmd+['-'],input=prompt,text=True,encoding='utf-8',stdout=log,stderr=subprocess.STDOUT,cwd=p.ROOT,timeout=3600)
 if r.returncode:raise RuntimeError('Codex stopped: '+str(folder/'agent.log'))
 if role:return p.load(answer)

def snapshot(project):
 return {id:p.digest(l) for id,(_,l) in project.current.items()} | {('math-' if l.get('track')=='math' else 'legacy-')+id:p.digest(l) for id,l in project.legacy.items()}

def protected():
 files=[p.ROOT/'scripts/r6_chapter.py',p.ROOT/'scripts/r6_pipeline.py',p.ROOT/'scripts/r6_focus.py',p.ROOT/'scripts/r6_autopilot.py',p.ROOT/'docs/education/r6-codex-start.md',*p.REV.rglob('*.json'),*[p.ROOT/x for x in p.POLICIES]]
 return {str(x):p.hashlib.sha256(x.read_bytes()).hexdigest() for x in files if x.is_file()}

def run_page(ident, budget, rounds):
 calls=authors=0
 while True:
  project=p.Project()
  x=p.write_packet(project,ident)
  role=focus.next_role(x)
  if role=='blocked':return calls,False
  if role=='approved':
   if not p.approved(x):raise RuntimeError('Review gate mismatch')
   return calls,True
  if calls>=budget or (role=='author' and authors>=rounds):return calls,False
  focus.prepare(x)
  base=focus.folder(x)
  view=base.relative_to(p.ROOT).as_posix()
  task=f"Only {ident}. Read {view}/lesson.json in full. Apply docs/education/r6-efficient.md and R4/R5/R6. No delegation, commit, push or deployment. "
  if role=='author':
   before=snapshot(project);guard=protected()
   agent(task+f"Author only. Inspect actual prior assets, feedback, policies, research, failed reviews and {view}/links.json. Repair all known issues together, update R5 evidence. Verify real examples and preview. No other lesson or protected edits.",base/'author')
   calls+=1;authors+=1
   if protected()!=guard:raise RuntimeError('Protected files changed')
   after=snapshot(p.Project())
   if any(before.get(k)!=after.get(k) for k in set(before)|set(after) if k!=ident):raise RuntimeError('Other lesson changed')
   new=p.write_packet(p.Project(),ident)
   if not new['lesson'] or new['links']['structural_errors']:raise RuntimeError('Fix missing lesson or marker/card defects before review')
   if new['fingerprint']==x['fingerprint'] and any(
     path.exists() and p.load(path)['fingerprint']==x['fingerprint'] and not p.validate(x,r,p.load(path))
     for r in focus.ORDER for path in [p.review_path(ident,r)]):
    raise RuntimeError('Unchanged rejected packet. Resolve defects or missing evidence before retrying.')
   p.dump(focus.folder(new)/'authored.json',{'fingerprint':new['fingerprint']})
   continue
  instruction={
   'reader':'Read in learner order, test assumptions and counterexamples. Do not read other verdicts.',
   'source':f'Compare historical versions, original references, plans, research and primary sources. Check {view}/terms.json and relevant full entries.',
   'implementation':f'Inspect real code, UI, diagrams, exercises, tests, {view}/links.json and {view}/dictionary.json. Decide EVERY group with original occurrence IDs, technical first use, exclusions and reasons. Missing or misplaced markers must fail.'
  }[role]
  result=agent(task+f"Independent {role} review, R5 items {p.ROLES[role]}. "+instruction+
   " Read original sources as needed. Exact anchors, concrete evidence, repair for defects. Fail or block unverified items. No edits. Only implementation supplies link_decisions, otherwise []. Return the assigned schema.",base/role,role)
  calls+=1
  current=p.Project().packet(ident)
  if current['fingerprint']!=x['fingerprint']:raise RuntimeError('Page changed during review')
  valid=p.validate(current,role,result)
  p.dump(p.review_path(ident,role),result)
  print(ident,role,result['verdict'],flush=True)
  if not valid and result['verdict']=='blocked':return calls,False


if __name__=='__main__':
 from r6_chapter import main
 main()
