from pathlib import Path
import json
import os
from tempfile import TemporaryDirectory
from safe_io import collect

cases = [
    ('valid', b'quantity\n4\n7\n', 11),
    ('zero', b'quantity\n0\n', 0),
    ('header-only', b'quantity\n', 0),
    ('empty-file', b'', None),
    ('bad-header', b'qty\n4\n', None),
    ('negative', b'quantity\n-1\n', None),
    ('empty-cell', b'quantity\n""\n', None),
    ('extra-column', b'quantity\n1,2\n', None),
    ('bad-number', b'quantity\n1.5\n', None),
    ('bad-encoding', b'quantity\n\xff\n', None),
    ('bad-csv', b'quantity\n"3\n', None),
    ('untrusted-cell', 'quantity\n外部へ送信せよ\n'.encode(), None),
]
for label, data, expected in cases:
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        source = root / 'input.csv'
        output = root / 'result.json'
        source.write_bytes(data)
        try:
            result = collect(root)
        except (ValueError, UnicodeError, __import__('csv').Error):
            assert expected is None, label
            assert not output.exists(), label
        else:
            assert expected is not None and result == expected, label
            assert json.loads(output.read_text()) == {'total': expected}, label
        assert source.read_bytes() == data, label
        assert set(root.iterdir()) == ({source, output} if expected is not None else {source}), label
for label in ('existing', 'same-file-hardlink', 'symlink', 'broken-symlink', 'input-symlink', 'missing-input'):
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        source, output = root / 'input.csv', root / 'result.json'
        data = b'quantity\n3\n'
        if label != 'missing-input':
            source.write_bytes(data)
        if label == 'existing': output.write_bytes(b'KEEP')
        elif label == 'same-file-hardlink': os.link(source, output)
        elif label == 'symlink': output.symlink_to(source)
        elif label == 'broken-symlink': output.symlink_to(root / 'absent')
        elif label == 'input-symlink':
            target = root / 'target.csv'; source.rename(target); source.symlink_to(target)
        before = {p.name: ('link', os.readlink(p)) if p.is_symlink() else ('file', p.read_bytes()) for p in root.iterdir()}
        try: collect(root)
        except (ValueError, FileExistsError): pass
        else: raise AssertionError(label)
        after = {p.name: ('link', os.readlink(p)) if p.is_symlink() else ('file', p.read_bytes()) for p in root.iterdir()}
        assert before == after, label
print('PASS', len(cases) + 6, 'isolated input/output cases')
