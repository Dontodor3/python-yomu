"""Deterministic regression checks for educational examples.
These checks catch known failures and structural dependence markers, not all
semantic or pedagogical problems. Isolated reading review remains mandatory.
"""
import html
import re
from html.parser import HTMLParser

# Known rejected text. Keep these checks when revising the lesson.
REJECTED = (
    "電卓で計算した飲み物の代金360円を、今度は家計簿アプリに記録",
    "家計簿アプリに電卓の計算結果360を記録",
    "入力と出力は数の性質ではなく",
    "コードを改行して読みやすくすることと、Pythonに複数の処理を指示することは同じではありません",
    "例えば送料を含む一つの代入文を何行に分けても、代入の回数を変えずに書ける場合があります",
)
DEPENDENT_START = re.compile(
    r"^(?:例えば[、,]\s*)?(?:今度は|先ほどの|先程の|前の例の|前節の|前章の|前回の|"
    r"先の例の|前述の|その続き|続きとして|前に作った|先に作った)"
)

class ExampleParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.examples = []
        self.current = None
        self.depth = 0
        self.in_first_p = False
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "section":
            if "standalone-example" in a.get("class", "").split():
                if self.current is not None:
                    raise ValueError("Nested standalone examples")
                self.current = {"id": a.get("data-example-id", ""), "first": "", "seen": False}
                self.depth = 1
            elif self.current is not None:
                self.depth += 1
        if tag == "p" and self.current is not None and not self.current["seen"]:
            self.current["seen"] = True
            self.in_first_p = True
    def handle_endtag(self, tag):
        if tag == "p":
            self.in_first_p = False
        if tag == "section" and self.current is not None:
            self.depth -= 1
            if self.depth == 0:
                self.examples.append(self.current)
                self.current = None
    def handle_data(self, data):
        if self.current is not None and self.in_first_p:
            self.current["first"] += data

def normalized_text(value):
    return re.sub(r"\s+", "", html.unescape(re.sub(r"<[^>]+>", "", value)))

def check_education(groups, *, announce=True):
    errors = []
    ids = set()
    for group in ("lessons", "terms", "examples", "diagrams"):
        values = groups[group]
        iterable = ((v["id"], v) for v in values) if isinstance(values, list) else values.items()
        for key, value in iterable:
            def walk(v):
                if isinstance(v, str):
                    yield v
                elif isinstance(v, dict):
                    for item in v.values():
                        yield from walk(item)
                elif isinstance(v, list):
                    for item in v:
                        yield from walk(item)
            for field in walk(value):
                if any(normalized_text(bad) in normalized_text(field) for bad in REJECTED):
                    errors.append(f"{group}/{key}: rejected educational text")
            if group != "lessons" or value.get("track") != "python":
                continue
            body = value.get("body", "")
            if re.search(r'<figure\b[^>]*class="[^"]*\bconcept-figure\b', body):
                errors.append(f"{key}: retired generic diagram template")
            for figure in re.finditer(r'<figure\b[^>]*class="edu-visual"[^>]*>[\s\S]*?</figure>', body):
                if '<figcaption>' not in figure.group(0):
                    errors.append(f"{key}: new illustration has no caption")
            parser = ExampleParser()
            parser.feed(value.get("body", ""))
            parser.close()
            if parser.current is not None:
                errors.append(f"{key}: unclosed standalone example")
            for ex in parser.examples:
                eid = ex["id"]
                first = ex["first"].strip()
                if not eid.startswith(key + "-") or eid in ids:
                    errors.append(f"{key}: missing, invalid or duplicate standalone example ID {eid}")
                ids.add(eid)
                if not first or DEPENDENT_START.match(first):
                    errors.append(f"{key}/{eid}: missing independent opening or earlier-example dependency")
            # Check new section openings even without explicit example markup.
            for opening in re.finditer(r"<h[23]\b[^>]*>[\s\S]*?</h[23]>\s*<p\b[^>]*>([\s\S]*?)</p>", value.get("body", "")):
                first = html.unescape(re.sub(r"<[^>]+>", "", opening.group(1))).strip()
                if DEPENDENT_START.match(first):
                    errors.append(f"{key}: new subsection starts by depending on an earlier example")
    if "1.2-transcription" not in ids:
        errors.append("1.2: missing independent-example regression fixture")
    if errors:
        raise ValueError("Educational independence check failed:\n" + "\n".join(errors))
    if announce:
        print(f"Educational independence checks passed: {len(ids)} explicitly marked examples")

def self_test():
    """Prove that the checker rejects regressions, not just valid input."""
    def fixture(body):
        return {"lessons": [{"id": "1.2", "track": "python", "body": body}],
                "terms": {}, "examples": {}, "diagrams": {}}
    def example(first, eid="1.2-transcription"):
        return f'<section class="standalone-example" data-example-id="{eid}"><p>{first}</p></section>'
    valid = example("例えば、会議の発言を文章にするために録音アプリを使います。")
    check_education(fixture(valid), announce=False)
    invalid = [
        valid + "<p>" + REJECTED[0] + "</p>",
        example("今度はその結果を別のアプリへ渡します。"),
        example("例えば、先ほどの価格を使います。"),
        example(""),
        valid + valid,
        valid + '<figure class="concept-figure"><p>generic cards</p></figure>',
        valid + '<figure class="edu-visual"><svg></svg></figure>',
        valid + "<h3>別の例</h3><p>前の例の結果を使います。</p>",
        example("例えば、新しい場面を考えます。", "other-id"),
    ]
    for body in invalid:
        try:
            check_education(fixture(body), announce=False)
        except ValueError:
            continue
        raise RuntimeError("Educational checker accepted a negative regression fixture")
    print(f"Educational checker self-tests passed: 1 valid, {len(invalid)} invalid")

if __name__ == "__main__":
    self_test()
    import json
    from pathlib import Path
    src = Path(__file__).resolve().parents[1] / "src"
    catalog = json.loads((src / "catalog.json").read_text(encoding="utf-8"))
    groups = {}
    for group in ("lessons", "terms", "examples", "diagrams"):
        items = {key: json.loads((src / group / (key + ".json")).read_text(encoding="utf-8")) for key in catalog[group]}
        groups[group] = list(items.values()) if group == "lessons" else items
    check_education(groups)
