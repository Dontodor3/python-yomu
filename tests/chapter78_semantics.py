"""Regression checks for Chapter 7–8 explanations."""
from copy import deepcopy


def run():
    checks = 0

    def check(actual, expected):
        nonlocal checks
        assert type(actual) is type(expected) and actual == expected, (actual, expected)
        checks += 1

    def raises(error, operation):
        nonlocal checks
        try:
            operation()
        except error:
            checks += 1
        else:
            raise AssertionError(error)

    check(bool(' '), True)
    check(bool(' '.strip()), False)
    x = 0
    if x == 0:
        x = 1
    check(x == 1, True)
    x = 0
    selected = False
    if x == 0:
        x = 1
    elif x == 1:
        selected = True
    check(selected, False)
    fee = 100
    if False:
        fee = 0
    check(fee, 100)
    people = 0
    check(people > 0 and 1200 / people <= 500, False)
    raises(ZeroDivisionError, lambda: 1200 / people <= 500)
    check(1200 / people if people > 0 else None, None)
    check('01'.isascii() and '01'.isdecimal() and len('01') <= 2, True)
    check(int('01'), 1)
    check('１２'.isascii(), False)
    check('１２'.isdecimal(), True)
    check(''.isdecimal(), False)
    raises(ZeroDivisionError, lambda: sum([]) / len([]))
    a = [1]
    b = []
    b.append(a)
    a.append(2)
    check(b, [[1, 2]])
    check(b[0] is a, True)
    check(min([], default=None), None)
    check(max([], default=0), 0)
    rows = [[0, 0]] * 2
    copied = deepcopy(rows)
    check(copied[0] is copied[1], True)
    check(copied[0] is rows[0], False)
    t = ([1, 2], 3)
    t[0].append(9)
    check(t, ([1, 2, 9], 3))

    def assign_tuple():
        t[0] = [9]

    raises(TypeError, assign_tuple)
    raises(TypeError, lambda: hash(t))
    check(len({1: 'A', 1.0: 'B'}), 1)
    check({1: 'A', 1.0: 'B'}[1], 'B')
    check({'A': None}.get('A', 0), None)
    check({'A': None}.get('B', 0), 0)
    d = {'A': [1]}
    snapshot = list(d.values())
    d['A'].append(2)
    check(snapshot, [[1, 2]])
    check(len({1, 1.0, True}), 1)
    a = {1}
    b = a
    a |= {2}
    check(b, {1, 2})
    check(a is b, True)
    a = a | {3}
    check(b, {1, 2})
    check(a is b, False)
    deliveries = ['A', 'B', 'A', 'B']
    fees = {'A': 100, 'B': 200}
    fixed = fees[deliveries[0]] + fees[deliveries[1]] + fees[deliveries[2]]
    check(fixed, 400)
    check(sum(fees[k] for k in deliveries), 600)

    # Independent specification: compare the actual fixed decision rules for all allowed ages.
    for age in range(121):
        expected = 0 if age <= 5 else 500 if age <= 17 else 1000 if age <= 64 else 700
        if age < 6:
            fee = 0
        elif age < 18:
            fee = 500
        elif age < 65:
            fee = 1000
        else:
            fee = 700
        check(fee, expected)
    print(f'Chapter 7–8: {checks} checks passed (including 121 age cases).')


if __name__ == '__main__':
    run()
