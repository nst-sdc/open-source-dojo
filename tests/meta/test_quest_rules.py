"""Tests for the quest bot itself (.github/quest)."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / ".github" / "quest"))

import bugs  # noqa: E402
from rules import ChangedFile, check, module_name, next_quest  # noqa: E402

SIGNED = ["Add thing\n\nSigned-off-by: Ada <ada@example.com>"]
DESC = (
    "## What\n\nAdds my quest files.\n\n"
    "## Why\n\nThe quest asks for them, and I want to practise a clean pull request.\n"
)


def judge(title, files, contents=None, *, done=(), login="Ada-Dev", body=DESC, commits=SIGNED, base="", default="main"):
    return check(
        login=login,
        title=title,
        body=body,
        files=[ChangedFile(*f) for f in files],
        contents=contents or {},
        commit_messages=commits,
        done=set(done),
        base=base,
        default_branch=default,
    )


def test_wrong_base_branch_is_the_only_problem():
    # Against an old branch GitHub lists files the author never touched; the bot must not blame them.
    files = [("contributors/ada-dev.md", "added", 3), (".github/quest/bugs.py", "modified", 2)]
    v = judge("Quest 1: Ada", files, base="quest-1")
    assert not v.ok
    assert len(v.problems) == 1
    assert "`quest-1`" in v.problems[0] and "`main`" in v.problems[0]


def test_default_base_branch_is_judged_normally():
    files = [(".github/quest/bugs.py", "modified", 2)]
    v = judge("Quest 1: Ada", files, base="main")
    assert not any("targets" in p for p in v.problems)


def test_module_name():
    assert module_name("Ada-Dev") == "ada_dev"
    assert module_name("1coder") == "u1coder"


def test_next_quest():
    assert next_quest(set()) == 1
    assert next_quest({1, 2}) == 3
    assert next_quest({1, 2, 3, 4, 5, 6}) is None


def test_quest1_ok_without_sign_off():
    v = judge(
        "Quest 1: add my name",
        [("contributors/ada-dev.md", "added", 3)],
        {"contributors/ada-dev.md": "# Ada\n\nI like maths.\n"},
        commits=["Add Ada"],
    )
    assert v.ok, v.problems


def test_missing_title_prefix():
    v = judge("add my name", [("contributors/ada-dev.md", "added", 3)])
    assert v.quest is None and "Quest 1" in v.problems[0]


def test_wrong_file_name_and_extra_file():
    v = judge(
        "Quest 1: add my name",
        [("contributors/someone.md", "added", 3), ("README.md", "modified", 1)],
        {"contributors/someone.md": "# x\n\ny\n", "README.md": "x"},
    )
    assert not v.ok
    assert any("contributors/ada-dev.md" in p for p in v.problems)
    assert any("README.md" in p for p in v.problems)


def test_order_enforced():
    v = judge("Quest 3: avatar", [("avatars/ada-dev.svg", "added", 3)], done={1})
    assert any("Clear Quest 2" in p for p in v.problems)


def test_already_done():
    v = judge("Quest 1: again", [("contributors/ada-dev.md", "added", 3)], done={1})
    assert any("already cleared" in p for p in v.problems)


GLOSSARY = (
    "# Pull request\n\nA pull request asks a project to take the changes from your branch. "
    "Maintainers review it, leave comments, and merge it once the checks pass and they are "
    "happy with the change. It is where most open source conversation happens.\n\n"
    "Source: https://docs.github.com/en/pull-requests\n"
)


def test_quest2_ok_and_needs_sign_off():
    files = [("docs/glossary/pull-request.md", "added", 5)]
    ok = judge("Quest 2: pull request", files, {"docs/glossary/pull-request.md": GLOSSARY}, done={1})
    assert ok.ok, ok.problems
    unsigned = judge(
        "Quest 2: pull request",
        files,
        {"docs/glossary/pull-request.md": GLOSSARY},
        done={1},
        commits=["no sign off"],
    )
    assert any("sign-off" in p for p in unsigned.problems)


def test_quest2_bad_slug_and_short():
    v = judge(
        "Quest 2: x",
        [("docs/glossary/Pull_Request.md", "added", 2)],
        {"docs/glossary/Pull_Request.md": "# PR\n\ntoo short\n"},
        done={1},
    )
    assert any("lowercase" in p for p in v.problems)


def test_quest2_cannot_edit_existing_term():
    v = judge(
        "Quest 2: fork",
        [("docs/glossary/fork.md", "modified", 2)],
        {"docs/glossary/fork.md": GLOSSARY},
        done={1},
    )
    assert any("exactly one new file" in p for p in v.problems)


SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><circle cx="32" cy="32" r="30"/></svg>'


def test_quest3_ok():
    v = judge("Quest 3: avatar", [("avatars/ada-dev.svg", "added", 1)], {"avatars/ada-dev.svg": SVG}, done={1, 2})
    assert v.ok, v.problems


@pytest.mark.parametrize(
    "bad",
    [
        '<svg viewBox="0 0 1 1"><script>alert(1)</script></svg>',
        '<svg viewBox="0 0 1 1" onload="x()"></svg>',
        '<svg viewBox="0 0 1 1"><a href="https://evil.example">x</a></svg>',
        '<svg viewBox="0 0 1 1"><image href="data:x"/></svg>',
        '<?xml version="1.0"?><!DOCTYPE svg [<!ENTITY a "b">]><svg viewBox="0 0 1 1"/>',
    ],
)
def test_quest3_rejects_unsafe_svg(bad):
    v = judge("Quest 3: avatar", [("avatars/ada-dev.svg", "added", 1)], {"avatars/ada-dev.svg": bad}, done={1, 2})
    assert not v.ok


Q4 = "from dojo.numbers import lcm\n\n\ndef test_lcm():\n    assert lcm(4, 6) == 12\n"


def test_quest4_ok_and_needs_assert():
    path = "tests/community/test_ada_dev.py"
    assert judge("Quest 4: lcm", [(path, "added", 4)], {path: Q4}, done={1, 2, 3}).ok
    weak = "from dojo.numbers import lcm\n\n\ndef test_lcm():\n    lcm(4, 6)\n"
    v = judge("Quest 4: lcm", [(path, "added", 4)], {path: weak}, done={1, 2, 3})
    assert any("checks nothing" in p for p in v.problems)


def test_quest4_syntax_error():
    path = "tests/community/test_ada_dev.py"
    v = judge("Quest 4: x", [(path, "added", 1)], {path: "def test_(:\n"}, done={1, 2, 3})
    assert any("syntax error" in p for p in v.problems)


Q5_CODE = '''"""Ada's helpers."""

