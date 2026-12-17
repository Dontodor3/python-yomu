"""Build isolated comparison from pinned old renderer + insertions; never edit checked-in product."""
from pathlib import Path
import json, re, copy, subprocess, sys, hashlib, html, shutil
ROOT=Path(__file__).resolve().parents[4]
HERE=Path(__file__).resolve().parent
SOURCE="cbfe88b3b37b0dec5281a5292a8288455d9d1ab6"
PUBLIC="0a096090599ebfc47fd1119dc6e3e11d6d945383"
PREVIOUS=json.loads((HERE/"representative-patches.json").read_text())
PATCH=json.loads((HERE/"chapter3-revision.json").read_text())
assert PATCH["source"]==SOURCE and PATCH["mode"]=="local-edit"
# Preserve the prior representative additions outside chapter 3.
PATCH["insertions"]=[x for x in PREVIOUS["insertions"] if x["id"] in ("run","deploy")]+PATCH["insertions"]
PATCH["feedback"]=[x for x in PREVIOUS["feedback"] if x["id"]=="entry-check"]+PATCH["feedback"]
def data(s,k):
    m=re.search(r'(<script type="application/json" id="'+k+r'">)(.*?)(</script>)',s,re.S)
    assert m,k
    return m,json.loads(m[2])
def encode(v):return json.dumps(v,ensure_ascii=False).replace("</script","<\\/script")
def sha(x):return hashlib.sha256(x.encode()).hexdigest()
def expected(base,patch):
    out=copy.deepcopy(base)
    by={l.get("stable_id"):l for l in out if l.get("stable_id")}
    def plain(s):return re.sub(r'\s+','',html.unescape(re.sub(r'<[^>]+>','',s)))
    def assets(s):
        return (re.findall(r'data-reviewed-term="([^"]+)"',s),
                re.findall(r'<(?:pre|figure|svg|details)\b.*?</(?:pre|figure|svg|details)>',s,re.S),
                re.findall(r'<div[^>]*\bid="[^"]+"[^>]*>',s))
    for p in patch["replacements"]:
        assert set(p)=={"id","old","html","reason","retained"}
        assert p["reason"].strip() and p["retained"].strip()
        l=by[p["id"]];a=p["old"];z=p["html"]
        assert a and l["body"].count(a)==1 and z.strip()
        assert len(plain(z))>=len(plain(a)),("local compression",p["id"])
        assert assets(a)==assets(z),("changed educational asset or term",p["id"])
        assert not re.search(r'<(?:script|style|iframe|object|link)\b|\b(?:hidden|style|on\w+)\s*=',z,re.I)
        l["body"]=l["body"].replace(a,z,1)
    # All other text edits must be exact anchored insertions.
    for p in patch["insertions"]:
        assert set(p)=={"id","anchor","html","reason"} and p["reason"].strip()
        l=by[p["id"]];a=p["anchor"]
        assert a and l["body"].count(a)==1 and p["html"].strip()
        assert not re.search(r'<(?:script|style|iframe|object|link)\b|(?:hidden|display\s*:\s*none|data-reviewed-term\s*=|on\w+\s*=)',p["html"],re.I),p
        l["body"]=l["body"].replace(a,p["html"]+a,1)
    for p in patch["feedback"]:
        assert set(p) in ({"id","index","add","review"},{"id","index","replace","review","reason"})
        l=by[p["id"]];i=p["index"]
        assert 0<=i<=len(l.get("extra_questions",[]))
        l=l if i==0 else l["extra_questions"][i-1]
        assert p["review"] and all(any(t["id"]==sid for t in out) for sid in p["review"])
        if "replace" in p:
            assert p["reason"].strip()
            assert len(p["replace"])==len(l["feedback"])==len(l["options"])
            assert all(x.strip() for x in p["replace"])
            assert all(len(x)>=len(y) for x,y in zip(p["replace"],l["feedback"]))
            correct=l["correct"]
            common=p["replace"][correct]
            assert all(common in x for x in p["replace"]), "All answers must include correct reasoning"
            l["feedback"]=["正解："+l["options"][correct]+"\n\n"+x for x in p["replace"]]
        else:
            assert len(p["add"])==len(l["feedback"])
            assert all(x.strip() for x in p["add"])
            l["feedback"]=[a+" "+b for a,b in zip(l["feedback"],p["add"])]
    return out
