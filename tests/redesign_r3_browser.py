"""Browser check for all new pages, two-face dictionary, questions and comparison model."""
from pathlib import Path
import json,os,sys
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
url=sys.argv[1] if len(sys.argv)>1 else (root/'r3-build/index.html').as_uri()
chapter_files=sorted((root/'src/redesign-r3').glob('chapter*.json'),key=lambda p:int(p.stem.removeprefix('chapter')))
lessons=[l for f in chapter_files for l in json.loads(f.read_text())]
catalog=json.loads((root/'src/catalog.json').read_text())
terms={key:json.loads((root/'src/terms'/f'{key}.json').read_text()) for key in catalog['terms']}
terms.update(json.loads((root/'src/redesign-r3/terms.json').read_text()))
for term_file in sorted((root/'src/redesign-r3').glob('terms-chapter*.json')):terms.update(json.loads(term_file.read_text()))
# Legacy counts are fixed. From chapter 17 each assessment has one worked-answer fold.
answer_counts={'R3-2.7':2,'R3-3.7':2,'R3-4.7':2,'R3-5.8':1,'R3-6.7':1,'R3-7.8':2,'R3-8.7':2,'R3-9.8':2,'R3-10.7':2,'R3-11.7':1,'R3-12.7':1,'R3-13.7':1,'R3-14.7':1,'R3-15.7':1,'R3-16.9':1}
curriculum=json.loads((root/'docs/education/curriculum-r3.json').read_text())
assessment_ids={l['id'] for l in curriculum['lessons'] if l.get('routeRole')=='assessment'}
new_lessons=[l for l in lessons if int(l['id'].split('-')[1].split('.')[0])>=17]
answer_counts.update({l['id']:1 for l in new_lessons if l['stable_id'] in assessment_ids})
assert {l['id'] for l in new_lessons if l.get('practice_count')}=={l['id'] for l in new_lessons if l['stable_id'] in assessment_ids}
with sync_playwright() as p:
    browser=p.chromium.launch(channel=os.getenv('R3_BROWSER_CHANNEL'))
    for width in (360,393,768,1280):
        page=browser.new_page(viewport={'width':width,'height':900})
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(url)
        assert f'R6・第1〜{len(chapter_files)}章 改訂候補' in page.locator('.brand').inner_text()
        page.locator('[data-track="python"]').click()
        for l in lessons:
            ident=l['id']
            print(f'Checking {width}px {ident}',flush=True)
            page.evaluate("(id)=>location.hash='#lesson/'+id",ident)
            page.wait_for_function("(title)=>document.querySelector('#lesson h1')?.textContent===title",arg=l['title'])
            assert page.locator('#lesson-prose').is_visible()
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2'),(width,ident)
            # F26: the prompt must remain visible while answer-only content is closed.

            folds=page.locator('#lesson-prose details[data-r7-answer]')
            assert folds.count()==answer_counts.get(ident,0),(ident,'answer fold count')
            if ident in answer_counts:
                prompts=page.locator('#lesson-prose pre.prediction')
                assert prompts.count() and all(x.is_visible() for x in prompts.all()),(ident,'prompt hidden')
                for fold in folds.all():
                    summary=fold.locator(':scope > summary')
                    contents=fold.locator(':scope > :not(summary)')
                    assert summary.is_visible() and contents.count()
                    assert all(not x.is_visible() for x in contents.all()),(ident,'answer exposed')
                    summary.click()
                    assert all(x.is_visible() for x in contents.all()),(ident,'answer cannot be opened')
                    assert all(x.is_visible() for x in prompts.all())
                    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2'),(width,ident,'answer overflow')
                    summary.click()
                    assert all(not x.is_visible() for x in contents.all())
            buttons=page.locator('#lesson-prose button[data-term]')
            assert buttons.count()==len(l['terms']),(ident,buttons.count(),l['terms'])
            assert [b.get_attribute('data-term') for b in buttons.all()]==l['terms'],(ident,'dictionary order or target mismatch')
            glossary=page.locator('#lesson-glossary button[data-term]')
            assert glossary.evaluate_all('(buttons)=>buttons.map(b=>b.dataset.term)')==l['terms'],ident
            before=page.evaluate('({...localStorage})')
            for i in range(buttons.count()) if width==393 else range(min(1,buttons.count())):
                key=l['terms'][i]
                target=buttons.nth(i)
                opened=[]
                closed=target.locator('xpath=ancestor::details[not(@open)]')
                while closed.count():
                    fold=closed.first.element_handle()
                    fold.query_selector('summary').click()
                    opened.append(fold)
                target.click()
                assert page.locator('#dictionary').is_visible()
                assert page.locator('#dict-body').get_by_text('この節での定義',exact=True).is_visible()
                assert page.locator('#dict-body .definition').text_content()==l['term_context'][key]['definition'],(ident,key)
                page.locator('#dict-body [data-dict-face="full"]').first.click()
                assert page.locator('#dict-body').get_by_text('分類・位置づけ',exact=True).is_visible()
                assert page.locator('#dict-body .definition').text_content()==terms[key]['definition'],(ident,key)
                assert page.locator('#dict-body .related button').evaluate_all('(buttons)=>buttons.map(b=>b.dataset.term)')==terms[key]['related'],(ident,key)
                page.locator('#dict-close').click()
                for fold in reversed(opened):fold.query_selector('summary').click()
            assert page.evaluate('({...localStorage})')==before,(ident,'dictionary changed storage')
            assert page.locator('main .exercise').count()==1+len(l['extra_questions'])
            for i,q in enumerate([l]+l['extra_questions']):
                item=page.locator('main .exercise').nth(i)
                assert item.locator('.question-text').text_content()==q['question'],(ident,i)
                assert item.locator('.question-requirement').text_content()==('必須' if q['required'] else '任意・飛ばしてよい'),(ident,i)
                assert item.locator('.answer-option').count()==len(q['options'])
                assert all(x.is_visible() for x in item.locator('.answer-option').all()),(ident,i,'choices hidden')
                assert item.locator('details.assessment-choices').count()==0
                codes=item.locator('.question-code code')
                assert codes.all_text_contents()==[x['code'] for x in q.get('question_code',[])],(ident,i,'code mismatch')
                for code in codes.all():
                    assert code.is_visible()
                    assert code.evaluate("(e)=>getComputedStyle(e).whiteSpace")=='pre'
                    assert code.locator('..').evaluate("(e)=>['auto','scroll'].includes(getComputedStyle(e).overflowX) || e.scrollWidth<=e.clientWidth")
            if l.get('practice_count'):
                assert page.locator('.chapter-assessment-guide').is_visible()
                exercises=page.locator('main .exercise')
                n=l['practice_count']
                assert exercises.nth(0).locator('h2').inner_text()=='復習 1'
                assert exercises.nth(n-1).locator('h2').inner_text()==f'復習 {n}'
                assert exercises.nth(n).locator('h2').inner_text()=='章末評価 1'
                assert exercises.last.locator('h2').inner_text()==f'章末評価 {len(l["extra_questions"])+1-n}'
                for q in l['extra_questions'][n-1:]:
                    for case in q.get('assessment_cases',[]):
                        assert case['code'] not in page.locator('#lesson-prose').inner_text()
                        assert not any(case['code'] in t for t in page.locator('#live-example option').all_inner_texts())
                assert all(not x for x in exercises.locator('.feedback').all_text_contents())
                if width==393:
                    q=l['extra_questions'][n-1]; opts=exercises.nth(n).locator('.answer-option')
                    wrong=next(i for i in range(len(q['options'])) if i!=q['correct'])
                    opts.nth(wrong).click();opts.nth(q['correct']).click()
                    key=l['id']+'/'+str(n)
                    rec=page.evaluate("(key)=>JSON.parse(localStorage.getItem('py-r6-candidate-v1-records')).answers[key]",key)
                    assert rec=={'status':'correct','first_status':'wrong','revision':q['revision']},rec
                    exercises.nth(n).locator(':scope > button').click()
                    rec=page.evaluate("(key)=>JSON.parse(localStorage.getItem('py-r6-candidate-v1-records')).answers[key]",key)
                    assert rec=={'status':'revealed','first_status':'wrong','revision':q['revision']},rec
            if width==393:
                for i,q in enumerate([l]+l['extra_questions']):
                    item=page.locator('main .exercise').nth(i)
                    opts=item.locator('.answer-option')
                    assert opts.count()==len(q['options'])==len(q['feedback'])
                    assert 0<=q['correct']<opts.count()
                    for j,reason in enumerate(q['feedback']):
                        assert reason.strip(),(ident,i,j)
                        opts.nth(j).click()
                        prefix='正解。' if j==q['correct'] else 'もう一度確認：'
                        expected=prefix+(reason if i else reason.removeprefix('正解。'))
                        assert page.locator('main .exercise').nth(i).locator('.feedback').text_content()==expected,(ident,i,j)
                        assert opts.evaluate_all('(buttons)=>buttons.map(b=>b.ariaPressed)')==['true' if k==j else 'false' for k in range(len(q['options']))],(ident,i,j)
                for svg in page.locator('#lesson-prose svg').all():
                    assert svg.get_attribute('aria-label')
                if l['terms']:
                    selected=page.locator('main .exercise .answer-option[aria-pressed="true"]')
                    choices=selected.evaluate_all('(bs)=>bs.map(b=>b.getAttribute("aria-labelledby"))')
                    storage=page.evaluate('({...localStorage})')
                    toggle=page.locator('details.lesson-glossary summary')
                    toggle.click()
                    for i,key in enumerate(l['terms']):
                        glossary.nth(i).click()
                        assert page.locator('#dict-body .definition').text_content()==l['term_context'][key]['definition'],(ident,key)
                        page.locator('#dict-close').click()
                    toggle.click()
                    assert selected.evaluate_all('(bs)=>bs.map(b=>b.getAttribute("aria-labelledby"))')==choices,ident
                    assert page.evaluate('({...localStorage})')==storage,ident
            if l['id']=='R3-1.4':
                for mode in ('対話モード','スクリプト実行'):
                    for code,answer in [('2 + 3','5'),('print(2 + 3)','5'),('print(4 * 6)','24')]:
                        page.locator('#mode').select_option(mode)
                        page.locator('#snippet').select_option(code)
                        page.locator('#run-code').click()
                        screen=page.locator('#visual').inner_text()
                        if mode=='対話モード':
                            assert '>>> '+code in screen and answer in screen
                        else:
                            assert 'calc.py' in screen and code in screen
                            if code=='2 + 3':
                                assert '出力なし' in screen or '何も' in screen
                            else:
                                assert answer in screen
            if l['id']=='R3-1.2':
                meaning=page.locator('#r7-meaning')
                for label,content in [('見出しなし','何についての数か不明'),('室温（℃）','21℃'),('商品数（個）','21個'),('年齢（歳）','21歳')]:
                    meaning.locator('select').select_option(label)
                    assert '21' in meaning.locator('#r7-record').inner_text()
                    assert content in meaning.locator('#r7-meaning-out').inner_text()
                flow=page.locator('#r7-flow')
                for noon,expected in [('24','3'),('27','6'),('21','0')]:
                    flow.locator('#r7-noon').select_option(noon)
                    display=flow.locator('#r7-display')
                    assert display.inner_text()==noon+' − 21'
                    assert 'まだ計算していない' in flow.locator('#r7-internal').inner_text()
                    flow.locator('#r7-next').click()
                    assert display.inner_text()==noon+' − 21'
                    assert '= '+expected in flow.locator('#r7-internal').inner_text()
                    flow.locator('#r7-next').click()
                    assert display.inner_text()==expected
                    assert flow.locator('#r7-next').is_disabled()
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
            if l['id']=='R3-1.5':
                page.locator('#price').select_option('120')
                page.locator('#method').select_option('いつも3個')
                page.locator('#qty').select_option('3')
                assert 'まだ実行していません' in page.locator('#visual').inner_text()
                page.locator('#test-run').click()
                assert '360円' in page.locator('#visual').inner_text()
                page.locator('#qty').select_option('4')
                assert 'まだ実行していません' in page.locator('#visual').inner_text()
                page.locator('#test-run').click()
                assert '480円' in page.locator('#visual').inner_text() and '360円' in page.locator('#visual').inner_text()
                page.locator('#method').select_option('入力した個数を掛ける')
                page.locator('#test-run').click()
                assert '120 * 4 = 480円' in page.locator('#visual').inner_text()
                page.locator('#price').select_option('200')
                page.locator('#test-run').click()
                assert '200 * 4 = 800円' in page.locator('#visual').inner_text()
            if l['id']=='R3-1.3':
                body=page.locator('#lesson-prose').inner_text()
                assert '広義の人工言語の一種' in body and 'エスペラント' in body
                assert body.index('広義の人工言語の一種') < body.index('自然言語の依頼とPythonの記述を比較する')
            if l['id'] in ('R3-1.6','R3-2.7'):
                folds=page.locator('#lesson-prose details')
                assert folds.count()>=2
                assert not folds.first.evaluate('(e)=>e.open')
                folds.first.locator('summary').click()
                assert folds.first.evaluate('(e)=>e.open')
            if l.get('trace'):
                rows=l['trace']['rows']
                for n in range(1,len(rows)):
                    page.locator('#pilot-next').click()
                    assert page.locator('#pilot-trace tbody tr').count()==n+1
                    assert page.locator('#pilot-trace tbody tr').last.locator('td').all_inner_texts()==rows[n]
                assert page.locator('#pilot-next').is_disabled()
                for n in range(len(rows)-2,-1,-1):
                    page.locator('#pilot-prev').click()
                    assert page.locator('#pilot-trace tbody tr').count()==n+1
                assert page.locator('#pilot-prev').is_disabled()
            if l['stable_id']=='input-convert':
                assert not any('入力付き例' in t for t in page.locator('#live-example option').all_inner_texts())
                assert '未対応' in page.locator('#lesson-prose').inner_text()
            if l['stable_id'] in ('state-check','function-check'):
                fold=page.locator('#lesson-prose details').first
                assert not fold.evaluate('(e)=>e.open')
                fold.locator('summary').click()
                assert fold.evaluate('(e)=>e.open')
            if l.get('r7_model'):
                model=page.locator('#r7-choice-model')
                for j,row in enumerate(l['r7_model']['rows']):
                    choice=model.locator(f'button[data-model-choice="{j}"]')
                    choice.click()
                    assert choice.get_attribute('aria-pressed')=='true', (l['id'],j,'selection')
                    assert model.locator('button[aria-pressed="true"]').count()==1
                    page.wait_for_function("(expected)=>document.querySelector('#r7-choice-model code')?.textContent===expected",arg=row['code'],timeout=2000)
                    code=model.locator('code')
                    assert code.is_visible()
                    assert code.text_content()==row['code'], (l['id'],j,repr(code.text_content()),repr(row['code']))
                    assert code.evaluate("(e)=>getComputedStyle(e).whiteSpace")=='pre'
                    assert model.locator('pre').evaluate("(e)=>['auto','scroll'].includes(getComputedStyle(e).overflowX) || e.scrollWidth<=e.clientWidth")
                    assert model.locator('.r7-model-text').text_content()==row['state'], (l['id'],j,'state')
                    out='画面出力：'+('改行1個' if row['stdout']=='\n' else '\n'+row['stdout'].rstrip('\n') if row['stdout'] else 'なし')
                    if row.get('error'):out+='\nエラー：'+row['error']
                    assert model.locator('output').is_visible()
                    assert model.locator('output').text_content()==out, (l['id'],j,'output')
                    assert model.locator('.r7-cells strong').count()==len(row.get('cells',[]))
                    for i,cell in enumerate(row.get('cells',[])):
                        box=model.locator('.r7-cells > div').nth(i)
                        assert box.locator('strong').inner_text()==cell['value']
                        assert ('取得' in box.inner_text())==cell['selected']
            if l['stable_id']=='name':
                model=page.locator('#r7-width')
                for w in ('8','10'):
                    model.locator('select').select_option(w)
                    assert model.locator('output').inner_text()==f'画面出力：\n{int(w)*5}\n{2*(int(w)+5)}\nwidth'
            if l['stable_id']=='input-convert':
                model=page.locator('#r7-fee-model')
                for s,v in [('3','400.0'),('4','300.0'),('0','なし'),('-2','-600.0'),('3.5','なし'),('abc','なし')]:
                    model.locator('select').select_option(s)
                    assert model.locator('output').inner_text()=='画面出力：'+v
                    assert ('ZeroDivisionError' if s=='0' else 'ValueError' if s in ('3.5','abc') else v) in model.locator('.r7-model-text').inner_text()
                    assert ('人数の仕様：適合' if s in ('3','4') else '人数の仕様：不適合') in model.locator('.r7-model-text').inner_text()
            if l['stable_id']=='call':
                model=page.locator('#r7-call-model')
                for s,n in [('cat',3),('apple',5),('banana',6)]:
                    model.locator('select').select_option(s)
                    assert '未評価' in model.locator('output').inner_text()
                    model.locator('button').click()
                    assert str(n) in model.locator('.r7-model-text').inner_text()
                    assert '画面出力：なし' in model.locator('output').inner_text()
                    model.locator('button').click()
                    assert f'画面出力：{n}' in model.locator('output').inner_text()
                    assert 'None' in model.locator('output').inner_text()
            if l['stable_id']=='rebind':
                model=page.locator('#r7-rebind-stage')
                for s,v in [('右辺評価前','x → 3、右辺：未評価'),('右辺評価直後','x → 3、右辺：4'),('代入完了','x → 4、右辺：4')]:
                    model.locator('select').select_option(s)
                    assert model.locator('.r7-model-text').inner_text()==v
            if l['stable_id']=='statement':
                model=page.locator('#r7-line-model')
                for s,v in [('括弧内で改行','物理行3・論理行1・代入文1'),('セミコロンで区切る','物理行1・論理行1・代入文2')]:
                    model.locator('select').select_option(s)
                    assert model.locator('.r7-model-text').inner_text()==v
            if l['stable_id']=='unbound':
                model=page.locator('#r7-name-status')
                for s,v in [('未設定','NameError'),('None','画面出力：None'),('0','画面出力：0'),('空文字列','改行1個')]:
                    model.locator('select').select_option(s)
                    assert v in model.locator('output').inner_text()
            if l['stable_id']=='return-value':
                model=page.locator('#r7-return-model')
                for s,v in [('abs(-3)','整数3'),('print(3)','None')]:
                    model.locator('select').select_option(s)
                    assert v in model.locator('.r7-model-text').inner_text()
            if l['stable_id']=='operator':
                model=page.locator('#r7-operator-model')
                for op,result in [('+','13'),('-','3'),('*','40')]:
                    model.locator('select').select_option(op)
                    assert model.locator('output').inner_text()==f'8 {op} 5 → {result}'
            if l['stable_id']=='arith':
                model=page.locator('#r7-packing')
                for n in (0,4,12,17,23):
                    model.locator('select').select_option(str(n))
                    assert model.locator('.r7-packed-box').count()==n//5
                    assert model.locator('.r7-leftover').count()==n%5
                    assert model.locator('output').inner_text()==f'{n} // 5 → {n//5}、{n} % 5 → {n%5}'
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
        page.locator('[data-track="archive"]').click()
        assert 'コンピュータ' in page.locator('h1').inner_text()
        page.locator('[data-track="math"]').click()
        assert '情報数学' in page.locator('.eyebrow').inner_text()
        page.locator('[data-track="python"]').click()
        page.locator('select[aria-label="学習状態"]').select_option('学習済')
        assert page.evaluate("localStorage.getItem('py-r6-candidate-v1-progress')!==null")
        assert page.evaluate("localStorage.getItem('py-v5-progress')===null")
        assert not errors,errors
        page.close()
    # Old candidate answer to the corrected question must not count as current.
    page=browser.new_page(viewport={'width':393,'height':900})
    page.goto(url)
    page.evaluate("""()=>localStorage.setItem('py-r6-candidate-v1-records', JSON.stringify({
      answers:{'R3-1.5/1':{status:'correct'},'R3-1.5/0':{status:'correct'}},
      last:'R3-1.5',legacyArchive:{'existing-history':{saved:true}}
    }))""")
    page.reload()
    page.evaluate("()=>location.hash='#lesson/R3-1.5'")
    page.wait_for_function("()=>document.querySelector('#lesson h1')?.textContent==='AIが作ったコードを何に照らして確かめるか'")
    get_records="()=>JSON.parse(localStorage.getItem('py-r6-candidate-v1-records'))"
    rec=page.evaluate(get_records)
    assert 'R3-1.5/1' not in rec['answers'],rec
    assert rec['answers']['R3-1.5/0']=={'status':'correct'},rec
    assert rec['legacyArchive']['existing-history']=={'saved':True},rec
    assert rec['legacyArchive']['r7:retired-answer:R3-1.5/1:unversioned:correct']['status']=='correct',rec
    exercise=page.locator('main .exercise').nth(1)
    assert '以前の回答は履歴として保存' in exercise.inner_text()
    q=next(l for l in lessons if l['stable_id']=='expect')['extra_questions'][0]
    exercise.locator('.answer-option').nth(q['correct']).click()
    rec=page.evaluate(get_records)
    assert rec['answers']['R3-1.5/1']=={'status':'correct','revision':'r7-c1-06'},rec
    page.reload()
    page.wait_for_function("()=>document.querySelector('#lesson h1')?.textContent==='AIが作ったコードを何に照らして確かめるか'")
    rec=page.evaluate(get_records)
    assert rec['answers']['R3-1.5/1']=={'status':'correct','revision':'r7-c1-06'},rec
    assert 'r7:retired-answer:R3-1.5/1:unversioned:correct' in rec['legacyArchive'],rec
    page.close()
    # F25: retire ambiguous or semantically revised answers without dropping historical first result.
    page=browser.new_page(viewport={'width':393,'height':900})
    page.goto(url)
    page.evaluate("""()=>localStorage.setItem('py-r6-candidate-v1-records',JSON.stringify({
      answers:{'R3-3.7/10':{status:'correct',first_status:'wrong',revision:'r7-c3-v1'},
               'R3-4.2/2':{status:'correct'},'R3-4.5/1':{status:'wrong'},'R3-2.2/2':{status:'correct'},
               'R3-3.7/11':{status:'correct',first_status:'correct',revision:'r7-c3-v1'}},
      last:'R3-3.7',legacyArchive:{'older-history':{saved:true}}
    }))""")
    page.reload()
    page.locator('#course-guide').wait_for(state='visible')
    rec=page.evaluate(get_records)
    assert rec['last']=='R3-3.7',rec
    for key in ('R3-3.7/10','R3-4.2/2','R3-4.5/1','R3-2.2/2'):
        assert key not in rec['answers'],rec
        assert any(x.startswith('r7:retired-answer:'+key+':') for x in rec['legacyArchive']),rec
    assert rec['legacyArchive']['r7:retired-answer:R3-3.7/10:r7-c3-v1:correct:wrong']['first_status']=='wrong',rec
    assert rec['legacyArchive']['older-history']=={'saved':True},rec
    assert rec['answers']['R3-3.7/11']['status']=='correct',rec
    page.reload()
    page.locator('#course-guide').wait_for(state='visible')
    assert page.evaluate(get_records)==rec
    page.evaluate("()=>location.hash='#lesson/R3-3.7'")
    l=next(l for l in lessons if l['stable_id']=='state-check')
    page.wait_for_function("(title)=>document.querySelector('#lesson h1')?.textContent===title",arg=l['title'])
    page.locator('main .exercise').nth(10).locator('.answer-option').nth(l['extra_questions'][9]['correct']).click()
    page.reload()
    page.wait_for_function("(title)=>document.querySelector('#lesson h1')?.textContent===title",arg=l['title'])
    rec=page.evaluate(get_records)
    assert rec['answers']['R3-3.7/10']=={'status':'correct','first_status':'correct','revision':'r7-c3-before-after-v2'},rec
    assert rec['legacyArchive']['r7:retired-answer:R3-3.7/10:r7-c3-v1:correct:wrong']['first_status']=='wrong',rec
    page.close()
    # First-attempt summary: a clean session, all statuses, retry, reload, actual import/export.
    page=browser.new_page(viewport={'width':393,'height':900},accept_downloads=True)
    page.on('dialog',lambda d:d.accept())
    page.goto(url)
    page.evaluate("()=>location.hash='#lesson/R3-1.6'")
    page.wait_for_function("()=>document.querySelector('#lesson h1')?.textContent==='第1章の読解・実行チェック'")
    l=next(l for l in lessons if l['stable_id']=='entry-check')
    def summary():
        page.locator('#records-open').click()
        s=page.locator('[data-assessment-summary="R3-1.6"]').inner_text()
        page.locator('#records-close').click()
        return s
    assert '正解 0/8・誤答 0・解答確認 0・未回答 8' in summary()
    exercises=page.locator('main .exercise')
    def choose(i,correct=True):
        ex=exercises.nth(i)
        q=l if i==0 else l['extra_questions'][i-1]
        j=q['correct'] if correct else next(j for j in range(len(q['options'])) if j!=q['correct'])
        ex.locator('.answer-option').nth(j).click()
    choose(0);choose(7,False);choose(7);choose(8);exercises.nth(9).locator(':scope > button').click()
    s=summary()
    assert '正解 1/8・誤答 1・解答確認 1・未回答 5' in s,s
    assert '章末評価 2/8 正解・復習 1/7 正解' in s,s
    page.reload();page.wait_for_function("()=>document.querySelector('#lesson h1')?.textContent==='第1章の読解・実行チェック'")
    assert summary()==s
    page.locator('#records-open').click()
    with page.expect_download() as dl:
        page.locator('#export-progress').click()
    exported=json.loads(Path(dl.value.path()).read_text())
    assert exported['answers']['R3-1.6/7']['first_status']=='wrong',exported
    # Old assessment answer and old C1-06 answer, current conflicting answer and unknown first.
    incoming={'format':exported['format'],'states':{},'answers':{
        'R3-1.6/7':{'status':'correct','first_status':'correct','revision':'r7-c1-09'},
        'R3-1.6/10':{'status':'correct','first_status':'wrong'},
        'R3-1.6/11':{'status':'correct','revision':'r7-c1-09'},
        'R3-1.5/1':{'status':'correct'},
        'R3-1.6/12':{'status':'revealed','first_status':'revealed','revision':'r7-c1-09'}
    },'legacyArchive':{'old-history':{'saved':True}}}
    page.locator('#progress-file').set_input_files({'name':'import.json','mimeType':'application/json','buffer':json.dumps(incoming).encode()})
    page.wait_for_function("()=>document.querySelector('#import-status')?.textContent==='読み込みました。'")
    rec=page.evaluate(get_records)
    assert rec['answers']['R3-1.6/7']['first_status']=='wrong',rec
    assert 'R3-1.6/10' not in rec['answers'],rec
    assert rec['legacyArchive']['r7:retired-answer:R3-1.6/10:unversioned:correct:wrong']['first_status']=='wrong',rec
    assert rec['legacyArchive']['r7:retired-answer:R3-1.5/1:unversioned:correct']['status']=='correct',rec
    assert rec['legacyArchive']['r7:import-conflict:R3-1.6/7:r7-c1-09:correct:correct']['first_status']=='correct',rec
    assert rec['legacyArchive']['old-history']=={'saved':True},rec
    assert rec['answers']['R3-1.6/11']['first_status']=='unknown',rec
    page.locator('#records-close').click()
    s=summary()
    assert '正解 1/8・誤答 1・解答確認 2・未回答 3・初回不明 1' in s,s
    assert '旧版回答履歴あり 1問' in s,s
    choose(11)
    assert page.evaluate(get_records)['answers']['R3-1.6/11']['first_status']=='unknown'
    page.reload();page.wait_for_function("()=>document.querySelector('#lesson h1')?.textContent==='第1章の読解・実行チェック'")
    assert summary()==s
    page.close()
    # Chapter 2 first-attempt summary: a clean session, all statuses, retry, reload, actual import/export.
    page=browser.new_page(viewport={'width':393,'height':900},accept_downloads=True)
    page.on('dialog',lambda d:d.accept())
    page.goto(url)
    page.evaluate("()=>location.hash='#lesson/R3-2.7'")
    page.wait_for_function("()=>document.querySelector('#lesson h1')?.textContent==='第2章の読解・予測・診断'")
    l=next(l for l in lessons if l['stable_id']=='value-check')
    def summary():
        page.locator('#records-open').click()
        s=page.locator('[data-assessment-summary="R3-2.7"]').inner_text()
        page.locator('#records-close').click()
        return s
    assert '正解 0/10・誤答 0・解答確認 0・未回答 10' in summary()
    exercises=page.locator('main .exercise')
    def choose(i,correct=True):
        ex=exercises.nth(i)
        q=l if i==0 else l['extra_questions'][i-1]
        j=q['correct'] if correct else next(j for j in range(len(q['options'])) if j!=q['correct'])
        ex.locator('.answer-option').nth(j).click()
    choose(0);choose(7,False);choose(7);choose(8);exercises.nth(9).locator(':scope > button').click()
    s=summary()
    assert '正解 1/10・誤答 1・解答確認 1・未回答 7' in s,s
    assert '章末評価 2/10 正解・復習 1/7 正解' in s,s
    page.reload();page.wait_for_function("()=>document.querySelector('#lesson h1')?.textContent==='第2章の読解・予測・診断'")
    assert summary()==s
    page.locator('#records-open').click()
    with page.expect_download() as dl:
        page.locator('#export-progress').click()
    exported=json.loads(Path(dl.value.path()).read_text())
    assert exported['answers']['R3-2.7/7']['first_status']=='wrong',exported
    # Old assessment answer and old C1-06 answer, current conflicting answer and unknown first.
    incoming={'format':exported['format'],'states':{},'answers':{
        'R3-2.7/7':{'status':'correct','first_status':'correct','revision':'r7-c2-v1'},
        'R3-2.7/10':{'status':'correct','first_status':'wrong'},
        'R3-2.7/11':{'status':'correct','revision':'r7-c2-v1'},
        'R3-2.7/12':{'status':'revealed','first_status':'revealed','revision':'r7-c2-v1'}
    },'legacyArchive':{'old-history':{'saved':True}}}
    page.locator('#progress-file').set_input_files({'name':'import.json','mimeType':'application/json','buffer':json.dumps(incoming).encode()})
    page.wait_for_function("()=>document.querySelector('#import-status')?.textContent==='読み込みました。'")
    rec=page.evaluate(get_records)
    assert rec['answers']['R3-2.7/7']['first_status']=='wrong',rec
    assert 'R3-2.7/10' not in rec['answers'],rec
    assert rec['legacyArchive']['r7:retired-answer:R3-2.7/10:unversioned:correct:wrong']['first_status']=='wrong',rec
    assert rec['legacyArchive']['r7:import-conflict:R3-2.7/7:r7-c2-v1:correct:correct']['first_status']=='correct',rec
    assert rec['legacyArchive']['old-history']=={'saved':True},rec
    assert rec['answers']['R3-2.7/11']['first_status']=='unknown',rec
    page.locator('#records-close').click()
    s=summary()
    assert '正解 1/10・誤答 1・解答確認 2・未回答 5・初回不明 1' in s,s
    assert '旧版回答履歴あり 1問' in s,s
    choose(11)
    assert page.evaluate(get_records)['answers']['R3-2.7/11']['first_status']=='unknown'
    page.reload();page.wait_for_function("()=>document.querySelector('#lesson h1')?.textContent==='第2章の読解・予測・診断'")
    assert summary()==s
    page.close()
    # F27: skipping or answering optional questions must not change the required score.
    for l in [x for x in lessons if x.get('practice_count')]:
        page=browser.new_page(viewport={'width':393,'height':900})
        page.goto(url)
        page.evaluate("(id)=>location.hash='#lesson/'+id",l['id'])
        page.wait_for_function("(title)=>document.querySelector('#lesson h1')?.textContent===title",arg=l['title'])
        qs=[l]+l['extra_questions']
        req=[i for i,q in enumerate(qs) if q.get('assessment') and q['required']]
        opt=[i for i,q in enumerate(qs) if q.get('assessment') and not q['required']]
        assert req and opt
        page.locator('.chapter-assessment-guide button').click()
        assert page.evaluate('location.hash')=='#lesson/'+l['id']
        def score():
            page.locator('#records-open').click()
            x=page.locator('[data-required-summary="'+l['id']+'"]').inner_text()
            y=page.locator('[data-optional-summary="'+l['id']+'"]').inner_text()
            page.locator('#records-close').click()
            return x,y
        for i in req:
            page.locator('main .exercise').nth(i).locator('.answer-option').nth(qs[i]['correct']).click()
        before,optional=score()
        assert '正解 '+str(len(req))+'/'+str(len(req)) in before and '未回答 0' in before,before
        assert '未回答 '+str(len(opt)) in optional,optional
        i=opt[0];page.locator('main .exercise').nth(i).locator('.answer-option').nth(next(j for j in range(len(qs[i]['options'])) if j!=qs[i]['correct'])).click()
        after,optional=score()
        assert after==before and '誤答 1' in optional,(before,after,optional)
        assert '任意章末評価（初回）' in optional and '任意章末評価（最新）' in optional,optional
        page.locator('main .exercise').nth(i).locator('.answer-option').nth(qs[i]['correct']).click()
        after,optional=score()
        first,latest=optional.split(' ｜ 任意章末評価（最新）：')
        assert after==before and '誤答 1' in first and '正解 1/'+str(len(opt)) in latest,(after,optional)
        page.locator('main .exercise').nth(i).locator(':scope > button').click()
        after,optional=score()
        first,latest=optional.split(' ｜ 任意章末評価（最新）：')
        assert after==before and '誤答 1' in first and '解答確認 1' in latest,(after,optional)
        page.reload()
        page.wait_for_function("(title)=>document.querySelector('#lesson h1')?.textContent===title",arg=l['title'])
        assert score()==(before,optional)
        if l!=lessons[-1]:
            page.locator('main footer button.primary').click()
        page.close()
    browser.close()
print(f'R6 browser check: all {len(lessons)} current pages at four widths, all contextual/full term cards and answers at 393px, trace states, comparison model, archive/math navigation and progress isolation.')