import math


def hypotenuse(a: float, b: float) -> float:
    """Return the length of the hypotenuse."""
    return math.hypot(a, b)
'''
Q5_TEST = """from dojo.contrib.ada_dev import hypotenuse


def test_hypotenuse():
    assert hypotenuse(3, 4) == 5
"""


def q5(code=Q5_CODE, test=Q5_TEST):
    files = [("dojo/contrib/ada_dev.py", "added", 8), ("tests/contrib/test_ada_dev.py", "added", 5)]
    return judge(
        "Quest 5: hypotenuse",
        files,
        {"dojo/contrib/ada_dev.py": code, "tests/contrib/test_ada_dev.py": test},
        done={1, 2, 3, 4},
    )


def test_quest5_ok():
    v = q5()
    assert v.ok, v.problems


def test_quest5_rejects_os_import_and_missing_hints():
    v = q5(code="import os\n\n\ndef f(x):\n    return os.getcwd()\n")
    assert any("`os` isn't allowed" in p for p in v.problems)
    assert any("docstring" in p for p in v.problems)
    assert any("type hints" in p for p in v.problems)


def test_quest5_rejects_top_level_code():
    v = q5(code=Q5_CODE + "\nprint('hi')\n")
    assert any("top level" in p for p in v.problems)


def test_quest5_needs_every_function_tested():
    code = Q5_CODE + '\n\ndef double(x: int) -> int:\n    """Twice x."""\n    return 2 * x\n'
    v = q5(code=code)
    assert any("Untested: double" in p for p in v.problems)


FIXED_MEAN = '''"""My fix."""


def mean(values: list[float]) -> float:
    """Return the arithmetic mean of a non-empty list."""
    return sum(values) / len(values)
