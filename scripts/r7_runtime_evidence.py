"""Exact expected exception matching for CPython run evidence."""
import re

def matches_exception(result, expected):
    """An unhandled expected exception is the final nonempty stderr line.

    Accept both 'AssertionError' and 'AssertionError: message'; never
    infer an exception from a mention of its name earlier in a traceback.
    A nonzero exit without the named exception does not satisfy the test.
    """
    if result.returncode == 0:
        return False
    lines = [line.strip() for line in result.stderr.splitlines() if line.strip()]
    return bool(lines and re.fullmatch(re.escape(expected)+r"(?::(?: .*)?)?", lines[-1]))
