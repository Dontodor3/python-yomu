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
                            if file=="recovery.html":assert '同じ数を複数の計算で使うとき' in page.locator('#lesson-prose').inner_text()
                        if id=="R3-3.4":
                            assert page.locator('#pilot-next').is_visible()
                            page.locator('#pilot-next').click()
                        if id=="R3-1.6" and file=="recovery.html":
                            assert page.locator('#recovery-links').count()==0
                            page.locator('.exercise:not(.extra-exercise) .answer-option').first.click()
                            assert page.locator('#recovery-links button').count()==2
                            page.locator('#recovery-links button').first.click()
                            assert page.locator('#recovery-back').is_visible()
                            page.locator('#recovery-back').click()
                            assert page.evaluate("lessons[index].id")=="R3-1.6"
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
