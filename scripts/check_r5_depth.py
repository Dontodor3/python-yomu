"""R5 measurable floor and evidence gate. Drafts can retain explicit incomplete checks.
Use --release to reject incomplete review on changed or new lessons; use --all to require records for every current lesson.
This validates records, not pedagogical quality.
"""
import json,re,math,subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
r=json.loads((root/'docs/education/r5-depth-review.json').read_text())
def visible(s):
 s=re.sub(r'<svg[\s\S]*?</svg>','',s)
 s=re.sub(r'<[^>]+>','',s)
 return len(re.sub(r'\s','',s))
def load_current():
 return {l['id']:l for p in sorted((root/'src/redesign-r3').glob('chapter*.json')) for l in json.loads(p.read_text())}
def load_base():
 out={}
 for i in range(1,5):
  data=subprocess.check_output(['git','show',r['fixed_baseline']+f':src/redesign-r3/chapter{i}.json'],cwd=root,text=True)
  out.update({l['id']:l for l in json.loads(data)})
 return out
current,base=load_current(),load_base()
records={l['id']:l for l in r['lessons']}
assert len(records)==len(r['lessons'])
changed={k for k,l in current.items() if l!=base.get(k)}
assert set(base)<=set(current), 'Do not silently remove existing lessons'
required=set(current) if '--all' in sys.argv else changed
assert required<=set(records), ('Missing R5 review records',sorted(required-set(records)))
for k in sorted(required):
 rec,l=records[k],current[k]
 assert rec['estimate_basis'].strip() and rec['estimated_visible_chars']>0
 assert rec['minimum_ratio']>=1.5
 floor=max(rec['estimated_visible_chars'],visible(base[k]['body']) if k in base else 0)
 assert visible(l['body'])>=math.ceil(floor*rec['minimum_ratio']), (k,'explanation floor',visible(l['body']),floor)
 assert [c['id'] for c in rec['checks']]==list(range(1,31)),k
 assert all(c['item'].strip() and c['evidence'].strip() and c['status'] in ('done','partial','pending','na') for c in rec['checks']),k
 if '--release' in sys.argv:
  assert rec['status']=='reviewed' and all(c['status'] in ('done','na') for c in rec['checks']), (k,'incomplete R5 review')
print('R5 records and explanation floor checked for',len(required),'lessons; remaining unreviewed:',len(set(current)-set(records)))
