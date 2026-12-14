from pathlib import Path
import subprocess,json,hashlib
def git(*a):return subprocess.check_output(['git',*a],text=True)
root=Path('r3-build');root.mkdir(exist_ok=True)
prefixes=('src/lessons/1.','src/lessons/2.','src/lessons/5.','src/lessons/6.','src/redesign-r1/','src/redesign-r3/')
commits=git('log','--all','--format=%H','--','src/lessons','src/redesign-r1','src/redesign-r3').splitlines()
files={}
for commit in commits:
 for line in git('ls-tree','-r',commit,'src/lessons','src/redesign-r1','src/redesign-r3').splitlines():
  meta,path=line.split('\t',1)
  if not path.startswith(prefixes) or not path.endswith('.json'):continue
  blob=meta.split()[-1]
  files.setdefault(path,{}).setdefault(blob,commit)
data={'scope':'取得可能なGit履歴の対象JSONの異版一覧。意味単位の比較完了を示すものではない。','commits':len(commits),'paths':len(files),'unique_path_blob_pairs':sum(map(len,files.values())),'files':files}
(root/'historical-inventory.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
print({k:v for k,v in data.items() if k!='files'})
