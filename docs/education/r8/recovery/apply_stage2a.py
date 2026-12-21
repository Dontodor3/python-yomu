"""Apply chapter-specific R8 enrichment without replacing existing assets."""
from collections import defaultdict
import html
import re

ERROR = re.compile(r'<p[^>]*class="[^"]*r3-error[^"]*"[^>]*>.*?</p>|<p>エラーの種類[^<]*</p>', re.S)
CODE = re.compile(r'<pre[^>]*>\s*<code[^>]*>(.*?)</code>\s*</pre>', re.S)

def diagnosis(e, version, include_source=False):
    esc = html.escape
    output = esc(e["output"].rstrip("\n")) if e["output"] else "（表示なし）"
    prefix = ""
    if include_source:
        prefix = '<h3>'+esc(e["title"])+'</h3><p>次は意図的な誤例です。</p><pre><code>'+esc(e["code"])+'</code></pre>'
    prior = e.get("original_stdout", "")
    partial = ('<p><strong>停止前の出力：</strong></p><pre><code>'+esc(prior.rstrip("\n"))+'</code></pre>') if prior else ""
    return (prefix +
        '<div class="r8-error-diagnosis">'+partial+'<p class="r3-error"><strong>'
        '実際のエラーメッセージ</strong>（Python '+esc(version)+'・最終行）</p>'
        '<pre><code>'+esc(e["actual_message"])+'</code></pre>'
        '<p><strong>原因：</strong>実行例の'+str(e["line"])+'行目。'+esc(e["cause"])+'</p>'
        '<p><strong>修正コード：</strong></p><pre><code>'+esc(e["fix"])+'</code></pre>'
        '<p><strong>修正後の結果：</strong></p><pre><code>'+output+'</code></pre></div>'
    )


def apply_stage2a(lessons, part1, data):
    by_sid = {l.get("stable_id"): l for l in lessons if l.get("stable_id") in part1}
    grouped = defaultdict(list)
    for error in data["errors"]:
        grouped[error["sid"]].append(error)
    for sid, records in grouped.items():
        lesson = by_sid[sid]
        body = lesson["body"]
        matches = list(ERROR.finditer(body))
        assert len(matches) == len(records), (sid, len(matches), len(records))
        for match, e in reversed(list(zip(matches, records))):
            code = list(CODE.finditer(body[:match.start()]))[-1]
            assert html.unescape(code.group(1)).strip() == e["code"].strip(), (sid, e["code"])
            replacement = diagnosis(e, data["python"])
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
    topics = {t["id"]: t for ts in data["details"].values() for t in ts}
    for e in data.get("new_errors", []):
        assert e["sid"] in by_sid
        section = diagnosis(e, data["python"], include_source=True)
        if "topic" in e:
            t = topics[e["topic"]]
            assert e["sid"] in t["sids"]
            t["html"] += section
        else:
            by_sid[e["sid"]]["body"] += "\n" + section
    return lessons
