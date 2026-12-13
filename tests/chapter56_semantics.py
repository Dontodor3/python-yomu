"""Focused regression checks for the Chapter 5–6 explanations (v13.22)."""
import contextlib
import io
import unicodedata

def run():
    checks = [
        ('7 // -2', -4), ('7 % -2', -1), ('-7 // 2', -4), ('-7 % 2', 1),
        ('18 <= 27 <= 26', False), ('(18 <= 27) <= 26', True),
        ('0 or 7', 7), ('type(0 or 7)', int), ('bool(0 or 7)', True),
        ('(7+1-1)//1', 7), ('(5+4-1)//4', 2), ('255+1', 256),
        ('format(23.5,".2f")', '23.50'), ('type(format(23.5,".2f"))', str),
        ('round(2.5)', 2), ('round(3.5)', 4), ('"ABCDE"[0:5:2]', 'ACE'),
        ('"A,,B".split(",")', ['A', '', 'B']),  (r'" \tA B\n".strip()', 'A B'),
        ('f"{1234:03d}"', '1234'), ('f"{0.25:.0%}"', '25%'),
        ('int(" 3 ")', 3), ('int("-2") >= 1', False),
        ('len("e\u0301")', 2), ('len("あ".encode("utf-8"))', 3),
        ('"あ".encode("utf-8").decode("latin-1") == "あ"', False),
        (r'type(r"\n")', str), (r'len(r"\n")', 2),
        ('unicodedata.normalize("NFC", "e\u0301") == "é"', True),
    ]
    # Only evaluate these fixed, trusted regression expressions.
    for expr, expected in checks:
        actual = eval(expr)
        assert actual == expected and type(actual) is type(expected), (expr, actual, expected)
    for n in range(100):
        for c in range(1, 31):
            assert (n+c-1)//c == n//c + (n%c != 0), (n,c)
    for args, kwargs, expected in [
        (('A',), {'sep': '-'}, 'A\n'), ((), {}, '\n')
    ]:
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            print(*args, **kwargs)
        assert stream.getvalue() == expected
    for expr, error in [
        ('max(1,2,sep="-")', TypeError),
        ('int("bad") + 1 / 0', ValueError),
        ('1 / 0 + int("bad")', ZeroDivisionError),
        ('"ABC"[::0]', ValueError),
    ]:
        try:
            eval(expr)
        except error:
            pass
        else:
            raise AssertionError(expr)
    print("Chapter 5–6: 35 focused checks and 3000 box-count cases passed.")

if __name__ == "__main__":
    run()
