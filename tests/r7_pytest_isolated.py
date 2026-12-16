"""Run the actual chapter 18 pytest lesson in clean, separate temporary roots."""
import json, os, sys, subprocess, tempfile, hashlib, re
from pathlib import Path
from html import escape
ROOT=Path(__file__).resolve().parents[1]
FIXTURE=ROOT/"tests/fixtures/r7-chapter18-pytest.json"
def run():
    fixture=json.loads(FIXTURE.read_text(encoding="utf-8"))
    path=ROOT/"src/redesign-r3/chapter18.json"
    if not path.exists():
        path=ROOT/"docs/education/r7/drafts/chapter18.json"
    lesson=next(l for l in json.loads(path.read_text(encoding="utf-8")) if l["stable_id"]=="pytest-use")
    for name,code in fixture["files"].items():
        assert name in lesson["body"] and escape(code,quote=False) in lesson["body"],name
    import pytest
    assert pytest.__version__==fixture["pytest"]
    results=[]
    for case in fixture["expected"]:
        with tempfile.TemporaryDirectory(prefix="r7-pytest-") as directory:
            root=Path(directory)
            for name,code in fixture["files"].items():
                assert Path(name).name==name
                if name=="calc.py":
                    code=code.replace("n * 120",f"n * {case['multiplier']}")
                (root/name).write_text(code,encoding="utf-8")
            (root/"pytest.ini").write_text("[pytest]\n",encoding="utf-8")
            env={k:v for k,v in os.environ.items() if not k.startswith("PYTEST_") and k not in ("PYTHONPATH","PYTHONHOME")}
            env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"]="1"
            cmd=[sys.executable,"-B","-m","pytest","-q","-p","no:cacheprovider","-c","pytest.ini","test_calc.py"]
            p=subprocess.run(cmd,cwd=root,env=env,text=True,capture_output=True,timeout=30)
            assert p.returncode==case["exit_code"],p.stdout+p.stderr
            assert re.search(r"\b"+case["summary"]+r"\b",p.stdout),p.stdout
            if "assertion" in case:assert case["assertion"] in p.stdout,p.stdout
            results.append(dict(multiplier=case["multiplier"],exit_code=p.returncode,summary=case["summary"],stdout=p.stdout,stderr=p.stderr))
    report=dict(python=sys.version.split()[0],pytest=pytest.__version__,fixture_sha256=hashlib.sha256(FIXTURE.read_bytes()).hexdigest(),lesson_id=lesson["id"],results=results)
    out=ROOT/"r7-work"/"chapter18-pytest.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("PYTEST_ISOLATED",json.dumps(report,ensure_ascii=False))
if __name__=="__main__":run()
