"""Real CPython verification of the Python harness embedded in worker_upgrade.js.

No mocks: extracts the exact JS template literal string and executes run_lesson() directly.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORKER = HERE / "worker_upgrade.js"


def load_harness():
    js = WORKER.read_text(encoding="utf-8")
    m = re.search(r"const harness = `([\s\S]*?)`;", js)
    assert m, "harness template literal not found"
    raw = m.group(1)
    # Unescape JS template literal escapes (\\n -> \n, \\r -> \r, \\ -> \)
    return raw.replace("\\\\", "\\")


def run_case(harness, code, stdin=""):
    g = {"__lesson_source__": code, "__lesson_stdin__": stdin}
    res_json = eval(compile(harness.split("\njson.dumps(")[1].rsplit("\n", 1)[0].replace("json.dumps(", "json.dumps("), "<expr>", "eval"), {}) if False else None
    ns = {"__lesson_source__": code, "__lesson_stdin__": stdin}
    exec(harness.rsplit("\njson.dumps(", 1)[0], ns)
    return ns["run_lesson"](code, stdin)


def main():
    h = load_harness()

    # 1. Normal print + no error
    r = run_case(h, "print(120 * 4)")
    assert r["stdout"] == "480\n", r
    assert r["error"] is None, r

    # 2. Single input() with prompt
    r = run_case(h, "x = input('個数: ')\nprint(int(x) * 120)", "4\n")
    assert r["stdout"] == "個数: 480\n", r
    assert r["error"] is None, r
    assert r["stdin_used"] == 1 and r["stdin_total"] == 1, r

    # 3. Multiple inputs, NO duplicated side effects
    r = run_case(h, "print('start')\na = input()\nb = input()\nprint(repr(a), repr(b))", "120\n\n")
    assert r["stdout"] == "start\n'120' ''\n", r
    assert r["error"] is None, r
    assert r["stdin_used"] == 2 and r["stdin_total"] == 2, r

    # 4. Empty input line vs EOFError (missing line)
    r = run_case(h, "a = input()\nb = input()", "only-one\n")
    assert r["error"] is not None and r["error"]["type"] == "EOFError", r
    assert r["error"]["line"] == 2, r

    r = run_case(h, "a = input()", "")
    assert r["error"] is not None and r["error"]["type"] == "EOFError", r

    # 5. ValueError on invalid int(input()) with exact source_line
    r = run_case(h, "raw = input()\nqty = int(raw)\nprint(qty)", "abc\n")
    assert r["error"] is not None and r["error"]["type"] == "ValueError", r
    assert r["error"]["line"] == 2, r
    assert r["error"]["source_line"] == "qty = int(raw)", r

    # 6. SyntaxError line + source_line
    r = run_case(h, "x = 1\nif x == 1\n    print(x)")
    assert r["error"] is not None and r["error"]["type"] == "SyntaxError", r
    assert r["error"]["line"] == 2, r

    # 7. Isolated virtual files created, listed, and isolated across runs
    r = run_case(h, "with open('memo.txt', 'x', encoding='utf-8') as f:\n    f.write('hello')")
    assert r["error"] is None, r
    assert any(f["path"] == "memo.txt" and "hello" in f["preview"] for f in r["files"]), r

    r2 = run_case(h, "open('memo.txt', 'r', encoding='utf-8')")
    assert r2["error"] is not None and r2["error"]["type"] == "FileNotFoundError", r2

    # 8. 'x' mode rejects existing file in same run
    r3 = run_case(h, "open('a.txt', 'x').write('1')\nopen('a.txt', 'x').write('2')")
    assert r3["error"] is not None and r3["error"]["type"] == "FileExistsError", r3

    # 9. Local module import works and does not leak sys.modules across runs
    r4 = run_case(h, "open('_tmod.py', 'w').write('print(\"loaded\")\\nVAL=42\\n')\nimport _tmod\nprint(_tmod.VAL)")
    assert r4["stdout"] == "loaded\n42\n" and r4["error"] is None, r4
    r5 = run_case(h, "import _tmod")
    assert r5["error"] is not None and r5["error"]["type"] == "ModuleNotFoundError", r5

    # 10. Output truncation
    r6 = run_case(h, "print('x' * 20000)")
    assert "[出力の上限に達しました]" in r6["stdout"], r6["stdout"][-60:]

    print("PASS worker harness CPython 3.12 verification (10/10 cases)")


if __name__ == "__main__":
    main()
