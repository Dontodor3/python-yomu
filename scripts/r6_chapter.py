"""Chapter scheduler. Review calls are batched, verdicts remain per lesson."""
import argparse
import shutil
import subprocess
import sys
import r6_autopilot as auto
import r6_focus as focus
import r6_pipeline as p


def chapters(project):
    current, future = [], []
    for n, ch in enumerate(project.plan['chapters'], 1):
        row = (str(n), ch['lessons'])
        (current if any(k in project.current for k in ch['lessons']) else future).append(row)
    math = project.ids[len(project.order):]
    return current + ([('math', math)] if math else []) + future


def select(packets):
    states = {k: focus.next_role(x) for k, x in packets.items()}
    for role in ('blocked', 'author', *focus.ORDER):
        targets = [k for k, state in states.items() if state == role]
        if targets:
            return role, targets
    return 'approved', []


def record(packets, role, ids, results):
    # Validate the whole response before replacing any evidence.
    if role not in focus.ORDER or not ids or len(results) != len(ids):
        raise ValueError('Expected one independent verdict per requested lesson')
    by_id = {r['id']: r for r in results}
    if set(by_id) != set(ids):
        raise ValueError('Missing, duplicate or unexpected lesson')
    for k in ids:
        if not packets[k]['lesson']:
            raise ValueError('Unwritten lesson')
        p.validate(packets[k], role, by_id[k])
    for k in ids:
        p.dump(p.review_path(k, role), by_id[k])


def prepare(name, packets, role, ids):
    out = p.WORK / 'chapters' / name
    shared = {}
    index = {}
    for k, x in packets.items():
        index[k] = (x['lesson'] or x['plan'])['title']
        if k not in ids:
            continue
        view = focus.views(x)
        (out/'lessons').mkdir(parents=True,exist_ok=True)
        (out/'lessons'/(k+'.json')).write_text(focus.compact(view['lesson']),encoding='utf8')
        if role in ('implementation','author'):
            (out / 'lessons' / (k+'.links.json')).write_text(focus.compact(view['links']), encoding='utf8')
        if role != 'reader':
            shared.update(view['dictionary'])
    p.dump(out/'index.json', dict(chapter=name, titles=index, role=role, targets=ids))
    if shared:
        (out/'dictionary.json').write_text(focus.compact(shared),encoding='utf8')
    return out


def preflight():
    for script in ('check_education','check_curriculum_r3','check_r5_depth','build_redesign_r3'):
        log = p.WORK / (script + '.log')
        with log.open('wb') as stream:
            rc = subprocess.run([sys.executable, '-X', 'utf8', str(p.ROOT/'scripts'/(script+'.py'))],
                                cwd=p.ROOT, stdout=stream, stderr=subprocess.STDOUT).returncode
        if rc:
            raise SystemExit(f'{script} failed. Inspect {log} before requesting review.')


def batch(name, packets, role, ids, out):
    path = out.relative_to(p.ROOT).as_posix()
    task = (f'Only chapter {name}, targets {ids}. Read {path}/index.json and each target '
            f'{path}/lessons/<id>.json in full. Follow docs/education/r6-efficient.md. '
            'Check shared prerequisites, neighboring sections and cross-section transfer. '
            'No subagents, commits, push or publication. ')
    before = auto.snapshot(p.Project())
    guard = auto.protected()
    if role == 'author':
        auto.agent(task + 'Author only. Research once for the chapter. Inspect prior defects, '
                   'history, shared dictionary and *.links.json. Repair all issues, update R5 '
                   'records, preserve old assets. Never edit src/lessons or the archived math course. '
                   'Verify examples, UI and real runtime. '
                   'Do not edit protected policies or reviews.', out/'author')
    else:
        specific = {
            'reader':'Read as a beginner in order. Check each transition, prerequisites and counterexamples.',
            'source':'Check actual legacy assets, references, research, specifications and definitions.',
            'implementation':'Check UI, runtime, exercises, figures, dictionary.json and every '
            'candidate group in each <id>.links.json. Decide each using original occurrence ID, '
            'first technical use and specific reason. Missing or misplaced links must fail.'
        }[role]
        result = auto.agent(task + f'Independent {role}. R5 items {p.ROLES[role]} for EACH target. '
                            + specific + ' Return reviews with one record per target, exact anchors, '
                            'brief concrete evidence, repairs. No author notes or other verdicts. '
                            'Fail defects, block missing evidence. Only implementation returns '
                            'link decisions, others []. No edits.', out/role, role, batch=True)
    if guard != auto.protected():
        raise RuntimeError('Protected files changed')
    project = p.Project()
    after = auto.snapshot(project)
    allowed = set(ids) if role == 'author' and name != 'math' else set()
    if any(before.get(k)!=after.get(k) for k in (before.keys() | after.keys()) - allowed):
        raise RuntimeError('Unassigned lesson changed')
    latest = {k: project.packet(k) for k in packets}
    if role != 'author':
        record(latest, role, ids, result['reviews'])
        return
    for k in ids:
        x = latest[k]
        if not x['lesson'] or x['links']['structural_errors']:
            raise SystemExit(f'{k}: missing content or broken cards. Fix before review.')
        if x['fingerprint']==packets[k]['fingerprint'] and any(
            path.exists() and p.load(path)['fingerprint']==x['fingerprint']
            and not p.validate(x,r,p.load(path))
            for r in focus.ORDER for path in [p.review_path(k,r)]):
            raise SystemExit(f'{k}: unchanged rejection. No automatic retry.')
    preflight()
    for k in ids:
        p.dump(focus.folder(latest[k])/'authored.json', {'fingerprint':latest[k]['fingerprint']})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--prepare', action='store_true', help='write views only, no agents')
    parser.add_argument('--chapter', help='display number or math, for inspection only')
    parser.add_argument('--max-calls', type=int, default=4)
    parser.add_argument('--max-rounds', type=int, default=1)
    parser.add_argument('--max-chapters', type=int, default=1)
    args = parser.parse_args()
    if min(args.max_calls,args.max_chapters,args.max_rounds)<1:
        parser.error('positive limits required')
    if args.chapter and not (args.dry_run or args.prepare):
        parser.error('--chapter is for inspection only')
    calls = 0
    rounds = {}
    while True:
        project = p.Project()
        queue = chapters(project)
        if args.chapter and args.chapter not in dict(queue):
            parser.error('unknown chapter')
        for name, keys in queue:
            if args.chapter and args.chapter != name:
                continue
            packets = {k: project.packet(k) for k in keys}
            role, ids = select(packets)
            if role != 'approved' or args.chapter:
                break
        else:
            print('All records current. Full release checks still required.')
            return
        print('Chapter',name,role,ids,'calls used',calls,flush=True)
        if args.dry_run or role=='approved':
            return
        if not args.prepare and (role=='blocked' or calls>=args.max_calls or
                (name not in rounds and len(rounds)>=args.max_chapters) or
                (role=='author' and rounds.get(name,0)>=args.max_rounds)):
            raise SystemExit('Checkpoint. Pending work remains. No release.')
        out = prepare(name, packets, role, ids)
        if args.prepare:
            print(out)
            return
        if p.git('branch','--show-current').strip()!='rebuild/v14' or not shutil.which('codex'):
            raise SystemExit('Requires rebuild/v14 and Codex CLI')
        if not (p.WORK/'history-index.json').exists():
            p.history()
        rounds[name] = rounds.get(name,0) + int(role=='author')
        batch(name,packets,role,ids,out)
        calls += 1


if __name__=='__main__':
    main()