'''


def q6(code=FIXED_MEAN, body=DESC + "\nCloses #7", files=None):
    files = files or [("dojo/bugs/ada_dev.py", "added", 7)]
    return judge("Quest 6: fix mean", files, {"dojo/bugs/ada_dev.py": code}, done={1, 2, 3, 4, 5}, body=body)


def test_quest6_ok():
    v = q6()
    assert v.ok, v.problems


def test_quest6_needs_the_issue_link():
    assert any("Closes #12" in p for p in q6(body=DESC).problems)


def test_quest6_rejects_an_unchanged_copy():
    broken = bugs.broken_source(bugs.BY_NAME["mean"])
    assert any("same as the broken one" in p for p in q6(broken).problems)


def test_quest6_needs_one_practice_function():
    none = q6('def average(values: list[float]) -> float:\n    """Mean."""\n    return sum(values) / len(values)\n')
    assert any("none of the practice functions" in p for p in none.problems)
    two = q6(FIXED_MEAN + "\n\ndef clamp(value, low, high):\n    return max(low, min(high, value))\n")
    assert any("one bug per pull request" in p for p in two.problems)


def test_quest6_rejects_imports_and_top_level_code():
    v = q6("import os\n\nprint(1)\n\n" + FIXED_MEAN)
    assert any("`os` isn't allowed" in p for p in v.problems)
    assert any("top level" in p for p in v.problems)


def test_quest6_must_not_edit_the_broken_file():
    files = [("dojo/bugs/ada_dev.py", "added", 7), ("dojo/bugs/broken/mean.py", "modified", 1)]
    v = q6(files=files)
    assert any("stay broken" in p for p in v.problems)
    assert not any("only touches its own files" in p for p in v.problems)


def test_quest6_file_must_be_new_and_named_after_the_login():
    v = q6(files=[("dojo/bugs/someone_else.py", "added", 7)])
    assert any("dojo/bugs/ada_dev.py" in p for p in v.problems)


def test_too_big():
    v = judge("Quest 1: x", [("contributors/ada-dev.md", "added", 5000)], {"contributors/ada-dev.md": "# a\n\nb\n"})
    assert any("lines" in p for p in v.problems)


@pytest.mark.parametrize("bug", bugs.BUGS, ids=lambda b: b.key)
def test_every_practice_bug_breaks_its_tests(bug):
    ns: dict = {}
    exec(bug.code, ns)  # noqa: S102 - our own template code
    assert bugs.run_tests(bug, ns[bug.key]), f"{bug.key}: the bug doesn't break any test"


@pytest.mark.parametrize("bug", bugs.BUGS, ids=lambda b: b.key)
def test_broken_files_match_the_templates(bug):
    """dojo/bugs/broken/ is written from bugs.py; the two must not drift apart."""
    on_disk = (Path(__file__).resolve().parents[2] / bugs.broken_path(bug)).read_text(encoding="utf-8")
    assert on_disk == bugs.broken_source(bug)
    assert "def test_" in bug.tests


def test_issue_template_lists_every_practice_function():
    template = (Path(__file__).resolve().parents[2] / ".github" / "ISSUE_TEMPLATE" / "quest-6.yml").read_text()
    for bug in bugs.BUGS:
        assert f"- {bug.key}\n" in template


TEMPLATE = open(Path(__file__).resolve().parents[2] / ".github" / "PULL_REQUEST_TEMPLATE.md").read()


def test_description_words_ignores_template_and_issue_links():
    from rules import description_words

    assert description_words(TEMPLATE) == 0
    assert description_words(TEMPLATE + "\nCloses #12\n") == 0
    assert description_words("**What I changed:** Added tests") == 2


def test_quest1_needs_no_description():
    v = judge(
        "Quest 1: add my name",
        [("contributors/ada-dev.md", "added", 3)],
        {"contributors/ada-dev.md": "# Ada\n\nHi\n"},
        body="",
        commits=["Add Ada"],
    )
    assert v.ok, v.problems


def test_quest2_needs_a_real_description():
    files = [("docs/glossary/pull-request.md", "added", 5)]
    v = judge("Quest 2: pr", files, {"docs/glossary/pull-request.md": GLOSSARY}, done={1}, body=TEMPLATE)
    assert any("real description" in p for p in v.problems)