def verify(base,candidate,patch):
    assert candidate==expected(base,patch),"Unauthorized deletion, rewrite, added/removed item or asset change"
    # Explicit adversarial tests run against the same gate.
def selftest(base,cand):
    verify(base,cand,PATCH)
    for mutation in ("body","remove","figure","feedback","question","terms"):
        x=copy.deepcopy(cand)
        l=next(l for l in x if l.get("stable_id")=="name")
        if mutation=="body":l["body"]="short summary"
        elif mutation=="remove":x.remove(l)
        elif mutation=="figure":l["body"]=re.sub(r"<figure.*?</figure>","",l["body"],flags=re.S)
        elif mutation=="feedback":l["feedback"][0]="short"
        elif mutation=="question":l["question"]="changed"
        else:l["terms"]=[]
        try:verify(base,x,PATCH)
        except AssertionError:pass
        else:raise AssertionError("undetected "+mutation)
    print("PASS six destructive mutations rejected",flush=True)
def worktree(path,ref):
    subprocess.run(["git","worktree","add","--detach",str(path),ref],cwd=ROOT,check=True)
def run_build(path,script):
    subprocess.run([sys.executable,script],cwd=path,check=True,timeout=480)
def main():
    import tempfile
    out=Path(sys.argv[1]).resolve();out.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        old=Path(tmp)/"r7";public=Path(tmp)/"public"
        worktree(old,SOURCE);worktree(public,PUBLIC)
        try:
            run_build(old,"scripts/build_redesign_r3.py")
            original=(old/"r3-build/index.html").read_text()
            m,base=data(original,"data")
            # Verify the renderer data is the exact original authored body/fields.
            src=[l for i in range(1,29) for l in json.loads((old/f"src/redesign-r3/chapter{i}.json").read_text())]
            assert len(src)==202
            for a,b in zip(src,base[:202]):
                assert a["body"]==b["body"] and all(a[k]==b[k] for k in a if k!="examples"),a["id"]
            cand=expected(base,PATCH);selftest(base,cand)
            result=original[:m.start(2)]+encode(cand)+original[m.end(2):]
            # Keep the original UI/CSS/JS and all other embedded assets byte-identical.
            n,rendered=data(result,"data");verify(base,rendered,PATCH)
            assert original[:m.start(2)]==result[:n.start(2)] and original[m.end(2):]==result[n.end(2):]
            for k in ("term-data","runner-data","chapter3-demos"):
                assert data(original,k)[1]==data(result,k)[1],k
            # Recovery links only on revealed feedback, not before answering.
            review={next(l["id"] for l in base if l.get("stable_id")==p["id"])+"/"+str(p["index"]):p["review"] for p in PATCH["feedback"]}
            addon="""<script>
(()=>{const targets=REVIEW;let back=null;
function draw(){
const l=lessons[index];if(!l)return;
for(const [k,ids] of Object.entries(targets)){
if(!k.startsWith(l.id+'/'))continue;
const i=Number(k.split('/')[1]),f=document.getElementById(i===0?'feedback':'extra-'+(i-1));
if(!f||!f.textContent.trim()||document.getElementById('recovery-links-'+i))continue;
const d=document.createElement('div');d.id='recovery-links-'+i;d.className='actions';const p=document.createElement('p');p.textContent='復習する節（本文の説明に戻る）';d.append(p);
for(const id of ids){const t=lessons.find(x=>x.id===id);const b=document.createElement('button');b.type='button';b.textContent=id.replace('R3-','')+' '+t.title;b.onclick=()=>{if(id===l.id){document.getElementById('lesson-prose').scrollIntoView({block:'start'});let old=document.getElementById('recovery-self-back');if(old)old.remove();const ret=document.createElement('button');ret.id='recovery-self-back';ret.type='button';ret.textContent='元の確認問題に戻る';ret.onclick=()=>{f.closest('.exercise')?.scrollIntoView({block:'start'});ret.remove()};document.getElementById('lesson-prose').before(ret);return}back={id:l.id,i};go(lessons.findIndex(x=>x.id===id));draw()};d.append(b)}f.after(d)
}
if(back && l.id!==back.id && !document.getElementById('recovery-back')){const b=document.createElement('button');b.id='recovery-back';b.type='button';b.textContent='元の章末問題に戻る';b.onclick=()=>{const dest=back;back=null;go(lessons.findIndex(x=>x.id===dest.id));const f=document.getElementById(dest.i===0?'feedback':'extra-'+(dest.i-1));f?.closest('.exercise')?.scrollIntoView({block:'start'})};document.querySelector('#lesson h1')?.after(b)}
}
new MutationObserver(draw).observe(document.getElementById('lesson'),{childList:true,subtree:true,characterData:true});draw();
})();
</script>""".replace("REVIEW",encode(review))
            assert result.count("</body>")==1
            result=result.replace("</body>",addon+"</body>")
            # Different storage namespace for candidate; don't share with original or public copy.
            for key in ("py-r6-candidate-v1-progress","py-r6-candidate-v1-records","python-yomu-progress-r6-candidate-v1","python-progress-r6-candidate-v1.json"):
                assert key in result,key
                result=result.replace(key,key+"-recovery-example")
            # Compact mobile menu without removing any controls; label this representative truthfully.
            result=result.replace("</head>",'<style>.feedback{white-space:pre-line;overflow-wrap:anywhere;line-height:1.7}@media(max-width:600px){.course-switch{display:flex!important;flex-wrap:wrap!important;gap:4px!important;align-items:center!important}.course-switch button{flex:0 0 auto!important;width:auto!important;min-width:0!important;white-space:nowrap!important;font-size:12px!important;padding:5px 8px!important;line-height:1.45!important}}</style></head>',1)
            result=result.replace('<span class="brand">Pythonを読む ｜ ', '<span class="brand">Pythonを読む ｜ 回復試読・',1)
            (out/"r7.html").write_text(original)
            (out/"recovery.html").write_text(result)
            frozen=(ROOT/"docs/education/r8/prototype/integrated-v7-headings.html").read_text()
            (out/"r8.html").write_text(frozen)
            run_build(public,"scripts/build.py")
            old_public=(public/"site/index.html").read_text()
            # Disable service-worker registration in the downloadable comparison; leave original data and renderer.
            old_public=re.sub(r"<script>if\('serviceWorker'.*?</script>","",old_public,flags=re.S)
            old_public=re.sub(r'<link rel="manifest"[^>]*>','',old_public)
            (out/"public.html").write_text(old_public)
            evidence={"source":SOURCE,"public_source":PUBLIC,"r7_lessons":len(src),"all_lessons_including_archive_math":len(base),"modified_bodies":[a["stable_id"] for a,b in zip(base,cand) if a["body"]!=b["body"]],"removed_bodies":0,"replacements":len(PATCH["replacements"]),"feedback_edits":len(PATCH["feedback"]),"question_count":sum(1+len(l.get("extra_questions",[])) for l in src),"original_data_assets_exact":True,"candidate_gate":"passed","browser":"pending","files":{x:sha((out/x).read_text()) for x in ("r7.html","recovery.html","r8.html","public.html")}}
            (out/"evidence.json").write_text(json.dumps(evidence,ensure_ascii=False,indent=2))
            shutil.copy(HERE/"comparison.html",out/"index.html")
            print("PASS source 202 sections, authorized local revisions, unchanged assets, six destructive mutations rejected",flush=True)
        finally:
            for p in (old,public):subprocess.run(["git","worktree","remove","--force",str(p)],cwd=ROOT,check=False)
if __name__=="__main__":main()
