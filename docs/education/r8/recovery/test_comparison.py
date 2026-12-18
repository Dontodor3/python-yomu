from pathlib import Path
import json, functools, http.server, threading, sys
from playwright.sync_api import sync_playwright
out=Path(sys.argv[1]).resolve()
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(out)))
thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
base=f"http://127.0.0.1:{server.server_port}/"
e=json.loads((out/'evidence.json').read_text())
checks=[]
try:
    with sync_playwright() as p:
        browser=p.chromium.launch()
        for width in (393,1280):
            for file in ("public.html","r7.html","r8.html","recovery.html"):
                ctx=browser.new_context(viewport={"width":width,"height":900})
                page=ctx.new_page();errors=[];page.on("pageerror",lambda x:errors.append(str(x)))
                page.goto(base+file)
                if file=="r8.html":
                    page.evaluate("go('entry-run')")
                    assert page.locator('#page h1').is_visible()
                elif file=="public.html":
                    page.evaluate("go(0)")
                    assert page.locator('#lesson h1').is_visible()
                else:
                    for id in ("R3-1.1","R3-3.1","R3-3.4","R3-26.4","R3-1.6","R3-3.7"):
                        page.evaluate("(id)=>go(lessons.findIndex(l=>l.id===id))",id)
                        assert page.locator('#lesson h1').is_visible(),id
                        assert page.locator('#lesson-prose').inner_text().strip(),id
                        if id=="R3-3.1":
                            assert page.locator('#r7-width').is_visible()
                            assert page.locator('#r7-width button,#r7-width select').count()>0
                            if file=="recovery.html":assert '第3章の導入：計算結果を繰り返し利用する' in page.locator('#lesson-prose').inner_text()
                        if id=="R3-3.4":
                            assert page.locator('#pilot-next').is_visible()
                            page.locator('#pilot-next').click()
                        if id=="R3-1.6" and file=="recovery.html":
                            assert page.locator('#recovery-links-0').count()==0
                            page.locator('.exercise:not(.extra-exercise) .answer-option').first.click()
                            assert page.locator('#recovery-links-0 button').count()==2
                            page.locator('#recovery-links-0 button').first.click()
                            assert page.locator('#recovery-back').is_visible()
                            page.locator('#recovery-back').click()
                            assert page.evaluate("lessons[index].id")=="R3-1.6"
                    if file=="recovery.html":
                        for i in range(1,8):
                            sid=f"R3-3.{i}"
                            page.evaluate("(id)=>go(lessons.findIndex(l=>l.id===id))",sid)
                            assert page.locator('#lesson-prose').is_visible(),sid
                            # Existing code, figure, and interactive mount assets remain in the rendered DOM.
                            actual=page.evaluate("""()=>{const d=document.createElement('div');d.innerHTML=lessons[index].body;const sel='pre,figure,[data-reviewed-term],div[id]';return [...d.querySelectorAll(sel)].map(x=>[x.tagName,x.id,x.getAttribute('data-reviewed-term'),x.tagName==='PRE'?x.textContent:null])}""")
                            visible=page.evaluate("""()=>[...document.querySelectorAll('#lesson-prose pre,#lesson-prose figure,#lesson-prose [data-reviewed-term],#lesson-prose div[id]')].map(x=>[x.tagName,x.id,x.getAttribute('data-reviewed-term'),x.tagName==='PRE'?x.textContent:null])""")
                            # Inline term rendering may change element tags; compare non-term static assets separately.
                            for a in actual:
                                if not a[2] and a[0] in ('PRE','FIGURE'):assert a in visible,(sid,a)
                        # Enumerate all main, additional and chapter-end questions from the independent data.
                        n_questions=n_choices=n_routes=0
                        def view_answers():
                            return page.evaluate("""()=>[...document.querySelectorAll('main .exercise')].map(c=>({text:c.querySelector('.feedback').textContent,pressed:[...c.querySelectorAll('.answer-option')].map(b=>b.getAttribute('aria-pressed'))}))""")
                        def answer_records():
                            return page.evaluate("()=>JSON.stringify(records)")
                        for section in range(1,8):
                            sid=f"R3-3.{section}"
                            page.evaluate("(id)=>go(lessons.findIndex(l=>l.id===id))",sid)
                            qs=page.evaluate("()=>[lessons[index],...lessons[index].extra_questions].map(q=>({feedback:q.feedback,correct:q.correct,options:q.options,assessment:!!q.assessment}))")
                            assert len(qs)==(12 if section==7 else 4)
                            # Fresh section: no revealed answers or review links before answering.
                            assert page.locator('[id^="recovery-links-"]').count()==0
                            for i,qdata in enumerate(qs):
                                f=page.locator('#feedback' if i==0 else f'#extra-{i-1}')
                                card=f.locator('xpath=ancestor::section[contains(@class,"exercise")][1]')
                                opts=card.locator('.answer-option')
                                assert opts.count()==len(qdata['options'])==3
                                n_questions+=1
                                for j in range(len(qdata['options'])):
                                    opts.nth(j).click()
                                    actual=f.text_content()
                                    assert qdata['feedback'][j] in actual,(sid,i,j)
                                    assert '正解：'+qdata['options'][qdata['correct']] in actual
                                    assert '考え方：' in actual
                                    assert ('選んだ答えについて：' in actual)==(j!=qdata['correct'])
                                    assert opts.nth(j).get_attribute('aria-pressed')=='true'
                                    assert page.locator(f'#recovery-links-{i} button').count()>0
                                    if qdata['assessment']:
                                        record=page.evaluate("(key)=>records[key]",f"{sid}/{i}")
                                        assert record['first_status']==('correct' if qdata['correct']==0 else 'wrong'),(sid,i,record)
                                    n_choices+=1
                                # Exercise the answer-reveal control as well as an incorrect choice.
                                # Preserve the revealed/selected distinction and first-attempt status.
                                if i%2==0:
                                    card.locator(':scope > button').click()
                                    assert page.evaluate("(key)=>records[key].status",f"{sid}/{i}")=='revealed'
                                    assert '正解：' in f.text_content()
                                else:
                                    opts.nth((qdata['correct']+1)%3).click()
                                    assert page.evaluate("(key)=>records[key].status",f"{sid}/{i}")=='wrong'
                                links=page.locator(f'#recovery-links-{i} button')
                                destinations=[links.nth(j).inner_text() for j in range(links.count())]
                                for j,destination in enumerate(destinations):
                                    before=view_answers()
                                    rec_before=answer_records()
                                    target="R3-"+destination.split()[0]
                                    links.nth(j).click()
                                    assert page.evaluate("lessons[index].id")==target,(sid,i,j,target)
                                    assert page.locator('#lesson h1').inner_text()==destination.split(' ',1)[1]
                                    assert page.locator('#lesson-prose').is_visible()
                                    ret=page.locator('#recovery-self-back' if target==sid else '#recovery-back')
                                    assert ret.is_visible()
                                    ret.click()
                                    assert page.evaluate("lessons[index].id")==sid
                                    assert view_answers()==before,(sid,i,j,'answer display not retained')
                                    assert answer_records()==rec_before,(sid,i,j,'answer record changed on review')
                                    assert page.evaluate("document.activeElement.matches('.answer-option[aria-pressed=true]')")
                                    n_routes+=1
                            # Verify all 3 worked-example answer sections remain collapsed until opened.
                            if section==7:
                                prose=page.locator('#lesson-prose')
                                assert prose.locator('pre.prediction').count()==3
                                details=prose.locator('details.chapter3-layer')
                                assert details.count()==5
                                for i in range(details.count()):
                                    d=details.nth(i)
                                    assert d.get_attribute('open') is None
                                    d.locator(':scope > summary').click()
                                    assert d.get_attribute('open') is not None
                                    d.locator(':scope > summary').click()
                        assert (n_questions,n_choices)==(36,108)
                        print("PASS 36 questions / 108 choices /",n_routes,"review links and exact answer/record restoration",width,flush=True)
                        # Nested review: chapter-end -> target -> same section -> target -> original.
                        page.evaluate("go(lessons.findIndex(l=>l.id==='R3-3.7'))")
                        page.locator('.exercise').first.locator('.answer-option').first.click()
                        original=view_answers()
                        page.locator('#recovery-links-0 button').first.click()
                        page.locator('.exercise').first.locator('.answer-option').first.click()
                        intermediate=view_answers()
                        page.locator('#recovery-links-0 button').first.click()
                        page.locator('#recovery-self-back').click()
                        assert view_answers()==intermediate
                        page.locator('#recovery-back').click()
                        assert view_answers()==original
                        print("PASS nested review return and three worked-example disclosure checks",width,flush=True)
                        if width==393:
                            assert page.locator('.course-switch').bounding_box()['height']<155
                    page.evaluate("go(lessons.findIndex(l=>l.id==='R3-3.1'))")
                page.screenshot(path=str(out/f"{file[:-5]}-{width}.png"),full_page=False)
                assert not errors,(file,width,errors)
                checks.append([file,width])
                ctx.close()

        # Controlled comparison: fresh context, exact section titles (old captures ended on 3.1).
        # Public v13.23 has no deployment section; do not label an unrelated page as equivalent.
        visual=[]
        pages=[("public.html","entry","1.1","コンピュータは何をするのか"),
               ("r7.html","entry","R3-1.1","コードを実行すると何が起こるか"),
               ("r8.html","entry","entry-run","1.1　コンピュータに仕事を指定する"),
               ("recovery.html","entry","R3-1.1","コードを実行すると何が起こるか"),
               ("r7.html","deploy","R3-26.4","開発したものを利用できる場所へ置く"),
               ("r8.html","deploy","deploy","12.1　成果物・実行環境・利用者"),
               ("recovery.html","deploy","R3-26.4","開発したものを利用できる場所へ置く")]
        for width in (393,1280):
            for file,target,sid,title in pages:
                ctx=browser.new_context(viewport={"width":width,"height":900})
                page=ctx.new_page();errors=[];page.on("pageerror",lambda x:errors.append(str(x)))
                is_r8=file=="r8.html"
                page.goto(base+file+("" if is_r8 else "#lesson/"+sid))
                if is_r8:
                    # Use actual menu controls, not a renamed screenshot of another page.
                    if width==393 and not page.locator('#toc').is_visible():page.locator('#menu').click()
                    page.locator('#search').fill(title.split("　")[-1])
                    page.locator('[data-page="'+sid+'"]').click()
                h=page.locator('#page h1' if is_r8 else '#lesson h1')
                h.wait_for()
                assert h.inner_text()==title,(file,target,h.inner_text(),title)
                if not is_r8:assert page.evaluate("lessons[index].id")==sid
                else:assert page.evaluate("current")==sid
                prose=page.locator('#page' if is_r8 else '#lesson-prose')
                assert prose.is_visible()
                page.evaluate("window.scrollTo(0,0)")
                page.wait_for_function("window.scrollY===0")
                prefix=f"{file[:-5]}-{target}-{width}"
                page.screenshot(path=str(out/f"{prefix}-top.png"),animations="disabled")
                assert h.inner_text()==title
                first_code=page.locator('#page .example-code' if is_r8 else '#lesson-prose pre')
                code_y=None
                if first_code.count():
                    code_y=round(first_code.first.evaluate("e=>e.getBoundingClientRect().top+scrollY"))
                top=round(h.evaluate("e=>e.getBoundingClientRect().top+scrollY"))
                visual.append({"file":file,"target":target,"id":sid,"title":title,"width":width,
                               "heading_y":top,"first_code_y":code_y,"top_capture":prefix+"-top.png"})
                if target=="deploy":
                    # Compare the mechanism/observed-response explanations, not unrelated intros.
                    detail=prose.get_by_text("配備後に何を確かめるのか" if is_r8 else "公開条件の模擬判定",exact=True)
                    detail.evaluate("e=>e.scrollIntoView({block:'start'})")
                    page.screenshot(path=str(out/f"{prefix}-mechanism.png"),animations="disabled")
                    assert h.inner_text()==title
                if file=="recovery.html":
                    # All representative questions, including optional and the five-choice item.
                    qs=page.evaluate("()=>[lessons[index],...lessons[index].extra_questions].map(q=>({feedback:q.feedback,correct:q.correct,options:q.options,required:q.required}))")
                    assert len(qs)==(8 if target=="entry" else 3)
                    assert sum(q["required"] for q in qs)==(5 if target=="entry" else 3)
                    def displayed():
                        return page.evaluate("""()=>[...document.querySelectorAll('main .exercise')].map(c=>({text:c.querySelector('.feedback').textContent,pressed:[...c.querySelectorAll('.answer-option')].map(b=>b.getAttribute('aria-pressed'))}))""")
                    n=routes=0
                    assert page.locator('[id^="recovery-links-"]').count()==0
                    for i,q in enumerate(qs):
                        f=page.locator('#feedback' if i==0 else f'#extra-{i-1}')
                        card=f.locator('xpath=ancestor::section[contains(@class,"exercise")][1]')
                        opts=card.locator('.answer-option')
                        assert opts.count()==len(q["options"])
                        for j,opt in enumerate(q["options"]):
                            opts.nth(j).click()
                            assert q["feedback"][j] in f.text_content()
                            assert '正解：'+q["options"][q["correct"]] in f.text_content()
                            assert '考え方：' in f.text_content()
                            assert ('選んだ答えについて：' in f.text_content())==(j!=q["correct"])
                            assert opts.nth(j).get_attribute('aria-pressed')=='true'
                            n+=1
                        if i==0:
                            opts.nth((q["correct"]+1)%len(q["options"])).click()
                            card.evaluate("e=>e.scrollIntoView({block:'start'})")
                            page.screenshot(path=str(out/f"{prefix}-feedback.png"),animations="disabled")
                        # Check every actual review destination, including other-section returns.
                        links=page.locator(f'#recovery-links-{i} button')
                        assert links.count()>0
                        for j in range(links.count()):
                            before=displayed(); rec=page.evaluate("JSON.stringify(records)")
                            destination=links.nth(j).inner_text()
                            destid="R3-"+destination.split()[0]
                            links.nth(j).click()
                            assert page.evaluate("lessons[index].id")==destid
                            assert page.locator('#lesson h1').inner_text()==destination.split(' ',1)[1]
                            page.locator('#recovery-self-back' if destid==sid else '#recovery-back').click()
                            assert page.evaluate("lessons[index].id")==sid
                            assert displayed()==before
                            assert page.evaluate("JSON.stringify(records)")==rec
                            assert page.evaluate("document.activeElement.matches('.answer-option[aria-pressed=true]')")
                            routes+=1
                    assert n==(26 if target=="entry" else 9)
                    assert routes==(9 if target=="entry" else 4)
                    assert page.locator('.brand').inner_text()=="Pythonを読む ｜ 回復試読版"
                    print(f"PASS {target}: {len(qs)} questions / {n} choices / {routes} review routes at {width}",flush=True)
                assert not errors,(file,target,errors)
                ctx.close()
        # Actual local HTTP observation for the educational example, only loopback.
        import tempfile, urllib.request
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for folder,version in (("trial","v2"),("production-model","v1")):
                (root/folder).mkdir()
                (root/folder/"version.json").write_text(json.dumps({"version":version},separators=(",",":")))
            fixture=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=tmp))
            th=threading.Thread(target=fixture.serve_forever,daemon=True);th.start()
            observed={}
            try:
                for folder,expected in (("trial","v2"),("production-model","v1")):
                    with urllib.request.urlopen(f"http://127.0.0.1:{fixture.server_port}/{folder}/version.json",timeout=5) as response:
                        received=json.loads(response.read())
                        assert response.status==200 and received=={"version":expected}
                        observed[folder]={"status":response.status,"body":received}
            finally:fixture.shutdown();fixture.server_close();th.join()
        e["controlled_representatives"]={"screens":visual,"public_deploy":"no corresponding section in pinned public source","local_http_observation":observed}
        print("PASS controlled representative captures",len(visual),"and isolated static HTTP observations",observed,flush=True)
        for w in (393,1280):
            page=browser.new_page(viewport={"width":w,"height":900})
            errors=[];page.on("pageerror",lambda x:errors.append(str(x)))
            page.goto(base+"trial.html")
            assert '計算に使う二つの数を電卓に伝えています' in page.locator('#lesson-prose').inner_text()
            print('cards',w,page.evaluate("""()=>{
              let keys=Object.keys(terms), body=document.querySelector('#dict-body');
              for(let k of keys){
                openDict(k,lessons[0].id);
                let html=body.innerHTML;
                if(!body.querySelector('.definition')?.textContent.trim())throw Error(k);
                openDict(k,null);
                if(html!==body.innerHTML)throw Error(k);
              }
              return keys.length;
            }"""))
            page.locator('#dict-close').click()
            details=json.loads(Path(__file__).with_name('part1-details.json').read_text())
            for k,content in details.items():
                page.evaluate("k=>openDict(k,lessons[index].id)",k)
                page.locator('#dict-body [data-dict-face="full"]').click()
                assert page.locator('#dict-body .explain-text').text_content()==content.replace(chr(96),'')
                page.locator('#dict-close').click()
            print("PASS detailed cards",len(details),w,flush=True)
            page.evaluate("openDict('input',lessons[index].id)")
            b=page.locator('#dict-body')
            assert '二つの数と計算の指示' in b.inner_text()
            b.locator('[data-dict-face="full"]').click()
            assert '分類・位置づけ' in b.inner_text()
            b.locator('[data-term]').first.click()
            page.locator('#dict-back').click()
            b.locator('[data-dict-face="brief"]').click()
            assert '二つの数と計算の指示' in b.inner_text()
            page.locator('#dict-close').click()
            assert page.locator("#h1bar").count()==0
            assert page.evaluate("lessons[index].id")=="R3-1.1"
            for sid,count in [("R3-1.2",6),("R3-1.3",4),("R3-1.4",4),("R3-1.5",5),("R3-1.6",15)]:
                page.locator('button[onclick="go(index+1)"]').first.click()
                assert page.evaluate("lessons[index].id")==sid
                for i in range(count):
                    f=page.locator('#feedback' if i==0 else f'#extra-{i-1}')
                    opts=f.locator('xpath=ancestor::section[contains(@class,"exercise")][1]').locator('.answer-option')
                    q=page.evaluate("i=>[lessons[index], ...lessons[index].extra_questions][i]",i)
                    assert opts.count()==len(q['options'])
                    for j in range(opts.count()):
                        opts.nth(j).click()
                        assert q['feedback'][j] in f.text_content()
                        assert q['feedback'][q['correct']] in f.text_content()
                        assert ('選んだ答えについて：' in f.text_content())==(j!=q['correct'])
                        assert page.locator(f'#recovery-links-{i} button').count()==(2 if sid=='R3-1.6' and i==0 else 1)
                    if sid in ('R3-1.4','R3-1.5','R3-1.6'):
                        for link in page.locator(f'#recovery-links-{i} button').all():
                            before=page.evaluate("JSON.stringify(records)")
                            shown=f.text_content()
                            link.click()
                            page.locator('#recovery-back' if sid=='R3-1.6' else '#recovery-self-back').click()
                            assert page.evaluate('lessons[index].id')==sid and f.text_content()==shown
                            assert page.evaluate("JSON.stringify(records)")==before
            print("PASS 1.4–1.6 review returns",w,flush=True)
            page.evaluate("go(lessons.findIndex(l=>l.id==='R3-3.4'))")
            assert page.locator('svg[aria-label="名前aとbが同じ整数3を参照"]').first.is_visible()
            assert not errors,errors
            page.close()
            print("PASS H1 trial",w,flush=True)
        batch=json.loads(Path(__file__).with_name('batch-feedback.json').read_text())
        for width in (393,1280):
            page=browser.new_page(viewport={"width":width,"height":900})
            page.goto(base+"trial.html")
            counts=page.evaluate("""async()=>{
              let body=0,questions=0,examples=0;
              function check(g){
                let button=g.querySelector(':scope > summary');
                if(!button||!g.querySelector('p'))throw Error('missing line explanation');
                let old=g.open;button.click();if(g.open===old)throw Error('open');button.click();
                if(g.open!==old)throw Error('restore');
              }
              for(let j=0;j<27;j++){
                go(j);
                const l=lessons[j], qs=[l,...l.extra_questions];
                for(const g of document.querySelectorAll('#lesson-prose details.line-guide')){check(g);body++}
                if(document.querySelector('[data-lines]'))throw Error('premature explanation');
                for(const [i,q] of qs.entries()){
                  let n=(q.question_code||[]).filter(a=>a.code.includes(String.fromCharCode(10))).length;
                  if(!n)continue;
                  document.getElementById(i?'extra-'+(i-1):'feedback').closest('.exercise').querySelector('.answer-option').click();
                  await new Promise(r=>setTimeout(r,0));
                  const guides=document.querySelectorAll('[data-lines="'+i+'"] details.line-guide');
                  if(guides.length!==n)throw Error('line guides '+j+' '+i+' '+guides.length);
                  for(const g of guides)check(g);
                  questions++;examples+=n;
                }
              }
              return [body,questions,examples];
            }""")
            assert counts==[84,48,49],counts
            print("PASS line guide controls",width,counts,flush=True)
            page.close()
            page=browser.new_page(viewport={"width":width,"height":900})
            page.goto(base+"trial.html")
            count=0
            for stable in batch:
                page.evaluate("s=>go(lessons.findIndex(l=>l.stable_id===s))",stable)
                qs=page.evaluate("()=>[lessons[index],...lessons[index].extra_questions]")
                for i,q in enumerate(qs):
                    fb=page.locator('#feedback' if i==0 else f'#extra-{i-1}')
                    card=fb.locator('xpath=ancestor::section[contains(@class,"exercise")][1]')
                    for j in range(len(q['options'])):
                        card.locator('.answer-option').nth(j).click()
                        assert q['feedback'][q['correct']] in fb.text_content()
                        assert ('選んだ答えについて：' in fb.text_content())==(j!=q['correct'])
                        count+=1
                    before=page.evaluate("JSON.stringify(records)")
                    text=fb.text_content()
                    page.locator(f'#recovery-links-{i} button').first.click()
                    page.locator('#recovery-self-back').click()
                    assert fb.text_content()==text and page.evaluate("JSON.stringify(records)")==before
            assert count==284
            print("PASS batch 95 questions / 284 choices and review returns",width,flush=True)
            # Representative chapter-end answers and review journeys for new chapters.
            for stable,i,target in [
                ("control-check",2,"short-circuit"),
                ("representation-check",5,"encoding"),
                ("sequence-check",2,"method"),
                ("structure-check",5,"dict-walk"),
                ("loop-check",4,"accumulate"),
            ]:
                page.evaluate("s=>go(lessons.findIndex(l=>l.stable_id===s))",stable)
                q=page.evaluate("i=>[lessons[index],...lessons[index].extra_questions][i]",i)
                fb=page.locator('#feedback' if i==0 else f'#extra-{i-1}')
                card=fb.locator('xpath=ancestor::section[contains(@class,"exercise")][1]')
                for j in range(len(q['options'])):
                    card.locator('.answer-option').nth(j).click()
                    assert q['feedback'][q['correct']] in fb.text_content()
                    assert q['feedback'][j] in fb.text_content()
                before=page.evaluate("JSON.stringify(records)")
                shown=fb.text_content()
                page.locator(f'#recovery-links-{i} button').first.click()
                assert page.evaluate("lessons[index].stable_id")==target
                page.locator('#recovery-back').click()
                assert page.evaluate("lessons[index].stable_id")==stable
                assert fb.text_content()==shown and page.evaluate("JSON.stringify(records)")==before
            print("PASS A05–08 representative answer and review round trips",width,flush=True)

            page.close()
        browser.close()
    e['browser']={"status":"passed","checks":checks,"note":"representative routes and two widths, not full visual or human quality evaluation"}
    (out/'evidence.json').write_text(json.dumps(e,ensure_ascii=False,indent=2))
    print('PASS representative actual browser checks',checks,flush=True)
finally:
    server.shutdown();server.server_close();thread.join()
