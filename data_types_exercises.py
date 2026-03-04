"""
Data Types Deep Dive — Exercises
=================================
Q1: Conceptual verification of Python data-type behaviour
Q2: analyze_value() type analyser function
Q3: Bugfix demonstration (4 bugs identified and fixed)
"""

# ---------------------------------------------------------------------------
# Q1 — Conceptual verification
# ---------------------------------------------------------------------------

DIVIDER_WIDE = "═" * 60
DIVIDER_THIN = "─" * 60


def run_q1():
    """Print each Q1 expression with its actual output for verification."""
    print(f"\n{DIVIDER_WIDE}")
    print("Q1 — DATA TYPE BEHAVIOUR VERIFICATION".center(60))
    print(DIVIDER_WIDE)

    expressions = [
        ("type(True)", type(True)),
        ("isinstance(True, int)", isinstance(True, int)),
        ("True + True + False", True + True + False),
        ("int(3.99)", int(3.99)),
        ('bool("False")', bool("False")),
        ('bool("")', bool("")),
        ("0.1 + 0.2 == 0.3", 0.1 + 0.2 == 0.3),
        ('"5" + "3"', "5" + "3"),
        ("5 + 3", 5 + 3),
    ]

    for expr, result in expressions:
        print(f"  {expr:<28} → {result!r}")

    # Extra insight: show the actual IEEE 754 value behind the float comparison
    print(f"\n  💡 Why 0.1+0.2 ≠ 0.3?  Actual value: {0.1 + 0.2!r}")
    print(DIVIDER_WIDE)


# ---------------------------------------------------------------------------
# Q2 — analyze_value() type analyser
# ---------------------------------------------------------------------------


def analyze_value(value) -> str:
    """
    Analyse any Python value and return a formatted summary string.

    The summary contains:
      - The value itself
      - Its type name (e.g. ``int``, ``str``, ``list``)
      - Its truthiness (``True`` / ``False``)
      - Its length if the value supports ``len()``, otherwise ``"N/A"``

    Args:
        value: Any Python object.

    Returns:
        A formatted string:
        ``"Value: <v> | Type: <t> | Truthy: <b> | Length: <l>"``

    Examples:
        >>> analyze_value(42)
        'Value: 42 | Type: int | Truthy: True | Length: N/A'
        >>> analyze_value("")
        'Value:  | Type: str | Truthy: False | Length: 0'
        >>> analyze_value([1, 2, 3])
        'Value: [1, 2, 3] | Type: list | Truthy: True | Length: 3'
    """
    type_name = type(value).__name__
    truthy = bool(value)

    try:
        length = len(value)
    except TypeError:
        length = "N/A"

    return f"Value: {value} | Type: {type_name} | Truthy: {truthy} | Length: {length}"


def run_q2():
    """Demonstrate analyze_value() with a range of test cases."""
    print(f"\n{DIVIDER_WIDE}")
    print("Q2 — analyze_value() DEMONSTRATION".center(60))
    print(DIVIDER_WIDE)

    test_cases = [
        42,
        0,
        3.14,
        0.0,
        "",
        "hello",
        "False",  # non-empty string → always truthy
        [],
        [1, 2, 3],
        {},
        {"a": 1},
        True,
        False,
        None,
        (1, 2),  # tuple has length
    ]

    for val in test_cases:
        print(f"  {analyze_value(val)}")

    print(DIVIDER_WIDE)


# ---------------------------------------------------------------------------
# Q3 — Debug: 4 bugs identified and fixed
# ---------------------------------------------------------------------------

BUGGY_CODE = """
# ── ORIGINAL BUGGY CODE (DO NOT RUN) ────────────────────────────────────
name = input("Name: ")
age  = input("Age: ")          # BUG 1: input() always returns str

if age >= 18:                  # BUG 2: comparing str to int → TypeError
    status = "Adult"
else:
    status = "Minor"

print(f"name is {age} years old and is a {status}")  # BUG 3: literal "name"
                                                      #  instead of {name};
                                                      #  also {age} used where
                                                      #  {name} should be

print(f"In 5 years: {age + 5}")   # cascades from BUG 1 — str + int = TypeError
print(f"Score: {score:.0}")       # BUG 4: invalid format spec (.0 needs "f")
"""

FIXED_CODE = """
# ── FIXED CODE ───────────────────────────────────────────────────────────
name = input("Name: ")
age  = int(input("Age: "))     # FIX 1: convert to int immediately

if age >= 18:                  # FIX 2: now int >= int → works correctly
    status = "Adult"
else:
    status = "Minor"

print(f"{name} is {age} years old and is a {status}")  # FIX 3: use {name}

print(f"In 5 years: {age + 5}")   # works now — int + int
score = 85.5
print(f"Score: {score:.0f}")      # FIX 4: .0f is the correct format spec
"""


def summarise_bugs():
    """Print a side-by-side bug report table."""
    print(f"\n{DIVIDER_WIDE}")
    print("Q3 — BUG REPORT & FIXES".center(60))
    print(DIVIDER_WIDE)

    bugs = [
        (
            "Bug 1",
            "age = input(...)",
            "age = int(input(...))",
            "input() always returns str; comparing str to int raises TypeError",
        ),
        (
            "Bug 2",
            "if age >= 18:",
            "(auto-fixed by Bug 1 fix)",
            "str comparison to int is the symptom; int conversion is the fix",
        ),
        (
            "Bug 3",
            'f"name is {age} years old"',
            'f"{name} is {age} years old"',
            "Variable name used as a literal; {name} must be in braces",
        ),
        (
            "Bug 4",
            "f'{score:.0}'",
            "f'{score:.0f}'",
            "Format spec '.0' is invalid; must specify type 'f' for float",
        ),
    ]

    for bug_id, original, fixed, reason in bugs:
        print(f"\n  {bug_id}")
        print(f"    ✗  {original}")
        print(f"    ✓  {fixed}")
        print(f"    ℹ  {reason}")

    print(f"\n{DIVIDER_WIDE}")


def run_q3_fixed(name: str = "Priya", age: int = 22):
    """
    Run the corrected version of the buggy Q3 code.

    Args:
        name: Employee name to use for demo (avoids interactive input).
        age:  Age to use for demo.
    """
    print(f"\n{DIVIDER_WIDE}")
    print("Q3 — FIXED CODE OUTPUT (demo, no input() call)".center(60))
    print(DIVIDER_WIDE)

    # FIX 1 & 2: age is already an int
    status = "Adult" if age >= 18 else "Minor"

    # FIX 3: use {name}, not the literal word "name"
    print(f"  {name} is {age} years old and is a {status}")

    # FIX 1 (cascades): int + int works
    print(f"  In 5 years: {age + 5}")

    # FIX 4: .0f is the valid format specifier
    score = 85.5
    print(f"  Score: {score:.0f}")

    print(DIVIDER_WIDE)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def main():
    """Run all three exercise sections in sequence."""
    run_q1()
    run_q2()
    summarise_bugs()
    run_q3_fixed()


if __name__ == "__main__":
    main()
