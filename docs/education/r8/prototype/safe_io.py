"""Teaching fixture only: private, trusted temporary directory, no concurrent writers."""
import csv
import json
from pathlib import Path
import re


def collect(root):
    root = Path(root)
    source = root / 'input.csv'
    output = root / 'result.json'
    if root.is_symlink() or not root.is_dir():
        raise ValueError('unsuitable fixture')
    if source.is_symlink() or not source.is_file():
        raise ValueError('unsuitable input')
    if output.exists() or output.is_symlink():
        raise FileExistsError('output already exists')
    total = 0
    with source.open('r', encoding='utf-8', newline='') as stream:
        rows = csv.reader(stream, strict=True)
        if next(rows, None) != ['quantity']:
            raise ValueError('invalid header')
        for row in rows:
            if len(row) != 1 or re.fullmatch('[0-9]+', row[0]) is None:
                raise ValueError('invalid quantity')
            total += int(row[0])
    payload = json.dumps({'total': total}) + '\n'
    created = False
    try:
        with output.open('x', encoding='utf-8', newline='\n') as stream:
            created = True
            stream.write(payload)
    except BaseException:
        if created:
            output.unlink()
        raise
    return total
