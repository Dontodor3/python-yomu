"""Finalize mechanical CI evidence only, for an explicitly author-ready R7 pair.

Run in a separate job after verify. No semantic review, approval or publication.
The caller must use a non-force push against the exact tested branch HEAD.
"""
import argparse
import copy
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "docs/education/r7"
PENDING = {"ci_pending", "correction_ci_pending", "ci_failed"}
BRANCH = "rebuild/r7"

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def dump(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()

def api(path, as_json=True):
    # Job logs are untrusted bytes, not terminal output. gh rejects ANSI escapes
    # unless explicitly opted in. Only the job-log endpoint needs that flag.
    command = ["gh", "api"]
    if not as_json:
        require(re.fullmatch(r"repos/[^/]+/[^/]+/actions/jobs/\d+/logs", path),
                "raw API restricted to job logs")
        command.append("--allow-escape-sequences")
    result = subprocess.check_output(command + [path], cwd=ROOT)
    return json.loads(result) if as_json else result

# Strip terminal control sequences before parsing, never print raw job logs.
# Preserve newlines and tabs, and retain the original bytes for the evidence hash.
_TERMINAL_ESCAPE = re.compile(
    rb"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)"  # OSC (including hyperlinks)
    rb"|\x1b\[[0-?]*[ -/]*[@-~]"          # CSI (including SGR colors)
    rb"|\x1b[P^_X][^\x1b]*\x1b\\"         # DCS/SOS/PM/APC
    rb"|\x1b[ -/]*[@-Z\\-_]"              # remaining ESC commands
)

def normalize_log(raw):
    cleaned = _TERMINAL_ESCAPE.sub(b"", raw)
    require(b"\x1b" not in cleaned, "unrecognized terminal escape in log")
    # Do not silently join text across arbitrary control bytes.
    cleaned = re.sub(rb"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", b" ", cleaned)
    return cleaned.decode("utf-8", errors="strict")

def eligible(e):
    return e.get("status") in PENDING and e.get("automation", {}).get("ready") is True

def check_ready(e, chapters):
    require(eligible(e), "candidate not explicitly author-ready")
    require(e.get("author_review", {}).get("status") in {"reviewed", "reviewed_with_limits"}, "author review incomplete")
    require(e.get("publication") == "prohibited", "publication must remain blocked")
    require(e.get("candidate_commit") is None and not e.get("fingerprints"), "candidate already certified")
    if isinstance(e.get("batch"),dict) and "new_chapters" in e["batch"]:
        from r7_batch import scope
        scope(chapters,e["batch"])
    else:
        require(chapters == list(range(chapters[0], chapters[-1]+1)) and 1 <= len(chapters) <= 2, "invalid batch")
    require(isinstance(e["automation"].get("reviewer"), str) and e["automation"]["reviewer"].strip(), "reviewer missing")

def verify_job(jobs, expected_sha, expected_result):
    found = [j for j in jobs if j["name"] == "verify"]
    require(len(found) == 1, "unique verify job required")
    j = found[0]
    require(j.get("head_sha") == expected_sha, "job SHA mismatch")
    require(j["status"] == "completed" and j["conclusion"] == expected_result, "verify result mismatch")
    steps = j.get("steps", [])
    require(steps, "missing step evidence")
    if expected_result == "success":
        require(all(x["status"] == "completed" and x["conclusion"] == "success" for x in steps), "incomplete/failed verify step")
        names = [x["name"] for x in steps]
        for needle in ("check_curriculum_r3.py", "test_r6_pipeline.py", "test_r7_pipeline.py",
                       "test_r7_ci_finalize.py", "assessment-refresh", "prepare", "build_redesign_r3.py",
                       "redesign_r3_browser.py", "r6_run_browser.py", "r6_math_browser.py", "r6_runtime.py",
                       "Verify original assets and old version regression", "Upload mechanical evidence"):
            # GitHub uses the first line of multiline run as the step name.
            if needle == "prepare":
                require(any("Prepare all chapter packets" in x for x in names), "missing prepare step")
            else:
                require(any(needle in x for x in names), "missing step: " + needle)
        require(sum("build_redesign_r3.py" in x for x in names) == 2, "both CPython builds required")
    return j

def check_report(report, chapters, ids, actual, progress, pilot, actual_gates):
    approved = {r["id"]: r["fingerprint"] for r in progress["rows"] if r["independent_ai"] == "passed" and r["id"] not in ids}
    require(sum(r["independent_ai"]=="passed" for r in progress["rows"]) == progress["independent_approved"], "local verdict count mismatch")
    require(set(approved).isdisjoint(ids), "candidate overlaps approved lessons")
    require(report["approved_fingerprints"] == approved and report["approved_count"] == len(approved), "approved fingerprint mismatch")
    for k, v in approved.items():
        require(actual.get(k) == v and pilot["lessons"].get(k, {}).get("fingerprint") == v, "approved fingerprint changed: " + k)
    for ch in range(1, chapters[0]):
        require(progress["chapter_gates"].get(str(ch), {}).get("status") == "approved"
                and actual_gates.get(str(ch), {}).get("status") == "approved", "prior gate not approved: " + str(ch))
    reports = report["reports"]
    require([r["chapter"] for r in reports] == chapters, "report chapter mismatch")
    new = {k: v for r in reports for k, v in r["fingerprints"].items()}
    require(sum(len(r["fingerprints"]) for r in reports) == len(new), "duplicate report fingerprints")
    require(set(new) == set(ids) and report["new_count"] == len(ids), "new scope mismatch")
    require(new == {k: actual[k] for k in ids}, "new fingerprint mismatch")
    require(set(actual) == set(approved) | set(ids), "unaccounted current candidate lessons")
    return approved, new

def success_updates(e, progress, pilot, report, new, ci, verification, path):
    # Pure update of copies: preserve prior rows, human evidence, old independent records.
    e, progress, pilot = copy.deepcopy((e, progress, pilot))
    chapters = e["scope"]["chapters"]
    reviewer = e["automation"]["reviewer"]
    recheck = e.get("independent_review", {}).get("defects_to_recheck", [])
    stage = "変更・依存影響範囲の限定独立再審査" if recheck else "一括独立教育審査"
    pair = "・".join(map(str, chapters))
    next_action = f"{reviewer}で「R7を再開してください」。第{pair}章の{stage}。F25〜F27を含む全基準を適用し、旧審査根拠は非影響範囲に限り再利用。"
    if isinstance(e.get("batch"),dict) and "new_chapters" in e["batch"] and not recheck:
        b=e["batch"]
        new_label="・".join(map(str,b["new_chapters"]))
        carry_label="・".join(map(str,b.get("carry_chapters",[])))
        next_action=f"{reviewer}で「R7を再開してください」。第{new_label}章を全節独立審査。"
        if carry_label:
            next_action+=f"第{carry_label}章は変更・依存影響限定再審査。"
        next_action+="F25〜F27を含む全基準、個別の判定と依存範囲を記録。"
    elif chapters==[11,12] and e.get("automation",{}).get("defer_review_to_batch"):
        next_action="実行チャット3で第13〜16章の制作を継続。11.6の限定再審査は次回4章集約審査に含める。現在は独立審査未承認。"
    e.update(status="independent_review_pending", candidate_commit=verification["candidate_commit"],
             ci=ci, fingerprints=new, fingerprint_status="verified_from_candidate_ci",
             verification=verification, next=next_action)
    e["automation"]["ready"] = False
    e["automation"]["finalized_run"] = ci["run_id"]
    e["independent_review"].update(status="pending", sections=len(new))
    e["independent_review"]["records"] = [f"docs/education/r7/reviews/chapter{ch}-independent.json" for ch in chapters]
    e["author_review"]["mechanical_verification"] = "CI/fingerprint確定。著者点検の既存限界は維持。"
    e["author_review"]["limits"] = e["author_review"].get("limits","").replace("機械検査・独立再審査未実施。","独立再審査未実施。")
    for row in progress["rows"]:
        k = row["id"]
        if k in new:
            require(row["implemented"] and row["independent_ai"] != "passed", "unexpected candidate row")
            row.update(fingerprint=new[k], author="reviewed", mechanical="structure_passed", independent_ai="pending")
            pilot["lessons"][k] = {key: row[key] for key in ("fingerprint","author","mechanical","independent_ai","human_trial")}
    for ch in chapters:
        progress["chapter_gates"][str(ch)] = dict(status="pending", reason="independent review pending",
            candidate_commit=e["candidate_commit"], ci_run=ci["run_id"])
    key = "chapter" + "".join(map(str, chapters)) + "_review"
    progress[key] = dict(progress.get(key, {}), status=e["status"], evidence=path,
                         candidate_commit=e["candidate_commit"], ci_run=ci["run_id"])
    progress["next"] = next_action
    progress["independent_approved"] = sum(r["independent_ai"]=="passed" for r in progress["rows"])
    require(progress["independent_approved"] == len(verification["approved_fingerprints"]), "prior approval changed")
    counts = verification["counts"]
    handoff = (
        "# Pythonを読む — R7 最新引き継ぎ\n"
        f"CI自動証拠保存完了。既承認{len(verification['approved_fingerprints'])}節保全、新{len(new)}節fingerprint確定。"
        f"第{pair}章、候補{e['candidate_commit']}、CI {ci['run_id']}/verify job {ci['job_id']}。"
        f"全{len(ci['steps'])}検査工程成功、{sum(r['questions'] for r in counts)}問、"
        f"{sum(r['examples'] for r in counts)}実行例、{verification['question_model_cases']}質問/模型実行ケース。"
        f"全{verification['browser_pages']}節・4画面幅、CPython 3.14/3.12ビルド成功。"
        f"詳細 {path}。機械検査の成功は独立教育審査の合格ではない。\n"
        f"次：{next_action} 推奨思考：高。"
        + (f"旧欠陥{len(recheck)}件、厳密差分台帳を照合。" if recheck else "")
        + "\n未完：" + e["author_review"].get("limits", "人間試読・実機・独立教育審査") + "\n"
        + e["automation"].get("carry_forward", "") + "\n"
        + "独立審査の自動承認・Codex再開・正式公開・mainマージ禁止。"
          "CIの再確認だけのチャット操作は不要。現行担当はCONTINUITY.mdとHANDOFFを優先。\n"
    )
    return e, progress, pilot, handoff

def example_inventory(lessons):
    # The builder executes every example; only non-external examples are embedded.
    xs = [(l["id"], x) for l in lessons for x in l["examples"]]
    excluded = [{"lesson": ident, "title": x["title"]} for ident, x in xs if x.get("external_only")]
    return {"total": len(xs), "embedded": len(xs)-len(excluded), "external_only": excluded}

def check_log_evidence(logs, stem, report, lesson_ids, inventory):
    matches = re.findall(r"\b"+stem.upper()+r" (\{[^\r\n]+\})",logs)
    require(len(matches)==1 and json.loads(matches[0])==report, "report/log mismatch")
    browser = [(int(w),id) for w,id in re.findall(r"Checking (\d+)px (R3-\d+\.\d+)",logs)]
    expected_browser = {(w,id) for w in (360,393,768,1280) for id in lesson_ids}
    require(set(browser)==expected_browser and len(browser)==len(expected_browser), "browser log coverage mismatch")
    builds = re.findall(r"R3: (\d+) new lessons, (\d+) verified examples, (\d+) retained reference lessons, (\d+) unchanged math lessons; CPython (3\.\d+\.\d+)",logs)
    require(len(builds)==2 and {x[4].rsplit(".",1)[0] for x in builds}=={"3.12","3.14"}, "missing two CPython build reports")
    expected = (len(lesson_ids),inventory["embedded"],96,17)
    require(all(tuple(map(int,x[:4]))==expected for x in builds),
            f"build log count mismatch: expected {expected}, got {[x[:4] for x in builds]}; total executed={inventory['total']}, external-only={inventory['external_only']}")
    return {"browser_checks":len(browser), "builds":[{"lessons":int(x[0]),"embedded_examples":int(x[1]),"archive":int(x[2]),"math":int(x[3]),"python":x[4]} for x in builds]}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--artifact", type=Path, required=True)
    parser.add_argument("--result", choices=["success","failure"], required=True)
    args = parser.parse_args()
    expected = os.environ["GITHUB_SHA"]
    run_id = int(os.environ["GITHUB_RUN_ID"])
    attempt = int(os.environ["GITHUB_RUN_ATTEMPT"])
    repo = os.environ["GITHUB_REPOSITORY"]
    require(os.environ["GITHUB_REF"] == "refs/heads/" + BRANCH, "wrong branch")
    require(git("rev-parse", "HEAD") == expected, "wrong checkout")
    require(not git("status", "--porcelain", "--untracked-files=no"), "dirty checkout")
    if git("ls-remote", "origin", "refs/heads/" + BRANCH).split()[0] != expected:
        print("Superseded candidate: no write.")
        return
    candidates = [(p, load(p)) for p in sorted((R/"reviews").glob("chapter*-evidence.json"))]
    candidates = [(p,e) for p,e in candidates if eligible(e)]
    if not candidates:
        print("No explicitly author-ready pending candidate: no write.")
        return
    require(len(candidates) == 1, "multiple pending candidates")
    path, e = candidates[0]
    chapters = e["scope"]["chapters"]
    check_ready(e, chapters)
    stem = "chapter" + "".join(map(str, chapters))
    require(path.name == stem + "-evidence.json", "evidence filename mismatch")
    base = f"repos/{repo}/actions/runs/{run_id}"
    run = api(base)
    require(run["head_sha"] == expected and run["head_branch"] == BRANCH and run["run_attempt"] == attempt, "run identity mismatch")
    jobs = api(base + f"/attempts/{attempt}/jobs?per_page=100")["jobs"]
    job = verify_job(jobs, expected, args.result)
    if args.result == "success":
        gate = "Run python scripts/r7_batch.py" if isinstance(e.get("batch"),dict) and "new_chapters" in e["batch"] else "Run python scripts/r7_pipeline.py "+stem
        require(any(x["name"] == gate for x in job["steps"]), "missing candidate gate")
        if isinstance(e.get("batch"),dict) and "new_chapters" in e["batch"]:
            require(any("test_r7_batch.py" in x["name"] for x in job["steps"]), "missing aggregate regression tests")
    artifact_page = api(base + "/artifacts?per_page=100")
    require(artifact_page["total_count"] == len(artifact_page["artifacts"]), "artifact list incomplete")
    artifacts = artifact_page["artifacts"]
    wanted = {os.environ.get("EVIDENCE_ARTIFACT_ID",""), os.environ.get("PREVIEW_ARTIFACT_ID","")} - {""}
    artifacts = [a for a in artifacts if str(a["id"]) in wanted and not a["expired"]]
    ci = dict(run_id=run_id, run_attempt=attempt, job_id=job["id"], status="completed",
              conclusion=args.result, scope="verify_job", workflow_status_at_capture=run["status"],
              steps=job["steps"], artifacts=[{k:a[k] for k in ("id","name","expired","digest") if k in a} for a in artifacts])
    progress = load(R/"PROGRESS.json")
    pilot = load(R/"reviews/pilot-status.json")
    rel = str(path.relative_to(ROOT))
    if args.result == "failure":
        e["status"] = "ci_failed"
        e["ci"] = ci
        e["automation"]["last_failed_candidate"] = expected
        e.setdefault("failed_ci_history", []).append({"candidate_commit":expected, "ci":ci})
        # No fingerprint, no independent verdict, no change to section rows.
        next_action = "実行担当でR7を再開し、失敗したCI工程の実ログを確認して原因を修正する。"
        e["next"] = progress["next"] = next_action
        key = stem + "_review"
        progress[key] = dict(progress.get(key,{}), status="ci_failed", evidence=rel, ci_run=run_id)
        handoff = (ROOT/"HANDOFF.md").read_text(encoding="utf-8")
        failed = [x["name"] for x in job["steps"] if x["conclusion"] == "failure"]
        handoff += f"\n## CI自動差戻し\n対象 {expected}、run {run_id}、失敗工程：{', '.join(failed)}。承認・指紋確定なし。{next_action}\n"
        dump(path,e); dump(R/"PROGRESS.json",progress); (ROOT/"HANDOFF.md").write_text(handoff,encoding="utf-8")
        print(next_action)
        return
    require(len(wanted) == 2 and len(artifacts) == 2, "missing current attempt artifacts")
    require(all(a.get("workflow_run",{}).get("id")==run_id and a["workflow_run"].get("head_sha")==expected for a in artifacts), "artifact run/SHA mismatch")
    require({a["name"] for a in artifacts} == {f"r7-pilot-evidence-{attempt}",f"r7-preview-html-{attempt}"}, "artifact attempt mismatch")
    import r7_pipeline as rp
    project = rp.r6.Project()
    ids = [k for ch in chapters for k in rp.chapter_ids(project,str(ch))]
    require(ids == e["scope"]["sections"], "declared scope differs from curriculum")
    require(set(ids).issubset({r["id"] for r in progress["rows"]}), "missing progress rows")
    actual = {k:rp.fingerprint(project,k) for k in project.current}
    report_path = args.artifact/"r7-work"/(stem+"-report.json")
    report = load(report_path)
    state = rp.status(project,write=False)
    approved,new = check_report(report,chapters,ids,actual,progress,pilot,state["chapter_gates"])
    packet_hashes = {}
    for ch in chapters:
        packet_path = args.artifact/"r7-work"/f"chapter{ch}-packet.json"
        packet = load(packet_path)
        expected_ids = rp.chapter_ids(project,str(ch))
        require(packet["fingerprints"] == {k:new[k] for k in expected_ids}, "packet fingerprint mismatch")
        require([x["id"] for x in packet["lessons"]] == expected_ids, "packet scope mismatch")
        require(all(x["lesson"] == project.current[x["id"]][1] and not x["structural_errors"] for x in packet["lessons"]), "packet differs from canonical manuscript")
        packet_hashes[str(ch)] = sha(packet_path)
    # Match the actual completed verify job logs to the downloaded report and all browser pages.
    raw_logs = api(f"repos/{repo}/actions/jobs/{job['id']}/logs",as_json=False)
    logs = normalize_log(raw_logs)
    inventory = example_inventory([v[1] for v in project.current.values()])
    log_evidence = check_log_evidence(logs,stem,report,[v[1]["id"] for v in project.current.values()],inventory)
    for r in report["reports"]:
        ls=[project.current[k][1] for k in r["fingerprints"]]
        qs=[q for lesson in ls for q in [lesson]+lesson["extra_questions"]]
        fresh=[q for q in qs if q.get("assessment")]
        require((r["questions"],r["required"],r["fresh"],r["fresh_required"],r["examples"])==
            (len(qs),sum(q["required"] for q in qs),len(fresh),sum(q["required"] for q in fresh),sum(len(l["examples"]) for l in ls)), "report counts mismatch")
        require(r["terms"] == sum(len(l["terms"]) for l in ls), "report term count mismatch")
        cases = sum(len(q.get("assessment_cases",[]))+len(q.get("practice_cases",[])) for q in qs)+sum(len(l.get("r7_model",{}).get("rows",[])) for l in ls)
        require(r["executed_question_model_cases"]==cases, "report case count mismatch")
    verification = dict(candidate_commit=expected,verified_head=expected,baseline=e["baseline"],
        approved_fingerprints=approved,approved_fingerprint_count=len(approved),approved_mismatch=[],
        new_fingerprint_count=len(new),counts=report["reports"],all_steps_passed=True,
        question_model_cases=sum(r["executed_question_model_cases"] for r in report["reports"]),
        all_candidate_runtime_examples=inventory['total'],embedded_runtime_examples=inventory['embedded'],external_only_examples=inventory['external_only'],
        browser_pages=len(actual),browser_widths=[360,393,768,1280],log_evidence=log_evidence,
        report_sha256=sha(report_path),packet_sha256=packet_hashes,
        job_log_sha256=hashlib.sha256(raw_logs).hexdigest(),
        normalized_job_log_sha256=hashlib.sha256(logs.encode("utf-8")).hexdigest(),
        log_report_matched=True,review_packets="r7-pilot-evidence artifact; repository manuscripts canonical")
    if 18 in chapters:
        require(any(x["name"]=="Verify isolated chapter 18 pytest examples" for x in job["steps"]), "missing isolated pytest step")
        pytest_path=args.artifact/"r7-work"/"chapter18-pytest.json"
        pytest_report=load(pytest_path)
        fixture_path=ROOT/"tests/fixtures/r7-chapter18-pytest.json"
        fixture=load(fixture_path)
        require(pytest_report["fixture_sha256"]==sha(fixture_path) and pytest_report["pytest"]==fixture["pytest"] and pytest_report["lesson_id"]=="R3-18.8","pytest fixture/version mismatch")
        require(len(pytest_report["results"])==len(fixture["expected"]),"pytest result scope mismatch")
        for result,case in zip(pytest_report["results"],fixture["expected"]):
            require(all(result[k]==case[k] for k in ("multiplier","exit_code","summary")) and case["summary"] in result["stdout"],"pytest outcome mismatch")
            if "assertion" in case:require(case["assertion"] in result["stdout"],"pytest assertion evidence missing")
        match=re.findall(r"\bPYTEST_ISOLATED (\{[^\r\n]+\})",logs)
        require(len(match)==1 and json.loads(match[0])==pytest_report,"pytest report/log mismatch")
        verification["isolated_pytest"]={"report_sha256":sha(pytest_path),"report":pytest_report}
    if isinstance(e.get("batch"),dict) and e["batch"].get("carry_chapters"):
        from r7_batch import check_carry
        check_carry(project,e)
        carry=e["carry_previous"]["fingerprints"]
        verification["carry_corrections_passed"]=True
        verification["carry_corrections_sha256"]=sha(R/"reviews"/"chapter1112-corrections.json")
        if e["batch"]["carry_chapters"]==list(range(11,17)):
            verification["carry_aggregate_corrections_sha256"]=sha(R/"reviews"/"chapter111213141516-corrections.json")
        verification["carry_changed_fingerprints"]=[k for k in carry if carry[k]!=new[k]]
        verification["carry_unchanged_fingerprints"]=[k for k in carry if carry[k]==new[k]]
    correction=R/"reviews"/(stem+"-corrections.json")
    if correction.exists():
        # The pair-specific gate must actually execute this ledger check in verify.
        check = getattr(rp,"check_"+stem+"_corrections",None)
        require(callable(check),"missing exact correction checker")
        check(project)
        ledger=load(correction)
        verification["delta_test_passed"]=True
        verification["corrections_sha256"]=sha(correction)
        verification["changed_question_count"]=sum(q["before"] is not None for row in ledger["changes"] for q in row["questions"])
        verification["new_question_count"]=sum(q["before"] is None for row in ledger["changes"] for q in row["questions"])
        prior=e.get("previous_round",{}).get("fingerprints",{})
        verification["changed_fingerprints"]=[k for k in ids if prior.get(k)!=new[k]] if set(prior)==set(ids) else None
        if set(prior)!=set(ids):verification["fingerprint_comparison_limit"]="previous candidate did not have a complete verified fingerprint set"
    e,progress,pilot,handoff=success_updates(e,progress,pilot,report,new,ci,verification,rel)
    # Only these four files may be written by the success path.
    dump(path,e);dump(R/"PROGRESS.json",progress);dump(R/"reviews/pilot-status.json",pilot)
    (ROOT/"HANDOFF.md").write_text(handoff,encoding="utf-8")
    print(progress["next"])

if __name__=="__main__":
    main()
