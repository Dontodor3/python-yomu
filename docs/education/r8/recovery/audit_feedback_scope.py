"""Read-only scope audit for the R7-derived recovery question bank.

Inventory from original lesson data, NOT from the patch being audited.
Reports coverage of feedback changes, not educational quality or review approval.
Run from the repo: python docs/education/r8/recovery/audit_feedback_scope.py
Use --lessons FILE with a source chapter JSON for offline use.
"""
import argparse
import json
import subprocess
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = "cbfe88b3b37b0dec5281a5292a8288455d9d1ab6"


def inventory(lessons):
    found = {}
    for l in lessons:
        if l.get("extra_questions") and not l.get("question"):
            raise ValueError(f"Additional exercises without main exercise: {l['id']}")
        if not l.get("question"):
            continue
        for i, q in enumerate([l, *l.get("extra_questions", [])]):
            key = (l["stable_id"], i)
            if key in found:
                raise ValueError(f"Duplicate question identity: {key}")
            if not q.get("question") or not q.get("options") or not isinstance(q.get("required"), bool):
                raise ValueError(f"Unrecognized question structure: {key}")
            correct, options, feedback = q["correct"], q["options"], q["feedback"]
            if type(correct) is not int or not (0 <= correct < len(options)) or len(feedback) != len(options):
                raise ValueError(f"Invalid answer/feedback cardinality: {key}")
            found[key] = {
                "lesson": l["id"],
                "kind": "chapter_end" if "practice_count" in l else "page_main" if i == 0 else "page_extra",
                "required": q["required"],
                "question": q,
            }
    return found


def audit(lessons, patches):
    questions = inventory(lessons)
    changes = {}
    lesson_ids = {l["id"] for l in lessons}
    for p in patches:
        key = (p["id"], p["index"])
        if key not in questions:
            raise ValueError(f"Patch refers to question outside independent inventory: {key}")
        if key in changes:
            raise ValueError(f"Duplicate feedback patch: {key}")
        q = questions[key]["question"]
        kinds = [k for k in ("replace", "add") if k in p]
        if len(kinds) != 1:
            raise ValueError(f"Patch must specify one change mode: {key}")
        mode = kinds[0]
        texts = p[mode]
        if len(texts) != len(q["options"]) or not all(isinstance(x, str) and x.strip() for x in texts):
            raise ValueError(f"Missing choice explanation: {key}")
        if not p.get("review") or not all(isinstance(x, str) for x in p["review"]):
            raise ValueError(f"Missing review destination: {key}")
        # A reference outside the provided scope may be valid; never treat it as verified.
        external = [x for x in p["review"] if x not in lesson_ids]
        final = texts if mode == "replace" else [a + " " + b for a, b in zip(q["feedback"], texts)]
        common = final[q["correct"]]
        shared = bool(common.strip()) and all(common in t for t in final)
        changes[key] = (mode, shared, external)

    counts = {}
    untouched, inspect, external_refs = [], [], []
    for key, info in questions.items():
        group = info["kind"] + ("/required" if info["required"] else "/optional")
        row = counts.setdefault(group, Counter(total=0, patched=0, unpatched=0, shared_reason_text=0))
        row["total"] += 1
        ref = f"{info['lesson']}/{key[1]}"
        if key not in changes:
            row["unpatched"] += 1
            untouched.append(ref)
            continue
        row["patched"] += 1
        mode, shared, external = changes[key]
        row["shared_reason_text"] += int(shared)
        if not shared:
            inspect.append({"question": ref, "mode": mode})
        if external:
            external_refs.append({"question": ref, "targets": external})
    return {
        "scope": {"lessons": len(lessons), "questions": len(questions),
                  "choices": sum(len(x["question"]["options"]) for x in questions.values())},
        "groups": {k: dict(v) for k, v in sorted(counts.items())},
        "patch_coverage": {"patched": len(changes), "unpatched": untouched},
        "manual_check_shared_correct_reason": inspect,
        "outside_scope_review_targets": external_refs,
        "limit": "An unpatched question may already be good. Shared wording is only a visible structural signal; different wording can be valid, identical wording can be poor. No semantic approval or actual rendered-UI verification.",
    }


def selftest(lessons, patches):
    full = audit(lessons, patches)
    all_keys = inventory(lessons)
    chapter_only = [p for p in patches if all_keys[(p["id"], p["index"])]["kind"] == "chapter_end"]
    if chapter_only and len(chapter_only) != len(patches):
        result = audit(lessons, chapter_only)
        assert len(result["patch_coverage"]["unpatched"]) == full["scope"]["questions"] - len(chapter_only)
        assert any(r["unpatched"] for k, r in result["groups"].items() if k.startswith("page_"))
    for kind, required in [("page_main", True), ("page_extra", False), ("chapter_end", True)]:
        chosen = next((p for p in patches if
                       all_keys[(p["id"], p["index"])]["kind"] == kind and
                       all_keys[(p["id"], p["index"])]["required"] == required), None)
        if chosen:
            reduced = audit(lessons, [p for p in patches if p is not chosen])
            assert len(reduced["patch_coverage"]["unpatched"]) == len(full["patch_coverage"]["unpatched"]) + 1
    if patches:
        import copy
        missing = copy.deepcopy(patches)
        p = missing[0]
        p["replace" if "replace" in p else "add"].pop()
        for corrupt in (missing, patches + [patches[0]]):
            try:
                audit(lessons, corrupt)
            except ValueError:
                pass
            else:
                raise AssertionError("Failed to reject invalid patch")
    return "PASS scope omission, single missing question, missing choice and duplicate checks (where applicable)"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chapter", type=int, default=3)
    parser.add_argument("--lessons", type=Path)
    parser.add_argument("--patch", type=Path, default=HERE / "chapter3-revision.json")
    parser.add_argument("--require-complete", action="store_true", help="Fail on unpatched questions if the declared work is a full-scope feedback rewrite; never use this to require gratuitous rewriting.")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    lessons = json.loads(args.lessons.read_text(encoding="utf-8") if args.lessons else subprocess.check_output(
        ["git", "-C", str(HERE.parents[3]), "show", f"{SOURCE}:src/redesign-r3/chapter{args.chapter}.json"], text=True))
    patches = json.loads(args.patch.read_text(encoding="utf-8"))["feedback"]
    result = audit(lessons, patches)
    if args.selftest:
        result["selftest"] = selftest(lessons, patches)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if args.require_complete and result["patch_coverage"]["unpatched"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
