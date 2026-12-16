"""R7 batched review: separate drafting, mechanical readiness and independent gates."""
import copy
import json
import re
import subprocess
import sys
from pathlib import Path
import r7_pipeline as rp
from r7_runtime_evidence import matches_exception

PLAN = rp.R / "batch-plan.json"
def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def scope(chapters, batch):
    new = batch["new_chapters"]
    carry = batch.get("carry_chapters", [])
    require(1 <= len(new) <= 4 and len(carry) <= 6, "batch size")
    require(new == list(range(new[0], new[-1]+1)), "nonconsecutive new chapters")
    require(chapters == carry + new and chapters == list(range(chapters[0],chapters[-1]+1)),
            "batch scope")
    require(all(isinstance(n,int) and 1<=n<=28 for n in chapters), "chapter range")
    require(not carry or (carry == [11,12] and new == [13,14,15,16]) or
            (carry == list(range(11,17)) and new == list(range(17,21))), "unsupported carry-over")
    return chapters

def downstream(plan, roots):
    """Conservative transitive closure of explicit lesson dependencies."""
    known = {x["id"] for x in plan["lessons"]}
    require(set(roots)<=known,"unknown defect root")
    result = set(roots)
    while True:
        expanded = result | {x["id"] for x in plan["lessons"] if result.intersection(x["requires"])}
        if expanded == result:
            return result
        result = expanded

def blocked(plan, defects):
    roots = set()
    for d in defects:
        require(d["severity"] in ("minor","major","critical"),"unclassified defect")
        require(d["status"] in ("open","corrected_pending_review","independently_resolved"),"unknown defect status")
        if d["status"] == "independently_resolved":
            continue
        # Serious defects stay blocked until independent clearance; a minor
        # defect still blocks if it changes a prerequisite or common UI.
        require(isinstance(d["affects_prerequisite"],bool),"risk assessment missing")
        downstream(plan,d["sections"])
        if d["severity"] != "minor" or d["affects_prerequisite"]:
            roots.update(d["sections"])
        if d.get("global_impact"):
            return {x["id"] for x in plan["lessons"]}
    return downstream(plan,roots)

def check_historical_resolution(p, defect, entry):
    """Keep historical findings, accepting closure only on current certified review evidence."""
    require(entry is not None and entry["severity"] == defect["severity"]
            and set(entry["sections"]) == set(defect["sections"]), "untracked independent defect "+defect["id"])
    if entry["status"] != "independently_resolved":
        return
    for path in sorted((rp.R/"reviews").glob("chapter*-evidence.json")):
        e=rp.load(path)
        if e.get("status")!="approved" or e.get("candidate_commit")!=entry.get("resolution_candidate"):
            continue
        if defect["id"] not in e.get("independent_review",{}).get("resolved_defect_groups",[]):
            continue
        if not set(defect["sections"]) <= set(e["scope"]["sections"]):
            continue
        chapters=tuple(map(str,e["scope"]["chapters"]))
        rp.check_pair_approval(p,chapters,path.name)
        for ch in chapters:
            affected=set(defect["sections"]) & set(rp.chapter_ids(p,ch))
            if not affected:
                continue
            rec=rp.load(rp.R/"reviews"/f"chapter{ch}-independent.json")
            require(any(x["id"]==defect["id"] and x["verdict"]=="pass" and x["evidence"].strip()
                        for x in rec.get("prior_defect_resolution",[])), "missing independent closure "+defect["id"])
            require(all(rec["lessons"][i]["verdict"]=="pass" for i in affected), "affected lesson not approved")
        return
    raise ValueError("unverified historical defect closure "+defect["id"])

