"""Run separate Codex author/reviewer sessions, with bounded retries and persistent evidence.
Requires installed/authenticated Codex CLI. Does not publish, push, or authorize elevated commands.
"""
import argparse,json,shutil,subprocess
import r6_pipeline as p

def schema(role):
 return {'type':'object','additionalProperties':False,'properties':{
 'id':{'type':'string'},'role':{'type':'string','enum':[role]},'fingerprint':{'type':'string'},
 'verdict':{'type':'string','enum':['pass','fail','blocked']},
 'checks':{'type':'array','items':{'type':'object','additionalProperties':False,'properties':{'id':{'type':'integer'},'status':{'type':'string','enum':['done','na','fail','blocked']},'anchor':{'type':'string'},'evidence':{'type':'string'},'repair':{'type':'string'}},'required':['id','status','anchor','evidence','repair']}},
 'link_decisions':{'type':'array','items':{'type':'object','additionalProperties':False,'properties':{'term':{'type':'string'},'status':{'type':'string','enum':['linked','excluded','missing']},'occurrence':{'type':'string'},'reason':{'type':'string'}},'required':['term','status','occurrence','reason']}},
 'summary':{'type':'string'}},'required':['id','role','fingerprint','verdict','checks','link_decisions','summary']}

def agent(prompt,folder,role=None):
 folder.mkdir(parents=True,exist_ok=True);(folder/'prompt.txt').write_text(prompt,encoding='utf-8')
 cmd=['codex','exec','--sandbox','read-only' if role else 'workspace-write','--ask-for-approval','never']
 if role:
  spec=folder/'schema.json';answer=folder/'answer.json';p.dump(spec,schema(role));answer.unlink(missing_ok=True)
  cmd+=['--output-schema',str(spec),'--output-last-message',str(answer)]
 with (folder/'agent.log').open('w',encoding='utf-8') as log:
  r=subprocess.run(cmd+['-'],input=prompt,text=True,encoding='utf-8',stdout=log,stderr=subprocess.STDOUT,cwd=p.ROOT,timeout=3600)
 if r.returncode:raise RuntimeError('Codex stopped: '+str(folder/'agent.log'))
 if role:return p.load(answer)

def snapshot(project):
 return {id:p.digest(l) for id,(_,l) in project.current.items()} | {('math-' if l.get('track')=='math' else 'legacy-')+id:p.digest(l) for id,l in project.legacy.items()}

def protected():
 files=[p.ROOT/'scripts/r6_pipeline.py',p.ROOT/'scripts/r6_autopilot.py',p.ROOT/'docs/education/r6-codex-start.md',*p.REV.rglob('*.json'),*[p.ROOT/x for x in p.POLICIES]]
 return {str(x):p.hashlib.sha256(x.read_bytes()).hexdigest() for x in files if x.is_file()}

def main():
 a=argparse.ArgumentParser();a.add_argument('--max-pages',type=int,default=3);a.add_argument('--max-calls',type=int,default=24);a.add_argument('--max-rounds',type=int,default=3);a.add_argument('--dry-run',action='store_true');v=a.parse_args()
 if min(v.max_pages,v.max_calls,v.max_rounds)<1:a.error('positive limits required')
 project=p.Project();existing=[id for id in project.ids if project.packet(id)['lesson']]
 pending=[id for id in existing if not p.approved(project.packet(id))]+[id for id in project.ids if id not in existing]
 print('Pending:',len(pending),'first:',pending[:v.max_pages],flush=True)
 if v.dry_run:return
 if not shutil.which('codex'):raise SystemExit('Codex CLI unavailable; use the cloud start prompt instead.')
 branch=p.git('branch','--show-current').strip()
 if not branch or branch in ('main','master'):raise SystemExit('Use a review branch, not main.')
 if not (p.WORK/'history-index.json').exists():p.history()
 calls=completed=0
 for id in pending[:v.max_pages]:
  for round_no in range(1,v.max_rounds+1):
   project=p.Project();packet=p.write_packet(project,id)
   if p.approved(packet):break
   if calls+4>v.max_calls:raise SystemExit('Call limit reached; all work preserved.')
   base=p.WORK/'runs'/id/(packet['fingerprint'][:12]+f'-round-{round_no}')
   before=snapshot(project);guard=protected()
   agent(f"""AUTHOR ONLY, target {id}. Read full AGENTS.md, R4/R5/R6, and packet r6-work/packets/{id}.json. Inspect relevant historical variants using r6-work/history-index.json; read source, prior feedback, prior failed reviews docs/education/r6-reviews/{id}/. Restore all useful prior explanations, concrete examples and concept links. Implement or repair actual page, context cards and R5 evidence. No other lesson edits. Do not edit protected policies, R6 review records or weaken tests. Use real code/HTML checks, document actual evidence. If blocked, state why. No commit, push, merge or deployment.""",base/'author');calls+=1
   new=p.Project()
   if protected()!=guard:raise RuntimeError('Protected files changed; stop without erasing work')
   after=snapshot(new)
   if any(before.get(k)!=after.get(k) for k in set(before)|set(after) if k!=id):raise RuntimeError('Other lesson changed; stop without erasing work')
   packet=p.write_packet(new,id)
   if not packet['lesson']:raise RuntimeError('Target page still missing')
   for role,ids in p.ROLES.items():
    result=agent(f"""INDEPENDENT {role} reviewer; not author. Read R4/R5/R6 and actual packet r6-work/packets/{id}.json. Check R5 items {ids} individually. Use exact packet text for each done anchor; record concrete evidence, fail/block if unverified. Inspect historical sources and actual code/figures/questions; no invented tests. For implementation role decide EVERY candidate group: first technical occurrence ID must match actual marker; use missing if absent or wrongly placed, excluded only if all occurrences are nontechnical/overlap. Explain homonyms and earlier occurrences. If any issue remains verdict must not pass. Do not edit. Return JSON with id={id}, role={role}, fingerprint={packet['fingerprint']}, checks, link_decisions (empty for other roles), summary.""",base/role,role);calls+=1
    valid=p.validate(packet,role,result);p.dump(p.review_path(id,role),result);print(id,role,valid,flush=True)
   if p.approved(p.Project().packet(id)):break
  if not p.approved(p.Project().packet(id)):raise SystemExit('Retries exhausted; unresolved page '+id+' and evidence preserved.')
  completed+=1;print('Three-role evidence gate passed:',id,flush=True)
 print('Batch complete:',completed,'pages;',calls,'agent calls. Not published.')
 p.scan(p.Project())
if __name__=='__main__':main()
