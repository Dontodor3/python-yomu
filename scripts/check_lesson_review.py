"""Check revision-specific editorial records, not actual learner comprehension."""
import hashlib
import json

REQUIRED = ("comparison", "prerequisites", "changes", "visual", "assessment")

def blob_sha(path):
    data = path.read_bytes()
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

def validate_entry(lid, actual, baseline, reviewed, lesson_ids):
    if lid not in reviewed:
        assert baseline.get(lid) == actual, (lid, "new or changed lesson requires lesson-specific editorial evidence")
        return
    item = reviewed[lid]
    refs = item.get("references", [])
    assert refs and all(r in lesson_ids and r.split(".")[0] in {"1", "2", "3"} for r in refs), (lid, "reference lessons required")
    assert all(isinstance(item.get(k), str) and item[k].strip() for k in REQUIRED), (lid, "missing editorial evidence")
    assert item.get("status") == "author-reviewed; independent learner and device evaluation pending", (lid, "independent acceptance not established")
    assert item.get("files") == actual, (lid, "review evidence is stale; read and check the changed lesson, examples and diagrams")
    if item.get("review_round") == "primary-school-reader-v13.4":
        assert isinstance(item.get("sentences"), str) and item["sentences"].strip(), (lid, "sentence-level review required")
        assert isinstance(item.get("figure_cases"), list), (lid, "figure-by-figure review required")
        assert all(all(isinstance(case.get(k), str) and case[k].strip() for k in ("case", "reading", "conclusion")) for case in item["figure_cases"]), (lid, "figure reading and conclusion required")

def self_test_review():
    lid = "4.1"
    p = "src/lessons/4.1.json"
    original = {p: "old"}
    changed = {p: "new"}
    baseline = {lid: original}
    record = {k: "specific evidence" for k in REQUIRED}
    record.update(references=["1.2"], status="author-reviewed; independent learner and device evaluation pending", files=changed)
    validate_entry(lid, original, baseline, {}, ["1.2", lid])
    validate_entry(lid, changed, baseline, {lid: record}, ["1.2", lid])
    for actual, records in [(changed, {}), (original, {lid: record}), (changed, {lid: {**record, "references": []}})]:
        try:
            validate_entry(lid, actual, baseline, records, ["1.2", lid])
        except AssertionError:
            continue
        raise RuntimeError("Review gate failed to reject invalid revision evidence")

def check_lesson_review(root, catalog):
    self_test_review()
    ledger = json.loads((root / "docs/education/lesson-review-evidence.json").read_text(encoding="utf-8"))
    baseline = ledger["baseline"]
    reviewed = ledger["reviewed"]
    targets = [i for i in catalog["lessons"] if i.split(".")[0].isdigit() and int(i.split(".")[0]) >= 4]
    assert set(baseline) <= set(targets), "Existing lesson evidence must not be removed"
    assert set(reviewed) <= set(targets), "Unknown lesson in review evidence"
    for lid in targets:
        paths = {f"src/lessons/{lid}.json"}
        if lid in catalog["examples"]:
            paths.add(f"src/examples/{lid}.json")
        diagram = f"c{lid.split('.')[0]}-{lid}"
        if diagram in catalog["diagrams"]:
            paths.add(f"src/diagrams/{diagram}.json")
        actual = {p: blob_sha(root / p) for p in paths}
        validate_entry(lid, actual, baseline, reviewed, catalog["lessons"])
        if lid in reviewed and reviewed[lid].get("review_round") == "primary-school-reader-v13.4":
            if diagram in catalog["diagrams"]:
                cases = json.loads((root / f"src/diagrams/{diagram}.json").read_text(encoding="utf-8"))
                labels = {case["label"] for case in cases}
                recorded = {case["case"] for case in reviewed[lid]["figure_cases"]}
                assert labels <= recorded, (lid, "individual interactive figure case review missing", labels-recorded)
    fresh = sum(item.get("review_round") == "primary-school-reader-v13.4" for item in reviewed.values())
    print(f"Editorial evidence: current round {fresh}/{len(targets)}, {len(targets)-fresh} pending; not a comprehension test")
