import json,re,math
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def visible(s):
 s=re.sub(r'<svg[\s\S]*?</svg>','',s)
 s=re.sub(r'<[^>]+>','',s)
 return len(re.sub(r'\s','',s))
l=json.loads((root/'src/redesign-r3/chapter1.json').read_text())[0]
assert l['id']=='R3-1.1'
assert visible(l['body'])>=math.ceil(1394*1.5)
assert len(l['examples'])>=3 and 1+len(l['extra_questions'])>=6
print('R5 1.1 length floor and retained examples/questions: passed; not semantic certification')
