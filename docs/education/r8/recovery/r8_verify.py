"""Unified sequential verification runner for Pythonを読む (R8).

Runs only the checks needed for the current change scope, prints compact
pass/fail summaries + SHA256, and avoids burning context with ad-hoc shell chains.

Usage:
  python3 docs/education/r8/recovery/r8_verify.py --mode docs
  python3 docs/education/r8/recovery/r8_verify.py --mode part2 --chapters B03 B04
  python3 docs/education/r8/recovery/r8_verify.py --mode part1
  python3 docs/education/r8/recovery/r8_verify.py --mode full
"""
from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys
import time
from pathlib import Path

REC = Path(__file__).resolve().parent
ROOT = REC.parents[3]
PY = sys.executable


def run_step(name: str, cmd: list[str], quiet_on_pass: bool = True) -> bool:
    t0 = time.monotonic()
    proc = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True)
    dt = time.monotonic() - t0
    ok = proc.returncode == 0
    tag = "PASS" if ok else "FAIL"
    print(f"[{tag}] {name} ({dt:.1f}s)")
    if not ok:
        out = (proc.stdout + "\n" + proc.stderr).strip()
        # Show the tail to keep context compact
        lines = out.splitlines()
        for line in lines[-35:]:
            print("  ", line)
    elif not quiet_on_pass and proc.stdout.strip():
        for line in proc.stdout.strip().splitlines()[-15:]:
            print("  ", line)
    return ok


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("docs", "part1", "part2", "full"), default="docs")
    ap.add_argument("--out", default="/tmp/r8-build", help="Build output directory")
    ap.add_argument("--chapters", nargs="*", help="Part II chapters for depth/consistency checks")
    ap.add_argument("--strict-tone", action="store_true", help="Fail on Part II tone/analogy hits")
    args = ap.parse_args()

    out_dir = Path(args.out)
    built_html = out_dir / "python-yomu-remix.html"
    ch_args = ["--chapters", *args.chapters] if args.chapters else []
    tone_args = ["--strict-tone"] if args.strict_tone else []

    steps: list[tuple[str, list[str], bool]] = [
        ("check_lock", [PY, str(REC / "check_lock.py")], True),
        ("audit_consistency", [PY, str(REC / "audit_consistency.py"), *ch_args, *tone_args], False),
    ]

    if args.mode in ("part1", "part2", "full"):
        steps.append(("build_remix", [PY, str(REC / "build_remix.py"), str(out_dir)], True))

    if args.mode in ("part1", "full"):
        steps.append(("check_openings", [PY, str(REC / "check_openings.py"), "--max-flagged", "0", str(built_html)], False))
        steps.append(("audit_part1_depth", [PY, str(REC / "audit_part1_depth.py")], False))

    if args.mode in ("part2", "full"):
        depth_cmd = [PY, str(REC / "audit_part2_depth.py"), str(built_html)]
        if args.chapters:
            depth_cmd += ["--chapters", *args.chapters]
        else:
            depth_cmd += ["--chapters", "B01", "B02", "B03", "B04", "B05", "B06", "B07", "B08"]
        steps.append(("audit_part2_depth", depth_cmd, False))
        steps.append(("test_part2_glossary", [PY, str(REC / "test_part2_glossary.py"), str(out_dir)], True))

    if args.mode in ("part1", "part2", "full"):
        steps.append(("test_remix", [PY, str(REC / "test_remix.py"), str(out_dir)], True))

    for name, cmd, quiet in steps:
        if not run_step(name, cmd, quiet_on_pass=quiet):
            print(f"\nABORTED at step: {name}")
            return 1

    if args.mode in ("part1", "part2", "full") and built_html.is_file():
        b = built_html.read_bytes()
        sha = hashlib.sha256(b).hexdigest()
        print(f"\nBUILD OK: {built_html} | chars={len(b.decode('utf-8'))} | bytes={len(b)} | sha256={sha}")
    else:
        print(f"\nDOCS CHECK OK (mode={args.mode})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
