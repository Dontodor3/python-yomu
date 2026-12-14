"""Small, disposable reading views. Only the full R6 packet can authorize a pass."""
import argparse
import json
import r6_pipeline as p

ORDER = ('reader', 'source', 'implementation')


def compact(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':'))


def folder(x):
    return p.WORK / 'focus' / p.safe(x['id']) / x['fingerprint']


def next_role(x):
    """Reuse recorded passes only for the exact same packet. Stop on first defect."""
    if not x['lesson'] or x['links']['structural_errors']:
        return 'author'
    missing = []
    failed = False
    for role in ORDER:
        path = p.review_path(x['id'], role)
        if not path.exists():
            missing.append(role)
            continue
        r = p.load(path)
        if r['fingerprint'] != x['fingerprint']:
            missing.append(role)
        elif not p.validate(x, role, r):
            if r['verdict'] == 'blocked' or any(c['status']=='blocked' for c in r['checks']):
                return 'blocked'
            failed = True
    if failed:
        return 'author'
    if not missing:
        return 'approved'
    if len(missing) == len(ORDER) and not (folder(x) / 'authored.json').exists():
        return 'author'
    return missing[0]


def views(x):
    # Keep every lesson field, including HTML, distractors and closed details.
    shared = {k: x[k] for k in ('id', 'fingerprint', 'path', 'plan', 'lesson')}
    links = x['links']
    index = {key: [term['name'], term.get('definition', '')]
             for key, term in x['dictionary'].items()}
    # Preserve even ambiguous/unlinked occurrences, with original IDs for record.
    evidence = {
        'columns': ['id', 'block', 'start', 'end', 'surface', 'linked'],
        'blocks': [b['text'] for b in links['blocks']],
        'groups': {key: [[h['id'], h['block'], h['start'], h['end'], h['surface'], h['linked']]
                         for h in hits] for key, hits in links['groups'].items()},
        'structural_errors': links['structural_errors'],
    }
    return {'lesson': shared, 'terms': index, 'links': evidence, 'dictionary': x['dictionary']}


def prepare(x):
    out = folder(x)
    out.mkdir(parents=True, exist_ok=True)
    sizes = {}
    for name, data in views(x).items():
        raw = compact(data).encode()
        (out / (name + '.json')).write_bytes(raw)
        sizes[name] = len(raw)
    return sizes


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--id', required=True)
    parser.add_argument('--authored', action='store_true', help='mark author pass complete, never a review')
    args = parser.parse_args()
    project = p.Project()
    if args.id not in project.ids:
        parser.error('unknown lesson')
    x = p.write_packet(project, args.id)
    sizes = prepare(x)
    if args.authored:
        if not x['lesson'] or x['links']['structural_errors']:
            parser.error('missing lesson or structural issues')
        p.dump(folder(x) / 'authored.json', {'fingerprint': x['fingerprint']})
    print(compact(dict(path=folder(x).relative_to(p.ROOT).as_posix(),
                       next=next_role(x), bytes=sizes,
                       full_bytes=(p.WORK / 'packets' / (args.id + '.json')).stat().st_size,
                       structural_errors=len(x['links']['structural_errors']))))


if __name__ == '__main__':
    main()
