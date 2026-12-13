"""Execute every full code block in the rewritten lesson bodies independently."""
import html
import json
import re
import subprocess
import sys

def check_rewritten_bodies(lessons, root):
    expected = json.loads((root/'tests/rewritten_body_examples.json').read_text(encoding='utf-8'))
    by_id = {l['id']: l for l in lessons}
    count = 0
    for lid, checks in expected.items():
        body = by_id[lid]['body']
        blocks = list(re.finditer(r'<pre><code>([\s\S]*?)</code></pre>', body))
        assert len(blocks) == len(checks), (lid, len(blocks), len(checks))
        for i, (block, spec) in enumerate(zip(blocks, checks)):
            code = html.unescape(block.group(1))
            out = spec if isinstance(spec, str) else spec['out']
            error = None if isinstance(spec, str) else spec.get('error')
            stdin = '' if isinstance(spec, str) else spec.get('stdin', '')
            wanted = out + '\n' if out else ''
            p = subprocess.run([sys.executable, '-W', 'error', '-c', code],
                               input=stdin, capture_output=True, text=True, encoding='utf-8', timeout=5)
            assert p.stdout == wanted, (lid, i, code, p.stdout, wanted)
            if error:
                assert p.returncode != 0 and re.search(r'^'+re.escape(error)+r':', p.stderr, re.M), (lid,i,p.stderr)
            else:
                assert p.returncode == 0 and not p.stderr, (lid,i,p.stderr)
            # When an output immediately follows the code, verify the displayed text too.
            following = body[block.end():]
            display = re.match(r'\s*<div class="edu-terminal"><span>画面出力</span><pre>([\s\S]*?)</pre></div>', following)
            if display:
                assert html.unescape(display.group(1)) == out, (lid,i,'displayed output differs')
            count += 1
    print(f'Rewritten lesson code: {count} blocks across {len(expected)} lessons verified')
    subprocess.run([sys.executable, str(root/'tests/chapter56_semantics.py')], check=True)
    subprocess.run([sys.executable, str(root/'tests/chapter78_semantics.py')], check=True)
