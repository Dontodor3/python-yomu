"""Validate the editable curriculum design. NOT a judgment of educational quality."""
import json
from pathlib import Path
from collections import Counter
ROOT = Path(__file__).resolve().parents[1]
D = json.loads((ROOT/"docs/education/curriculum-r3.json").read_text(encoding="utf-8"))
R2 = json.loads((ROOT/"docs/education/curriculum-r2.json").read_text(encoding="utf-8"))
ls, cs = D["lessons"], D["concepts"]
by_l = {l["id"]: l for l in ls}
by_c = {c["id"]: c for c in cs}
by_label = {c["displayLabel"]: c for c in cs}
assert len(by_l) == len(ls)
assert len(by_c) == len(cs) == len(by_label)
assert [i for ch in D["chapters"] for i in ch["lessons"]] == [l["id"] for l in ls]
pos = {l["id"]: i for i,l in enumerate(ls)}
refs = {x["id"] for x in R2["resources"]+R2["research"]+R2["specifications"]+D["supplementalSources"]}
for ch in D["chapters"]:
    assert set(ch["refs"]) <= refs
    for ident in ch["lessons"]:
        assert by_l[ident]["chapterId"] == ch["id"]
introduced = []
for l in ls:
    assert all(pos[p] < pos[l["id"]] for p in l["requires"])
    assert l["instructionalAnchor"] and l["assessment"] and l["guard"]
    for level in ("L1","L2"):
        for label in l["introduces"][level]:
            c = by_label[label]
            assert c["firstLesson"] == l["id"] and c["level"] == level
            introduced.append(label)
    for label in l.get("revisits",[]):
        assert pos[by_label[label]["firstLesson"]] < pos[l["id"]]
assert Counter(introduced) == Counter(by_label.keys())
def closure(ident):
    seen, todo = set(), [ident]
    while todo:
        i = todo.pop()
        if i not in seen:
            seen.add(i)
            todo.extend(by_l[i]["requires"])
    return seen
for e in D["conceptDependencies"]:
    a,b = by_c[e["conceptId"]],by_c[e["requiresConceptId"]]
    assert a["id"] != b["id"]
    assert not (a["level"] == "L1" and b["level"] != "L1")
    assert b["firstLesson"] in closure(a["firstLesson"])
    if a["firstLesson"] == b["firstLesson"] and a["level"] == b["level"]:
        ordered = by_l[a["firstLesson"]]["introduces"][a["level"]]
        assert ordered.index(b["displayLabel"]) < ordered.index(a["displayLabel"])
for p in D["previewToMastery"]:
    assert p["previewConceptId"] in by_c and p["masteryLesson"] in by_l
    if p["masteryConceptId"]:
        assert by_c[p["masteryConceptId"]]["firstLesson"] == p["masteryLesson"]
        assert pos[by_c[p["previewConceptId"]]["firstLesson"]] <= pos[p["masteryLesson"]]
for route in D["routes"]:
    assert set(route["minimumDependencyClosure"]) == closure(route["requiredExit"])
    assert route["minimumDependencyCount"] == len(route["minimumDependencyClosure"])
counts = D["tests"]["counts"]
assert counts["edges"] == len(D["conceptDependencies"])
assert counts["lessonEdges"] == sum(len(l["requires"]) for l in ls)
assert counts["previewLinks"] == len(D["previewToMastery"])
# Local explanations are indexed by displayed section, including chapters whose
# stable ID differs from their position. A missing mastery destination is stale.
local = json.loads((ROOT/"docs/education/r3-chapters-1-2-local-introductions.json").read_text(encoding="utf-8"))
sections = {f"{i}.{j}": ident for i, ch in enumerate(D["chapters"], 1)
            for j, ident in enumerate(ch["lessons"], 1)}
introduced_here = set()
for key, section, destination, explanation in local["entries"]:
    assert section in sections and destination in by_l, (section, key, destination)
    source = sections[section]
    assert pos[source] < pos[destination] and explanation.strip(), (source, key, destination)
    assert (source, key) not in introduced_here, (source, key)
    introduced_here.add((source, key))
for lesson in ls:
    if "localIntroductions" in lesson:
        assert set(lesson["localIntroductions"]) == {k for source, k in introduced_here if source == lesson["id"]}, lesson["id"]
print(f"Curriculum structure OK: {len(D['chapters'])} chapters, {len(ls)} lessons, {len(cs)} labels, {len(D['conceptDependencies'])} concept edges. Pedagogical quality not certified.")
