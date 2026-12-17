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
                        # All page-level questions, all three choices: complete reasoning and exact recovery destination.
                        for section in range(1,7):
                            sid=f"R3-3.{section}"
                            page.evaluate("(id)=>go(lessons.findIndex(l=>l.id===id))",sid)
                            qs=page.evaluate("()=>[lessons[index],...lessons[index].extra_questions].map(q=>({feedback:q.feedback,correct:q.correct,options:q.options}))")
                            assert len(qs)==4
                            for i,qdata in enumerate(qs):
                                f=page.locator('#feedback' if i==0 else f'#extra-{i-1}')
                                card=f.locator('xpath=ancestor::section[contains(@class,"exercise")][1]')
                                assert page.locator(f'#recovery-links-{i}').count()==0
                                for j in range(3):
                                    card.locator('.answer-option').nth(j).click()
                                    assert qdata['feedback'][j] in f.text_content(),(sid,i,j)
                                    assert '正解：'+qdata['options'][qdata['correct']] in f.text_content()
                                    assert page.locator(f'#recovery-links-{i} button').count()==1
                                    assert sid.replace('R3-','') in page.locator(f'#recovery-links-{i} button').inner_text()
                                # Self-page review links should scroll to the relevant body without destroying answers.
                            page.locator('#recovery-links-3 button').first.click()
                            assert page.evaluate("lessons[index].id")==sid
                            assert page.locator('#lesson-prose').is_visible()
                            assert page.locator('#recovery-self-back').is_visible()
                            page.locator('#recovery-self-back').click()
                            assert qs[3]['feedback'][2] in page.locator('#extra-2').text_content()
                        print("PASS 24 page questions / 72 choice explanations and review links",width,flush=True)
                        page.evaluate("go(lessons.findIndex(l=>l.id==='R3-3.7'))")
                        for i in range(12):
                            f=page.locator('#feedback' if i==0 else f'#extra-{i-1}')
                            q=f.locator('xpath=ancestor::section[contains(@class,"exercise")][1]')
                            q.locator('.answer-option').first.click()
                            assert page.locator(f'#recovery-links-{i} button').count()>0,i
                        page.locator('#recovery-links-11 button').first.click()
                        page.locator('#recovery-back').click()
                        assert page.evaluate("lessons[index].id")=="R3-3.7"
                        if width==393:
                            assert page.locator('.course-switch').bounding_box()['height']<155
                    page.evaluate("go(lessons.findIndex(l=>l.id==='R3-3.1'))")
                page.screenshot(path=str(out/f"{file[:-5]}-{width}.png"),full_page=False)
                assert not errors,(file,width,errors)
                checks.append([file,width])
                ctx.close()
        browser.close()
    e['browser']={"status":"passed","checks":checks,"note":"representative routes and two widths, not full visual or human quality evaluation"}
    (out/'evidence.json').write_text(json.dumps(e,ensure_ascii=False,indent=2))
    print('PASS representative actual browser checks',checks,flush=True)
finally:
    server.shutdown();server.server_close();thread.join()
