import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
ls=sum([json.loads((root/'src/redesign-r3'/f).read_text()) for f in ('chapter3.json','chapter4.json')],[])
a=json.loads((root/'docs/education/r34-review-assets.json').read_text())
assert len(a['rows'])==len(ls)==14
for row,l in zip(a['rows'],ls):
 assert row['lesson']==l['id'] and row['anchor'] in l['body'],row
 for old in row['old']:assert (root/'src/lessons'/f'{old}.json').is_file(),old
 assert len(l['terms']) and len(l['extra_questions'])>=2
print('R3.4: 14 review records linked to old source files and revised text; not a semantic certification.')