def check_plan(p):
    plan = rp.load(PLAN)
    all_ids = [i for b in plan["batches"] for n in b["new_chapters"] for i in rp.chapter_ids(p,str(n))]
    require(all_ids == p.order[86:],"batch schedule differs from curriculum")
    for b in plan["batches"]:
        scope(b.get("carry_chapters",[])+b["new_chapters"],b)
    # A known unresolved independent defect may not silently vanish from the schedule.
    listed={d["id"]:d for d in plan["known_defects"]}
    for path in (rp.R/"reviews").glob("chapter*-independent.json"):
        review=rp.load(path)
        if review.get("verdict")=="pass":
            continue
        for defect in review.get("defects",[]):
            if not isinstance(defect,dict):
                continue
            d=listed.get(defect["id"])
            check_historical_resolution(p,defect,d)
    stop = blocked(p.plan,plan["known_defects"])
    drafts = plan["drafts"]
    available=set(p.current)
    for chapter, rec in sorted(drafts.items(),key=lambda x:int(x[0])):
        ids = rp.chapter_ids(p,chapter)
        require(rec["sections"] == ids[:len(rec["sections"])],"draft not a chapter prefix")
        require(not set(rec["sections"]).intersection(stop),"draft depends on blocking defect")
        require(rec["state"] in ("draft","author_reviewed"),"invalid draft state")
        # Draft files live outside src; partial drafts must not enter the build.
        if rec["state"] == "draft":
            require(not set(rec["sections"]).intersection(p.current),"partial draft in canonical build")
            manuscript=rp.load(rp.ROOT/rec["path"])
            require([l["stable_id"] for l in manuscript]==rec["sections"],"draft manuscript mismatch")
            terms=rp.load(rp.ROOT/rec["terms_path"])
            for l in manuscript:
                require(set(l["prerequisites"])<=available,"missing draft prerequisite")
                available.add(l["stable_id"])
                markers=re.findall(r'data-reviewed-term="([^"]+)"',l["body"])
                require(markers==l["terms"] and set(markers)==set(l["term_context"]),"draft card structure")
                require(set(markers)<=set(terms)|set(p.terms)|set().union(*(set(x) for x in p.chapter_terms.values())),"unknown draft term")
                for q in [l]+l["extra_questions"]:
                    rp.question_signature(q)
                    require(isinstance(q["required"],bool) and q["requirement_reason"].strip(),"draft requirement")
                cases=l["examples"]+[c for q in [l]+l["extra_questions"] for c in q.get("practice_cases",[])+q.get("assessment_cases",[])]
                for c in cases:
                    result=subprocess.run([sys.executable,"-c",c["code"]],input=c.get("stdin",""),capture_output=True,text=True,timeout=10)
                    require(result.stdout==c["stdout"],f"draft stdout mismatch {l['id']}")
                    require(matches_exception(result,c["error"]) if c.get("error") else result.returncode==0,f"draft execution mismatch {l['id']}: expected {c.get('error') or 'success'}, actual exit {result.returncode}, final stderr {result.stderr.splitlines()[-1:]}")
        else:
            require(rec["sections"] == ids,"incomplete reviewed chapter")
            manuscript=rp.load(rp.ROOT/rec["path"])
            require([l["stable_id"] for l in manuscript]==ids,"reviewed draft scope")
            require(all(i in p.current for i in ids),"reviewed chapter absent from build")
            require(manuscript==[p.current[i][1] for i in ids],"reviewed draft differs from candidate")
            require(rp.load(rp.ROOT/rec["terms_path"])==p.chapter_terms[int(chapter)],"reviewed dictionary differs")
    return plan

