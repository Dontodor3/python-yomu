"""Assemble the original single HTML from the only authoritative src/ files."""
import json
import re
from check_education import check_education, self_test
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'src'
catalog=json.loads((SRC/'catalog.json').read_text(encoding='utf-8'))
def read_group(name):
    keys=catalog[name]
    if len(keys)!=len(set(keys)):
        raise ValueError(f'Duplicate IDs in {name}')
    values={}
    for key in keys:
        if not re.fullmatch(r'[A-Za-z0-9_.-]+',key):
            raise ValueError(f'Invalid source ID: {key}')
        values[key]=json.loads((SRC/name/(key+'.json')).read_text(encoding='utf-8'))
        if name=='lessons' and values[key]['id']!=key:
            raise ValueError(f'Lesson ID mismatch: {key}')
    return list(values.values()) if name=='lessons' else values
groups={key:read_group(key) for key in ['lessons','terms','examples','diagrams']}
for lesson in groups['lessons']:
    for key, item in lesson.get('term_context', {}).items():
        assert key in lesson['terms'] and key in groups['terms'], (lesson['id'], key)
        assert all(isinstance(item.get(field), str) and item[field].strip() for field in ('definition','explanation','example')), (lesson['id'], key)
    if lesson.get('term_context'):
        assert set(lesson['term_context']) == set(lesson['terms']), (lesson['id'], 'context cards must cover the authored glossary')
self_test()
check_education(groups)
from check_review_examples import check_review_examples
check_review_examples(groups['lessons'], ROOT)
from check_rewritten_bodies import check_rewritten_bodies
check_rewritten_bodies(groups['lessons'], ROOT)
from check_lesson_review import check_lesson_review
check_lesson_review(ROOT, catalog)
replacements={name.upper():json.dumps(value,ensure_ascii=False,indent=2) for name,value in groups.items()}
replacements['STYLE']=(SRC/'style.css').read_text(encoding='utf-8')
replacements['WORKER']=(SRC/'worker.js').read_text(encoding='utf-8')
app=[]
for name in catalog['javascript']:
    if not re.fullmatch(r'\d{2}\.js',name):
        raise ValueError(f'Invalid JavaScript part: {name}')
    app.append((SRC/'js'/name).read_text(encoding='utf-8'))
replacements['APP']=''.join(app)
html=(SRC/'shell.html').read_text(encoding='utf-8')
for name,content in replacements.items():
    marker='@@'+name+'@@'
    if html.count(marker)!=1:
        raise ValueError(f'Expected exactly one {marker}')
    html=html.replace(marker,content)
(ROOT/'site').mkdir(exist_ok=True)
(ROOT/'site/index.html').write_text(html,encoding='utf-8',newline='\n')
print(f"Built textbook: {len(groups['lessons'])} lessons, {len(groups['terms'])} terms, {sum(map(len,groups['examples'].values()))} Python examples")
