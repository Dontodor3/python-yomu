"""Apply targeted R8 chapter 1–4 enrichment without replacing existing assets."""
from collections import defaultdict
import html
import re

ERROR = re.compile(r'<p[^>]*class="[^"]*r3-error[^"]*"[^>]*>.*?</p>', re.S)
CODE = re.compile(r'<pre[^>]*>\s*<code[^>]*>(.*?)</code>\s*</pre>', re.S)

def apply_stage2a(lessons, part1, data):
    by_sid = {l.get("stable_id"): l for l in lessons if l.get("stable_id") in part1}
    grouped = defaultdict(list)
    for error in data["errors"]:
        grouped[error["sid"]].append(error)
    esc = html.escape
    for sid, records in grouped.items():
        lesson = by_sid[sid]
        body = lesson["body"]
        matches = list(ERROR.finditer(body))
        assert len(matches) == len(records), (sid, len(matches), len(records))
        for match, e in reversed(list(zip(matches, records))):
            code = list(CODE.finditer(body[:match.start()]))[-1]
            assert html.unescape(code.group(1)).strip() == e["code"].strip(), (sid, e["code"])
            output = esc(e["output"].rstrip("\n")) if e["output"] else "（表示なし）"
            replacement = (
                '<div class="r8-error-diagnosis"><p class="r3-error"><strong>'
                '実際のエラーメッセージ</strong>（Python '+esc(data["python"])+'・最終行）</p>'
                '<pre><code>'+esc(e["actual_message"])+'</code></pre>'
                '<p><strong>原因：</strong>実行例の'+str(e["line"])+'行目。'+esc(e["cause"])+'</p>'
                '<p><strong>修正コード：</strong></p><pre><code>'+esc(e["fix"])+'</code></pre>'
                '<p><strong>修正後の結果：</strong></p><pre><code>'+output+'</code></pre></div>'
            )
            body = body[:match.start()] + replacement + body[match.end():]
        lesson["body"] = body
    for patch in data["body"]:
        lesson = by_sid[patch["sid"]]
        before = patch["before"]
        if before is None:
            lesson["body"] += "\n" + patch["html"]
        else:
            assert lesson["body"].count(before) == 1, (patch["sid"], before)
            lesson["body"] = lesson["body"].replace(before, patch["html"]+"\n"+before, 1)
    for sid, field, old, new in data["references"]:
        lesson = by_sid[sid]
        assert lesson[field].count(old) == 1, (sid, old)
        lesson[field] = lesson[field].replace(old, new, 1)
    return lessons
