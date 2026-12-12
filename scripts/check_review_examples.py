"""Check added explanatory examples using independently specified output."""
import html
import json
import re
import subprocess
import sys

def check_review_examples(lessons, root):
    expected = json.loads((root/'tests/education_snippets.json').read_text(encoding='utf-8'))
    found = {}
    for lesson in lessons:
        lid = lesson['id']
        marker = f'<section class="standalone-example" data-example-id="{lid}-review14">'
        if marker not in lesson['body']:
            continue
        body = lesson['body'].split(marker, 1)[1].split('</section>', 1)[0]
        code = re.findall(r'<pre><code>([\s\S]*?)</code></pre>', body)
        if not code:
            continue
        assert len(code) == 1, (lid, 'multiple new code blocks')
        found[lid] = html.unescape(code[0])
    assert set(found) == set(expected), (set(found)-set(expected),set(expected)-set(found))
    for lid, code in found.items():
        run = subprocess.run([sys.executable, '-W', 'error', '-c', code], capture_output=True, text=True, encoding='utf-8', timeout=5)
        assert run.returncode == 0 and run.stdout == expected[lid] and not run.stderr, (lid,run.stdout,run.stderr,expected[lid])
    print(f'Explanatory snippets: {len(found)} exact outputs verified')
