"""Register Pythonを読む R8 skills locally in Antigravity global config.

Keeps canonical SKILL.md files inside docs/education/r8/recovery/antigravity-skills/
so repository .agents/skills/ and check_lock.py remain untouched.

Usage:
    python docs/education/r8/recovery/antigravity-skills/setup_local_skills.py
    python docs/education/r8/recovery/antigravity-skills/setup_local_skills.py --verify
"""
import argparse
import json
import sys
from pathlib import Path

SKILLS_DIR = Path(__file__).resolve().parent
EXPECTED_SKILLS = [
    "python-yomu-author",
    "python-yomu-interactive",
    "python-yomu-preserve",
    "python-yomu-resume",
]
GLOBAL_CONFIG_DIR = Path.home() / ".gemini" / "config"
SKILLS_JSON = GLOBAL_CONFIG_DIR / "skills.json"


def check_canonical():
    missing = []
    for name in EXPECTED_SKILLS:
        sm = SKILLS_DIR / name / "SKILL.md"
        if not sm.is_file():
            missing.append(str(sm))
            continue
        text = sm.read_text(encoding="utf-8")
        assert text.startswith("---\n"), f"Missing YAML frontmatter: {sm}"
        assert f"name: {name}" in text, f"Frontmatter name mismatch: {sm}"
        assert "description:" in text, f"Missing description: {sm}"
    if missing:
        raise SystemExit("Missing canonical SKILL.md: " + ", ".join(missing))
    print(f"PASS canonical skills present ({len(EXPECTED_SKILLS)}): {SKILLS_DIR.as_posix()}")


def register():
    check_canonical()
    GLOBAL_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    if SKILLS_JSON.is_file():
        cfg = json.loads(SKILLS_JSON.read_text(encoding="utf-8"))
    else:
        cfg = {}
    entries = cfg.setdefault("entries", [])
    target = SKILLS_DIR.as_posix()
    existing_paths = {e.get("path") for e in entries if isinstance(e, dict)}
    if target not in existing_paths:
        entries.append({"path": target})
    SKILLS_JSON.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"REGISTERED in {SKILLS_JSON}: {target}")


def verify():
    check_canonical()
    assert SKILLS_JSON.is_file(), f"Not registered: {SKILLS_JSON}"
    cfg = json.loads(SKILLS_JSON.read_text(encoding="utf-8"))
    target = SKILLS_DIR.as_posix()
    matched = [e for e in cfg.get("entries", []) if isinstance(e, dict) and e.get("path") == target]
    assert matched, f"Path {target} not found in {SKILLS_JSON}"
    for name in EXPECTED_SKILLS:
        sm = Path(target) / name / "SKILL.md"
        assert sm.is_file(), f"Unreachable skill: {sm}"
    print(f"PASS local registration verified: {SKILLS_JSON} -> {target}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()
    if args.verify:
        verify()
    else:
        register()
        verify()


if __name__ == "__main__":
    main()