def check_carry(p,e):
    carry=e["batch"].get("carry_chapters",[])
    if not carry:
        return
    expected={i for ch in carry for i in rp.chapter_ids(p,str(ch))}
    prior=e["carry_previous"]
    require(set(prior["fingerprints"])==expected,"carry fingerprint scope")
    if carry==[11,12]:
        rp.check_chapter1112_corrections(p)
    elif carry==list(range(11,17)):
        old_path=rp.R/"reviews"/"chapter111213141516-evidence.json"
        old=rp.load(old_path)
        require(old["status"]=="carried_to_aggregate" and
                old.get("superseded_by")=="docs/education/r7/reviews/chapter11121314151617181920-evidence.json",
                "carry predecessor not explicitly superseded")
        previous=old["previous_round"]
        require(prior["candidate_commit"]==previous["candidate_commit"] and
                prior["fingerprints"]==previous["fingerprints"] and prior["ci"]==previous["ci"],
                "carry evidence differs from independently reviewed version")
        require(previous["independent_review"]["status"]=="failed" and
                previous["independent_review"]["section_passed"]==22 and
                previous["independent_review"]["section_failed"]==22,"carry review scope")
        rp.check_chapter1112_corrections(p)
        if (rp.R/'reviews'/'chapter11121314151617181920-corrections.json').exists():
            rp.check_chapter111213141516_corrections(p,historical_ref='19bb0376751048b868219ee942965c4a45da6922')
            rp.check_chapter11121314151617181920_corrections(p)
        else:
            rp.check_chapter111213141516_corrections(p)
    else:
        raise ValueError("unknown carry ledger")

def check_candidate(p, evidence_path):
    e=rp.load(evidence_path)
    chapters=scope(e["scope"]["chapters"],e["batch"])
    plan=check_plan(p)
    require(any(b == e["batch"] for b in plan["batches"]),"batch not scheduled")
    ids=[i for ch in chapters for i in rp.chapter_ids(p,str(ch))]
    require(ids==e["scope"]["sections"],"candidate scope differs from curriculum")
    require(set(ids)<=set(p.current),"incomplete candidate")
    require(not set(ids).intersection(blocked(p.plan,plan["known_defects"])),"blocking dependency")
    # Prior approval is a validated gate, not a local verdict count.
    state=rp.status(p,write=False)
    prior={}
    for ch in range(1,chapters[0]):
        require(state["chapter_gates"].get(str(ch),{}).get("status")=="approved","unapproved prior chapter "+str(ch))
        prior.update({i:rp.fingerprint(p,i) for i in rp.chapter_ids(p,str(ch))})
    require(set(prior).isdisjoint(ids),"prior/candidate overlap")
    if e.get("status") != "approved":
        require(set(p.current)==set(prior)|set(ids),"unaccounted canonical lessons")
    check_carry(p,e)
    if chapters==list(range(11,17)) and (rp.R/"reviews"/"chapter111213141516-corrections.json").exists():
        rp.check_chapter111213141516_corrections(p)
    if chapters==list(range(21,25)) and (rp.R/'reviews'/'chapter21222324-corrections.json').exists():
        rp.check_chapter21222324_corrections(p)
    if chapters==list(range(25,29)) and (rp.R/'reviews'/'chapter25262728-corrections.json').exists():
        rp.check_chapter25262728_corrections(p)
    reports=rp.check_new_pair(p,tuple(map(str,chapters)))
    data={"approved_fingerprints":prior,"reports":reports,"approved_count":len(prior),"new_count":len(ids)}
    stem="chapter"+"".join(map(str,chapters))
    require(evidence_path.name==stem+"-evidence.json","batch filename")
    rp.dump(rp.W/(stem+"-report.json"),data)
    print(stem.upper(),json.dumps(data,ensure_ascii=False))
    return data

def check_all():
    p=rp.r6.Project()
    check_plan(p)
    for path in sorted((rp.R/"reviews").glob("chapter*-evidence.json")):
        e=rp.load(path)
        if isinstance(e.get("batch"),dict) and "new_chapters" in e["batch"]:
            if e.get("status")=="carried_to_aggregate":
                target=rp.ROOT/e["superseded_by"]
                successor=rp.load(target)
                require(not e.get("automation",{}).get("ready"),"superseded candidate still ready")
                require(successor.get("batch",{}).get("carry_chapters")==e["scope"]["chapters"],"superseded scope not covered")
                require(target.name=="chapter11121314151617181920-evidence.json","unknown superseding batch")
                continue
            check_candidate(p,path)
    print("R7 batch schedule and dependency checks passed; no independent approval inferred.")

if __name__=="__main__":
    check_all()
