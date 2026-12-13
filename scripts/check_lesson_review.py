"""Check revision-specific editorial records, not actual learner comprehension."""
import hashlib
import json
from html.parser import HTMLParser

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
    if item.get("review_round") in {"primary-school-reader-v13.4", "learner-reconstruction-v13.5", "connected-concept-v13.11"}:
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

class ManualLinkParser(HTMLParser):
    VOID = {"area","base","br","col","embed","hr","img","input","link","meta","param","source","track","wbr"}
    FORBIDDEN = {"h1","h2","h3","h4","h5","h6","summary","pre","figure","table","svg","button","a"}
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.links = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "data-reviewed-term" in a:
            ancestors = {t for t, _ in self.stack}
            assert tag == "span" and not (ancestors & self.FORBIDDEN) and ancestors & {"p","li"}, ("invalid manual link placement", a)
            assert not any("data-no-term" in p or any(c in p.get("class","").split() for c in ("demo","edu-terminal","exercise")) for _,p in self.stack), ("excluded manual link", a)
            self.links.append(a["data-reviewed-term"])
        if tag not in self.VOID:
            self.stack.append((tag,a))
    def handle_endtag(self, tag):
        for i in range(len(self.stack)-1,-1,-1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break
    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in self.VOID:
            self.handle_endtag(tag)

def check_lesson_review(root, catalog):
    self_test_review()
    ledger = json.loads((root / "docs/education/lesson-review-evidence.json").read_text(encoding="utf-8"))
    baseline = ledger["baseline"]
    reviewed = ledger["reviewed"]
    targets = catalog["lessons"]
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
        lesson = json.loads((root / f"src/lessons/{lid}.json").read_text(encoding="utf-8"))
        parser = ManualLinkParser()
        parser.feed(lesson["body"])
        assert len(parser.links) == len(set(parser.links)), (lid, "duplicate manual inline terms")
        assert set(parser.links) <= set(lesson["terms"]), (lid, "manual links must belong to lesson glossary")
        if parser.links or reviewed.get(lid, {}).get("review_round") in {"learner-reconstruction-v13.5", "connected-concept-v13.11"}:
            assert parser.links == reviewed.get(lid, {}).get("links", []), (lid, "manual links require explicit editorial record")
        if lid in reviewed and reviewed[lid].get("review_round") in {"primary-school-reader-v13.4", "learner-reconstruction-v13.5", "connected-concept-v13.11"}:
            if diagram in catalog["diagrams"]:
                cases = json.loads((root / f"src/diagrams/{diagram}.json").read_text(encoding="utf-8"))
                labels = {case["label"] for case in cases}
                recorded = {case["case"] for case in reviewed[lid]["figure_cases"]}
                assert labels <= recorded, (lid, "individual interactive figure case review missing", labels-recorded)
    round_id = ledger["currentRound"]
    round_targets = [lid for lid in targets if round_id != "connected-concept-v13.11" or not lid.startswith("M")]
    fresh = sum(reviewed.get(lid, {}).get("review_round") == round_id and not reviewed.get(lid, {}).get("scope") for lid in round_targets)
    print(f"Editorial evidence: current round {fresh}/{len(round_targets)}, {len(round_targets)-fresh} pending; not a comprehension test")
