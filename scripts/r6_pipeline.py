"""R6 evidence queue. Candidate detection is NOT semantic approval."""
import argparse,hashlib,json,re,subprocess,sys
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'r6-work'; EDU=ROOT/'docs/education'; REV=EDU/'r6-reviews'; SRC=ROOT/'src'
ROLES={'source':list(range(1,11)),'reader':list(range(11,21)),'implementation':list(range(21,31))}
POLICIES=['AGENTS.md','docs/education/r6-inherited-rules.md','docs/education/r6-efficient.md','docs/education/authoring-depth-r5.md','docs/education/authoring-nonregression-r4.md','docs/education/r6-autonomous-workflow.md','docs/education/feedback-register.md','docs/education/failure-cases.md','docs/education/curriculum-r3-authoring.md','docs/education/research-register.md','docs/education/review-protocol.md']
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def dump(p,x):
 p.parent.mkdir(parents=True,exist_ok=True)
 tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');tmp.replace(p)
def digest(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT,text=True,encoding='utf-8')
def safe(s):
 if not re.fullmatch(r'[A-Za-z0-9_.-]+',s):raise ValueError(s)
 return s
class Prose(HTMLParser):
 excluded={'pre','figure','svg','table','h1','h2','h3','h4','h5','h6','summary','script','style'}
 void={'br','img','hr','input','meta','link','wbr','area','embed','source','col','param','track'}
 def __init__(self,body):
  super().__init__(convert_charrefs=True);self.stack=[];self.blocks=[];self.bad=[];self.cur=None;self.feed(body);self.close()
 def handle_starttag(self,tag,attrs):
  attrs=dict(attrs)
  classes=set((attrs.get('class') or '').split())
  exclude=tag in self.excluded or bool(self.stack and self.stack[-1][3]) or bool(
   {'r3-no-output','edu-terminal','exercise','demo'} & classes)
  forbidden=exclude or tag in ('button','a') or 'data-no-term' in attrs or bool(self.stack and self.stack[-1][4])
  block=None;mark=None
  if tag in ('p','li') and not exclude and self.cur is None:
   block={'index':len(self.blocks),'text':'','markers':[]};self.blocks.append(block);self.cur=block
  # linkLessonTerms unwraps legacy buttons. Keep their text for review only.
  if 'data-reviewed-term' in attrs:
   k=attrs['data-reviewed-term']
   if self.cur is None or forbidden or not k or tag in self.void:self.bad.append({'term':k,'tag':tag})
   else:
    m={'term':k,'start':len(self.cur['text']),'end':None};self.cur['markers'].append(m);mark=(self.cur,m)
  if tag=='br' and self.cur and not exclude:self.cur['text']+='\n'
  if tag not in self.void:self.stack.append((tag,block,mark,exclude,forbidden))
 def handle_startendtag(self,tag,attrs):
  self.handle_starttag(tag,attrs)
  if tag not in self.void:self.handle_endtag(tag)
 def handle_endtag(self,tag):
  i=next((i for i in range(len(self.stack)-1,-1,-1) if self.stack[i][0]==tag),None)
  if i is None:return
  removed=self.stack[i:];self.stack=self.stack[:i]
  for _,block,mark,_,_ in reversed(removed):
   if mark:b,m=mark;m['end']=len(b['text'])
   if block is not None:self.cur=None
 def handle_data(self,s):
  if self.cur is not None and not self.stack[-1][3]:self.cur['text']+=s

# Review hints only. Parentheses can also denote a field (e.g. 関数（数学）).
REVIEW_ALIASES={'ai':('AI','人工知能'),'source':('コード',),
                'cpu':('CPU','中央処理装置'),'os':('OS','オペレーティングシステム')}
@lru_cache(maxsize=4096)
def surface_pattern(s):
 pat=re.escape(s)
 if re.fullmatch(r'[A-Za-z0-9_]+',s):pat=r'(?<![A-Za-z0-9_])'+pat+r'(?![A-Za-z0-9_])'
 return re.compile(pat)

def candidates(body,terms):
 parsed=Prose(body);groups=defaultdict(list);errors=list(parsed.bad)
 for b in parsed.blocks:
  txt=b['text'];markers=b['markers']
  for m in markers:
   if m['end'] is None or m['end']<=m['start'] or m['term'] not in terms:errors.append(m)
  for k,t in terms.items():
   surfaces=[t.get('name',''),t.get('en',''),*REVIEW_ALIASES.get(k,())]
   for key in ('aliases','alias','synonyms'):
    v=t.get(key,[]);surfaces.extend([v] if isinstance(v,str) else v if isinstance(v,list) else [])
   found={}
   for s in {s.strip() for s in surfaces if isinstance(s,str) and s.strip()}:
    if s in txt:
     for h in surface_pattern(s).finditer(txt):found[(h.start(),h.end())]=h.group()
   for m in markers:
    if m['term']==k and m['end'] is not None:found[(m['start'],m['end'])]=txt[m['start']:m['end']]
   for (start,end),surface in sorted(found.items()):
    groups[k].append({'id':digest([k,b['index'],start,end,surface])[:20],'block':b['index'],'start':start,'end':end,'surface':surface,'linked':any(m['term']==k and m['start']==start and m['end']==end for m in markers)})
 for k,h in groups.items():
  if sum(x['linked'] for x in h)>1:errors.append({'duplicate':k})
 return {'blocks':parsed.blocks,'groups':dict(groups),'structural_errors':errors}
