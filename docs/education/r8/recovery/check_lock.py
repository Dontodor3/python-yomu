"""Recovery lock: fail on changes outside recovery scope."""
import json, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
POL=ROOT/'docs/education/r8/RECOVERY-LOCK.json'
BASE='b979de39bee7a3f4ac1e85701dacf6288e5c549b'
FROZEN={"docs/education/r8/prototype/integrated-v7-headings.json":"41b5324940910286bfc96549d50530aa36199f77","docs/education/r8/prototype/integrated-v7-headings.html":"c0d40c453c3fe680ef4fc792ddaa78e4246780c4"}
ALLOWED={'AGENTS.md','HANDOFF.md','.gitignore','.agents/environment.json','docs/education/r8/WORKFLOW.md','docs/education/r8/CONTINUITY.md','docs/education/r8/PROGRESS.json','docs/education/r8/RECOVERY-POLICY.md','docs/education/r8/RECOVERY-LOCK.json','docs/education/r8/recovery/check_lock.py','.github/workflows/r8-recovery-lock.yml'}
def allowed(path):
    return path in ALLOWED or path.startswith('docs/education/r8/reviews/') or path.startswith('docs/education/r8/recovery/')
def check_paths(paths):
    return [p for p in paths if not allowed(p)]
def git(*args):
    return subprocess.check_output(['git','-C',str(ROOT),*args],text=True).strip()
def selftest():
    assert not check_paths(['HANDOFF.md','docs/education/r8/recovery/comparison.html'])
    assert check_paths(['docs/education/r8/prototype/integrated-v7-headings.json'])
    assert check_paths(['src/redesign-r3/chapter1.json','index.html'])
    assert check_paths(['docs/education/r8/MIGRATION.json'])
    print('PASS lock negative/positive path cases')
if __name__=='__main__':
    selftest()
    lock=json.loads(POL.read_text(encoding='utf-8'))
    assert lock['status']=='PART_I_AND_PART_II_B01_B08_AUTHORIZED'
    assert lock['authorization']['candidate']=='a072cf892db8e7f33a26044534efcfea3d2f24a5'
    assert lock['authorization']['scope'].startswith('第Ⅰ部Python本編および第Ⅱ部B01〜B08')
    assert set(lock['authorization']['excludes'])=={'第Ⅱ部B09〜B14本文改訂','情報数学','正式公開','main統合','gh-pages更新'}
    for path,blob in FROZEN.items():
        assert git('hash-object',path)==blob, f'Frozen prototype modified: {path}'
    paths=git('diff','--name-only',BASE,'HEAD').splitlines()
    paths+=git('diff','--name-only','HEAD').splitlines()
    paths+=git('ls-files','--others','--exclude-standard').splitlines()
    bad=check_paths(paths)
    assert not bad, 'Non-recovery files changed: '+repr(bad)
    print('PASS frozen candidate and recovery-only change scope')
