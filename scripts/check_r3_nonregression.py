import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
ls=sum([json.loads((root/'src/redesign-r3'/f).read_text()) for f in ('chapter1.json','chapter2.json')],[])
a=json.loads((root/'docs/education/r3-nonregression-assets.json').read_text())
assert len(a['rows'])==len(ls)==13
for row,l in zip(a['rows'],ls):
 assert row['lesson']==l['id'] and row['anchor'] in l['body'], row
 for old in row['old']:
  assert (root/'src/lessons'/f'{old}.json').is_file(),old
 assert all(row[k] for k in ('asset','counter','disposition'))
print('13 lesson evidence records linked to extant old files and new text anchors; not a semantic quality certification.')