def impact_hashes(plan, current):
 """One-hop edges use actual content, never a recursive chain of review hashes."""
 lessons={l['id']:l for l in plan['lessons']}
 concepts={c['id']:c for c in plan['concepts']}
 sources=defaultdict(set)
 edges=defaultdict(list)
 for edge in plan['conceptDependencies']:
  a,b=concepts[edge['conceptId']],concepts[edge['requiresConceptId']]
  for key in {a['firstLesson'],b['firstLesson']}:
   edges[key].append(edge)
  sources[a['firstLesson']].add(b['firstLesson'])
 content={k:digest(v[1]) for k,v in current.items()}
 result={}
 for number,ch in enumerate(plan['chapters'],1):
  for key in ch['lessons']:
   deps=sources[key].union(lessons[key]['requires'])-{key}
   result[key]=digest([number,ch,edges[key],
    [c for c in concepts.values() if c['firstLesson']==key],
    {k:[lessons[k],content.get(k)] for k in sorted(deps)}])
 return result

class Project:
 def __init__(self):
  self.plan=load(EDU/'curriculum-r3.json');self.cat=load(SRC/'catalog.json')
  self.terms={k:load(SRC/'terms'/(k+'.json')) for k in self.cat['terms']};self.terms.update(load(SRC/'redesign-r3/terms.json'))
  self.chapter_terms={}
  for path in sorted((SRC/'redesign-r3').glob('terms-chapter*.json')):
   chapter=int(path.stem.removeprefix('terms-chapter')); entries=load(path)
   assert not (set(entries)&set(self.terms)), 'supplemental dictionary overlaps existing keys'
   assert not any(set(entries)&set(v) for v in self.chapter_terms.values()), 'duplicate supplemental term'
   self.chapter_terms[chapter]=entries
  self.plans={x['id']:x for x in self.plan['lessons']};self.current={}
  for f in sorted((SRC/'redesign-r3').glob('chapter*.json')):
   for l in load(f):
    if l['stable_id'] in self.current:raise ValueError('Duplicate lesson')
    self.current[l['stable_id']]=(f,l)
  self.legacy={k:load(SRC/'lessons'/(k+'.json')) for k in self.cat['lessons']}
  self.order=[id for ch in self.plan['chapters'] for id in ch['lessons']]
  self.ids=self.order+['math-'+k for k,l in self.legacy.items() if l.get('track')=='math']
  if len(self.ids)!=len(set(self.ids)):raise ValueError('Duplicate queue IDs')
  self.policies={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in POLICIES}
  self.impact=impact_hashes(self.plan,self.current)
  self.math_hash=digest(self.ids[len(self.order):])
 def packet(self,id):
  safe(id)
  if id.startswith('math-'):k=id[5:];path=SRC/'lessons'/(k+'.json');l=self.legacy[k];plan=None
  else:path,l=self.current.get(id,(None,None));plan=self.plans[id]
  terms=self.terms
  if l and l['id'].startswith('R3-'):
   chapter=int(l['id'].split('.')[0].removeprefix('R3-'))
   extra={k:v for n,d in self.chapter_terms.items() if n<=chapter for k,v in d.items()}
   if extra:terms={**self.terms,**extra}
  links=candidates(l['body'],terms) if l else {'blocks':[],'groups':{},'structural_errors':[]}
  if l:
   links['structural_errors'].extend(card_errors(l,links,terms))
  keys=set(links['groups'])|set(l.get('terms',[]) if l else [])
  x={'id':id,'path':path.relative_to(ROOT).as_posix() if path else None,'lesson':l,'plan':plan,'links':links,'dictionary':{k:terms[k] for k in sorted(keys) if k in terms},'policies':self.policies,'plan_hash':self.impact.get(id,self.math_hash)}
  x['fingerprint']=digest(x);return x
def card_errors(lesson,links,terms):
 # Inline links and the footer have separate rendering paths. A legacy footer
 # can open the global dictionary even when the lesson face is absent.
 footer=lesson.get('terms',[])
 marked=[m['term'] for b in links['blocks'] for m in b['markers']]
 if marked!=footer:
  yield {'inline_order':marked,'footer_order':footer}
 for key in footer:
  if key not in terms:
   yield {'unknown_term':key}
  card=lesson.get('term_context',{}).get(key,{})
  missing=[field for field in ('definition','explanation','example')
           if not isinstance(card.get(field),str) or not card[field].strip()]
  if missing:
   yield {'term':key,'missing_context':missing}

