#!/usr/bin/env python3
"""Export exact text-source history from a local full Git clone.

No network, no repository writes. Output outside the working tree.
Each distinct blob is saved once; each commit gets a complete path->blob manifest.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

PATHS = ["src", "docs", "tests", "scripts", "AGENTS.md", "README.md",
         "CHANGELOG.md", "DEPLOYMENT.md", "VALIDATION.md", "site/version.json",
         ".github/workflows", "baseline.json"]

def git(*args):
    return subprocess.check_output(["git", *args])

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--ref", default="main")
    args = parser.parse_args()
    root = Path(git("rev-parse", "--show-toplevel").decode().strip()).resolve()
    if git("rev-parse", "--is-shallow-repository").strip() == b"true":
        raise SystemExit("Full clone required: git fetch --unshallow")
    dest = args.output.resolve()
    if dest == root or root in dest.parents:
        raise SystemExit("Choose an output directory outside the repository")
    tip = git("rev-parse", "--verify", args.ref + "^{commit}").decode().strip()
    commits = git("rev-list", "--reverse", "--topo-order", tip).decode().splitlines()
    algo = git("rev-parse", "--show-object-format").decode().strip()
    dest.mkdir(parents=True, exist_ok=False)
    blobs = dest / "blobs"
    manifests = dest / "commits"
    blobs.mkdir()
    manifests.mkdir()
    index = []
    for sha in commits:
        tree = git("ls-tree", "-r", "-z", sha, "--", *PATHS)
        files = {}
        for entry in tree.split(b"\0"):
            if not entry:
                continue
            metadata, name = entry.split(b"\t", 1)
            mode, kind, oid = metadata.decode().split()
            if kind != "blob":
                continue
            oid_path = blobs / oid
            if not oid_path.exists():
                raw = git("cat-file", "blob", oid)
                header = ("blob " + str(len(raw)) + "\0").encode()
                if hashlib.new(algo, header + raw).hexdigest() != oid:
                    raise RuntimeError("Git blob hash mismatch: " + oid)
                oid_path.write_bytes(raw)
            files[name.decode("utf-8", errors="surrogateescape")] = {"blob": oid, "mode": mode}
        metadata = git("show", "-s", "--format=%H%n%P%n%cI%n%B", sha).decode("utf-8", errors="replace").split("\n", 3)
        manifest = {"commit": sha, "parents": metadata[1].split(),
                    "committed_at": metadata[2], "message": metadata[3],
                    "files": files}
        (manifests / (sha + ".json")).write_text(json.dumps(manifest, ensure_ascii=True, indent=2) + "\n", encoding="utf-8")
        index.append({"commit": sha, "committed_at": metadata[2],
                      "manifest": "commits/" + sha + ".json"})
    (dest / "index.json").write_text(json.dumps({"ref": args.ref, "tip": tip,
        "object_format": algo, "commits": index}, indent=2) + "\n", encoding="utf-8")
    print(f"Exported {len(commits)} commits, {len(list(blobs.iterdir()))} distinct blobs to {dest}")

if __name__ == "__main__":
    main()
