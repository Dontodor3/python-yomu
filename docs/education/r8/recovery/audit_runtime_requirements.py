"""Audit Part I Python execution requirements from actual runner examples and lesson code.

Outputs a compact JSON summary (used by Stage A to design minimal, real Python runner upgrades)
and never modifies any repository files.
"""
import ast
import json
import re
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
SOURCE = "cbfe88b3b37b0dec5281a5292a8288455d9d1ab6"

sys.path.insert(0, str(HERE))
import build_comparison as bc  # noqa: E402


def scan_code(code: str):
    feats = set()
    try:
        tree = ast.parse(code)
    except SyntaxError:
        feats.add("syntax_error_example")
        if "input(" in code:
            feats.add("input")
        if "open(" in code:
            feats.add("open")
        return feats, []
    imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name):
                if node.func.id in {"input", "open", "print", "eval", "exec", "next", "iter", "breakpoint"}:
                    feats.add(node.func.id)
        elif isinstance(node, ast.Import):
            for a in node.names:
                imports.append(a.name.split(".")[0])
                feats.add("import:" + a.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            mod = (node.module or "").split(".")[0]
            if mod:
                imports.append(mod)
                feats.add("import:" + mod)
        elif isinstance(node, ast.Raise):
            feats.add("raise")
        elif isinstance(node, ast.Try):
            feats.add("try")
        elif isinstance(node, ast.With):
            feats.add("with")
        elif isinstance(node, ast.Yield) or isinstance(node, ast.YieldFrom):
            feats.add("yield")
        elif isinstance(node, ast.While):
            feats.add("while")
        elif isinstance(node, ast.Global) or isinstance(node, ast.Nonlocal):
            feats.add("scope_kw")
        elif isinstance(node, ast.ClassDef):
            feats.add("class")
    if "__name__" in code:
        feats.add("dunder_name")
    if "sys.stdin" in code or "sys.stdout" in code:
        feats.add("sys_std")
    return feats, imports


def main():
    part1 = set(json.loads((HERE / "part1-ids.json").read_text(encoding="utf-8")))
    additions = json.loads((HERE / "part1-runner-additions.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as tmp:
        old = Path(tmp) / "r7"
        subprocess.run(["git", "worktree", "add", "--detach", str(old), SOURCE], cwd=ROOT, check=True)
        try:
            bc.run_build(old, "scripts/build_redesign_r3.py")
            original = (old / "r3-build/index.html").read_text(encoding="utf-8")
            _, base = bc.data(original, "data")
            rm = re.search(r'<script[^>]*id="runner-data"[^>]*>(.*?)</script>', original, re.S)
            runner = json.loads(rm.group(1))
        finally:
            subprocess.run(["git", "worktree", "remove", "--force", str(old)], cwd=ROOT, check=False)

    p1_lessons = [l for l in base if l.get("stable_id") in part1]
    id_to_sid = {l["id"]: l["stable_id"] for l in p1_lessons}

    runner_feat_counts = Counter()
    runner_feat_sids = defaultdict(list)
    runner_missing = []
    input_examples = []
    open_examples = []
    total_examples = 0

    for l in p1_lessons:
        sid = l["stable_id"]
        lid = l["id"]
        exs = list(runner.get(lid, [])) + list(additions.get(sid, []))
        if not exs:
            runner_missing.append((sid, lid, l["title"]))
        for i, ex in enumerate(exs):
            total_examples += 1
            feats, _ = scan_code(ex["code"])
            for f in feats:
                runner_feat_counts[f] += 1
                if sid not in runner_feat_sids[f]:
                    runner_feat_sids[f].append(sid)
            if "input" in feats:
                input_examples.append({"sid": sid, "title": ex["title"], "code": ex["code"]})
            if "open" in feats:
                open_examples.append({"sid": sid, "title": ex["title"]})

    # Also scan body <pre><code> blocks in Part I (after remix/stage2 edits if we want, or base+stage2)
    body_feat_counts = Counter()
    body_feat_sids = defaultdict(list)
    for l in p1_lessons:
        sid = l["stable_id"]
        for m in re.finditer(r"<pre[^>]*><code[^>]*>(.*?)</code></pre>", l.get("body", ""), re.S):
            import html
            code = html.unescape(re.sub(r"<[^>]+>", "", m.group(1)))
            feats, _ = scan_code(code)
            for f in feats:
                body_feat_counts[f] += 1
                if sid not in body_feat_sids[f]:
                    body_feat_sids[f].append(sid)

    out = {
        "part1_sections": len(p1_lessons),
        "runner_examples_total": total_examples,
        "runner_missing_sections": runner_missing,
        "runner_feature_counts": dict(runner_feat_counts.most_common()),
        "runner_feature_sids": {k: v for k, v in sorted(runner_feat_sids.items()) if k in {"input", "open", "with", "raise", "try", "yield", "while", "dunder_name", "syntax_error_example"} or k.startswith("import:")},
        "input_examples": input_examples,
        "open_examples": open_examples,
        "body_feature_counts": dict(body_feat_counts.most_common()),
        "body_input_sids": body_feat_sids.get("input", []),
        "body_open_sids": body_feat_sids.get("open", []),
        "body_imports": {k: v for k, v in sorted(body_feat_sids.items()) if k.startswith("import:")},
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