def review_path(id,role):return REV/safe(id)/(safe(role)+'.json')
def validate(x,role,r):
 if (r['id'],r['role'],r['fingerprint'])!=(x['id'],role,x['fingerprint']):raise ValueError('Stale review or wrong ID')
 if r['verdict'] not in ('pass','fail','blocked'):raise ValueError('Invalid verdict')
 if sorted(c['id'] for c in r['checks'])!=ROLES[role]:raise ValueError('Missing checks')
 hay=json.dumps({k:x.get(k) for k in ('lesson','plan','dictionary')},ensure_ascii=False)+'\n'+'\n'.join(b['text'] for b in x['links']['blocks'])
 for c in r['checks']:
  if c['status'] not in ('done','na','fail','blocked') or not c['evidence'].strip():raise ValueError('Invalid evidence')
  if c['status']=='done' and (not c['anchor'].strip() or c['anchor'] not in hay):raise ValueError('Anchor absent in actual packet')
  if c['status'] in ('fail','blocked') and not c['repair'].strip():raise ValueError('Repair required')
 defects=r['verdict']!='pass' or any(c['status'] not in ('done','na') for c in r['checks'])
 if role=='implementation':
  d={v['term']:v for v in r['link_decisions']}
  if len(d)!=len(r['link_decisions']) or set(d)!=set(x['links']['groups']):raise ValueError('All term candidates need decisions')
  for k,hits in x['links']['groups'].items():
   v=d[k];actual=[h for h in hits if h['linked']]
   if not v['reason'].strip():raise ValueError('Context reason required')
   if v['status']=='excluded':defects |= bool(actual or v['occurrence'])
   elif v['status'] in ('linked','missing'):
    chosen=next((h for h in hits if h['id']==v['occurrence']),None)
    if chosen is None:raise ValueError('Invalid occurrence')
    defects |= v['status']=='missing' or not chosen['linked'] or len(actual)!=1
   else:raise ValueError('Invalid decision')
  defects |= bool(x['links']['structural_errors'])
 elif r['link_decisions']:raise ValueError('Only implementation reviewer decides links')
 if r['verdict']=='pass' and defects:raise ValueError('Unresolved defects')
 return not defects
def approved(x):
 if not x['lesson']:return False
 try:return all(validate(x,role,load(review_path(x['id'],role))) for role in ROLES)
 except (OSError,ValueError,KeyError,TypeError):return False
def write_packet(p,id):
 x=p.packet(id);dump(WORK/'packets'/(safe(id)+'.json'),x);return x
def scan(p):
 rows=[]
 for id in p.ids:
  x=write_packet(p,id);g=x['links']['groups']
  rows.append({'id':id,'path':x['path'],'fingerprint':x['fingerprint'],'status':'approved' if approved(x) else 'needs_review' if x['lesson'] else 'unwritten','candidate_terms':len(g),'unlinked_candidate_groups':sum(not any(h['linked'] for h in v) for v in g.values()),'marker_errors':x['links']['structural_errors']})
 d={'planned_python':len(p.order),'current_python':len(p.current),'math':len(p.ids)-len(p.order),'legacy_assets':sum(l.get('track')=='python' for l in p.legacy.values()),'minimum_review_items':len(rows)*30,'candidate_counts_are_not_defect_counts':True,'rows':rows}
 dump(WORK/'queue.json',d);print(json.dumps({**{k:v for k,v in d.items() if k!='rows'},'status':{s:sum(r['status']==s for r in rows) for s in ('approved','needs_review','unwritten')}},ensure_ascii=False));return d
def history():
 commits=git('log','--all','--format=%H','--','src').splitlines();seen={}
 for c in reversed(commits):
  for line in git('ls-tree','-r',c,'src').splitlines():
   meta,path=line.split('\t',1)
   if path.startswith(('src/lessons/','src/terms/','src/examples/','src/diagrams/','src/redesign-r')) and path.endswith('.json'):seen.setdefault((path,meta.split()[-1]),c)
 dump(WORK/'history-index.json',{'scope':'Git reachable variants, not semantic review','commits':len(commits),'rows':[{'path':k[0],'blob':k[1],'commit':v} for k,v in seen.items()]})
 print('Historical variants:',len(seen))
def main():
 a=argparse.ArgumentParser();a.add_argument('command',choices=['scan','packet','record','gate','history']);a.add_argument('--id');a.add_argument('--role',choices=ROLES);a.add_argument('--input',type=Path);v=a.parse_args()
 if v.command=='history':history();return
 p=Project()
 if v.command=='scan':scan(p);return
 if v.command in ('packet','record') and v.id not in p.ids:a.error('known --id required')
 if v.command=='packet':print(write_packet(p,v.id)['fingerprint']);return
 if v.command=='record':
  if not v.role or not v.input:a.error('--role and --input required')
  x=p.packet(v.id)
  if not x['lesson']:raise SystemExit('Cannot review unwritten lesson')
  r=load(v.input);passed=validate(x,v.role,r);dump(review_path(v.id,v.role),r);print('Recorded:',r['verdict'],passed);return
 ids=[v.id] if v.id else p.ids
 if any(id not in p.ids for id in ids):a.error('unknown ID')
 pending=[id for id in ids if not approved(p.packet(id))]
 print('R6 gate:',len(ids)-len(pending),'/',len(ids),'current three-role records; not semantic certification')
 if pending:print('Pending:',', '.join(pending));raise SystemExit(1)
if __name__=='__main__':main()
