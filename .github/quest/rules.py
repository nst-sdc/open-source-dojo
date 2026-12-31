"""The quest rules: which files each quest may touch and what they must contain.

Pure functions only. Nothing here talks to GitHub or runs a contributor's code,
so it is safe to call from the privileged workflow and easy to unit-test.
Python files are only *parsed* with `ast`, never imported or executed.
"""

from __future__ import annotations

import ast
import re
from dataclasses import dataclass, field

import bugs

QUESTS: dict[int, str] = {
    1: "Add your name",
    2: "Write a glossary entry",
    3: "Draw your avatar",
    4: "Test existing code",
    5: "Add a function with its test",
    6: "Fix a bug",
}
LAST_QUEST = max(QUESTS)

MAX_CHANGED_LINES = 400
SIGN_OFF_FROM = 2  # quests from this number on need `git commit -s`
DESCRIBE_FROM = 2  # ... and a real pull request description
MIN_DESCRIPTION_WORDS = 12

TITLE_RE = re.compile(r"^Quest ([0-9]+): \S")
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
CLOSES_RE = re.compile(r"\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?) #[0-9]+\b", re.I)
LINK_RE = re.compile(r"https?://\S+")
TEMPLATE_HEADINGS = re.compile(
    r"^\s*#+\s*(?:what|why|how i checked it)\s*$"  # the template's headings
    r"|^\s*\*\*[^*]{1,40}\*\*:?",  # a bold label starting a line, like **Quest:**
    re.I | re.M,
)

ALLOWED_IMPORTS = {
    "math",
    "cmath",
    "statistics",
    "fractions",
    "decimal",
    "functools",
    "itertools",
    "operator",
    "string",
    "re",
    "typing",
    "collections",
    "__future__",
    "dataclasses",
    "enum",
}
SVG_FORBIDDEN = [
    (re.compile(r"<script", re.I), "a <script> element"),
    (re.compile(r"<!ENTITY", re.I), "an <!ENTITY> declaration"),
    (re.compile(r"<!DOCTYPE", re.I), "a <!DOCTYPE> declaration"),
    (re.compile(r"<foreignObject", re.I), "a <foreignObject> element"),
    (re.compile(r"<image\b", re.I), "an <image> element (draw it, don't embed a picture)"),
    (re.compile(r"\son[a-z]+\s*=", re.I), "an event handler attribute such as onclick="),
    (re.compile(r"javascript:", re.I), "a javascript: link"),
    (re.compile(r"""href\s*=\s*["']\s*(?:https?:)?//""", re.I), "a link to another site"),
]


def module_name(login: str) -> str:
    """The Python module name for a GitHub login: lowercase, '-' -> '_', never starting with a digit."""
    name = login.lower().replace("-", "_")
    return f"u{name}" if name[:1].isdigit() else name


def paths_for(quest: int, login: str) -> dict[str, str]:
    """The exact files a quest must change, mapped to the change GitHub must report."""
    who = login.lower()
    mod = module_name(login)
    if quest == 1:
        return {f"contributors/{who}.md": "added"}
    if quest == 3:
        return {f"avatars/{who}.svg": "added"}
    if quest == 4:
        return {f"tests/community/test_{mod}.py": "added"}
    if quest == 5:
        return {f"dojo/contrib/{mod}.py": "added", f"tests/contrib/test_{mod}.py": "added"}
    if quest == 6:
        return {f"dojo/bugs/{mod}.py": "added"}
    return {}  # quest 2 picks its own file name


@dataclass
class ChangedFile:
    filename: str
    status: str  # added, modified, removed, renamed, ...
    changes: int = 0


@dataclass
class Verdict:
    quest: int | None
    problems: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return self.quest is not None and not self.problems


def next_quest(done: set[int]) -> int | None:
    for q in sorted(QUESTS):
        if q not in done:
            return q
    return None


def check(
    *,
    login: str,
    title: str,
    body: str,
    files: list[ChangedFile],
    contents: dict[str, str],
    commit_messages: list[str],
    done: set[int],
    base: str = "",
    default_branch: str = "",
) -> Verdict:
    """Judge one pull request. `contents` maps each added/modified path to its new text."""
    m = TITLE_RE.match(title.strip())
    if not m:
        want = next_quest(done) or LAST_QUEST
        return Verdict(
            None, [f'Start the pull request title with the quest number, like "Quest {want}: {QUESTS[want].lower()}".']
        )
    quest = int(m.group(1))
    v = Verdict(quest)
    if quest not in QUESTS:
        v.problems.append(f"There is no Quest {quest}. The quests are 1 to {LAST_QUEST}.")
        return v
    if quest in done:
        nxt = next_quest(done)
        tail = f" Your next one is Quest {nxt}: {QUESTS[nxt]}." if nxt else " You have cleared every quest."
        v.problems.append(f"You already cleared Quest {quest}.{tail}")
        return v
    missing = [q for q in sorted(QUESTS) if q < quest and q not in done]
    if missing:
        v.problems.append(f"Quests are done in order. Clear Quest {missing[0]} ({QUESTS[missing[0]]}) first.")
        return v

    if base and default_branch and base != default_branch:
        # Against another branch the file list holds everything that branch lacks, so judging it would
        # blame the author for files they never touched. Say the one thing that fixes it.
        v.problems.append(
            f"This pull request targets the `{base}` branch. It must target `{default_branch}`. "
            f"Click **Edit** next to the title, change the base from `{base}` to `{default_branch}`, "
            "and save. Your commits stay as they are; I check again within a few minutes."
        )
        return v

    total = sum(f.changes for f in files)
    if total > MAX_CHANGED_LINES:
        v.problems.append(f"This changes {total} lines. Keep a quest under {MAX_CHANGED_LINES}.")

    _check_files(v, quest, login, files)
    if not v.problems:
        _check_contents(v, quest, login, files, contents, body)
    if quest >= DESCRIBE_FROM:
        words = description_words(body)
        if words < MIN_DESCRIPTION_WORDS:
            v.problems.append(
                f"Write a real description: what this changes, why, and how you checked it "
                f"(at least {MIN_DESCRIPTION_WORDS} words of your own; this has {words}). "
                "Edit the description on GitHub; no push needed. README section 7 shows a good one."
            )
    if quest >= SIGN_OFF_FROM:
        unsigned = [msg.splitlines()[0] for msg in commit_messages if "Signed-off-by:" not in msg]
        if unsigned:
            v.problems.append(
                "Every commit needs a sign-off line. Commit with `git commit -s`, or fix the last "
                "commit with `git commit --amend -s --no-edit` and push with "
                f"`git push --force-with-lease`. Unsigned: {', '.join(repr(u) for u in unsigned[:3])}."
            )
    return v


def description_words(body: str) -> int:
    """Words the contributor wrote in the PR description, not counting the template or issue links."""
    text = re.sub(r"<!--.*?-->", " ", body or "", flags=re.S)
    text = TEMPLATE_HEADINGS.sub(" ", text)
    text = CLOSES_RE.sub(" ", text)
    return len(re.findall(r"[A-Za-z0-9_']+", text))


def _check_files(v: Verdict, quest: int, login: str, files: list[ChangedFile]) -> None:
    if quest == 2:
        allowed = [
            f
            for f in files
            if f.filename.startswith("docs/glossary/")
            and f.filename.endswith(".md")
            and f.filename != "docs/glossary/README.md"
        ]
        if len(allowed) != 1 or allowed[0].status != "added":
            v.problems.append(
                "Quest 2 adds exactly one new file: `docs/glossary/<term>.md`, "
                "for example `docs/glossary/pull-request.md`."
            )
        else:
            slug = allowed[0].filename[len("docs/glossary/") : -len(".md")]
            if not SLUG_RE.match(slug):
                v.problems.append(
                    f"Name the file in lowercase words joined by hyphens, like `pull-request.md`, not `{slug}.md`."
                )
        extra = [f.filename for f in files if f not in allowed]
    else:
        want = paths_for(quest, login)
        got = {f.filename: f.status for f in files}
        for path, status in want.items():
            if path not in got:
                verb = "Create" if status == "added" else "Change"
                v.problems.append(f"{verb} `{path}` (the name must match your GitHub username).")
            elif got[path] != status:
                v.problems.append(f"`{path}` should be {status}, but this pull request has it {got[path]}.")
        extra = [name for name in got if name not in want]
        if quest == 6:
            broken = [name for name in extra if name.startswith(bugs.BROKEN_DIR + "/")]
            if broken:
                v.problems.append(
                    f"Leave `{broken[0]}` as it is: the files in `{bugs.BROKEN_DIR}/` stay broken so the next "
                    f"person can practise too. Undo it with `git restore --source=upstream/main {broken[0]}`, "
                    f"then put your fix in `dojo/bugs/{module_name(login)}.py`."
                )
                extra = [name for name in extra if name not in broken]
    if extra:
        shown = ", ".join(f"`{e}`" for e in extra[:5])
        v.problems.append(
            f"Quest {quest} only touches its own files. Remove the changes to {shown} "
            "(`git restore --source=upstream/main <file>` restores one; `git rm <file>` removes a new one)."
        )


def _check_contents(
    v: Verdict, quest: int, login: str, files: list[ChangedFile], contents: dict[str, str], body: str
) -> None:
    for f in files:
        text = contents.get(f.filename)
        if text is None:
            v.problems.append(f"Could not read `{f.filename}`.")
            return
    if quest == 1:
        text = contents[files[0].filename]
        _markdown_basics(v, text, files[0].filename, max_bytes=2000)
    elif quest == 2:
        name = files[0].filename
        text = contents[name]
        _markdown_basics(v, text, name, max_bytes=4000)
        words = len(re.findall(r"\w+", re.sub(r"^#.*$", "", text, flags=re.M)))
        if words < 25:
            v.problems.append(f"Explain the term in at least 25 words (this has {words}).")
        if not LINK_RE.search(text):
            v.problems.append("Add a link to where you learned it, like a docs page, so readers can check.")
    elif quest == 3:
        _check_svg(v, contents[files[0].filename])
    elif quest == 4:
        _check_quest4(v, contents[f"tests/community/test_{module_name(login)}.py"])
    elif quest == 5:
        mod = module_name(login)
        _check_quest5(v, mod, contents[f"dojo/contrib/{mod}.py"], contents[f"tests/contrib/test_{mod}.py"])
    elif quest == 6:
        mod = module_name(login)
        _check_quest6(v, mod, contents[f"dojo/bugs/{mod}.py"])
        if not CLOSES_RE.search(body or ""):
            v.problems.append("Link your bug issue in the description, like `Closes #12`.")


def _markdown_basics(v: Verdict, text: str, name: str, *, max_bytes: int) -> None:
    if len(text.encode()) > max_bytes:
        v.problems.append(f"`{name}` is too long; keep it under {max_bytes} bytes.")
    lines = [ln for ln in text.splitlines() if ln.strip()]
    if not lines or not lines[0].startswith("# "):
        v.problems.append(f"Start `{name}` with a heading line, like `# Your Name`.")
    if len(lines) < 2:
        v.problems.append(f"Add at least one line under the heading in `{name}`.")


def _check_svg(v: Verdict, text: str) -> None:
    if len(text.encode()) > 10_000:
        v.problems.append("Keep the SVG under 10 KB.")
    head = text.lstrip()[:200]
    if not (head.startswith("<svg") or head.startswith("<?xml")):
        v.problems.append("The file must be an SVG drawing that starts with `<svg`.")
    if "viewBox" not in text:
        v.problems.append('Give the <svg> a viewBox, like `viewBox="0 0 64 64"`.')
    for pattern, what in SVG_FORBIDDEN:
        if pattern.search(text):
            v.problems.append(f"Remove {what}; avatars must be plain shapes.")


def _parse(v: Verdict, text: str, name: str) -> ast.Module | None:
    try:
        return ast.parse(text)
    except SyntaxError as e:
        v.problems.append(f"`{name}` has a syntax error on line {e.lineno}: {e.msg}.")
        return None


def _test_functions(tree: ast.Module) -> list[ast.FunctionDef]:
    return [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")]


def _has_check(fn: ast.FunctionDef) -> bool:
    for n in ast.walk(fn):
        if isinstance(n, ast.Assert):
            return True
        if isinstance(n, ast.Attribute) and n.attr == "raises":
            return True
    return False


def _check_quest4(v: Verdict, text: str) -> None:
    tree = _parse(v, text, "your test file")
    if tree is None:
        return
    targets = [n for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module in ("dojo.text", "dojo.numbers")]
    if not targets:
        v.problems.append("Import the code you test, like `from dojo.numbers import lcm`.")
    tests = _test_functions(tree)
    if not tests:
        v.problems.append("Add at least one function whose name starts with `test_`.")
    for fn in tests:
        if not _has_check(fn):
            v.problems.append(f"`{fn.name}` checks nothing. Add an `assert` (or `pytest.raises`).")


def _check_quest6(v: Verdict, mod: str, code: str) -> None:
    """One practice function, copied from dojo/bugs/broken/ and actually changed."""
    path = f"dojo/bugs/{mod}.py"
    tree = _parse(v, code, path)
    if tree is None:
        return
    fixed: list[ast.FunctionDef] = []
    for node in tree.body:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""]
            for name in names:
                if name.split(".")[0] not in ALLOWED_IMPORTS:
                    v.problems.append(f"`{name}` isn't allowed here. The fix needs no new imports.")
        elif isinstance(node, ast.FunctionDef):
            if node.name in bugs.BY_NAME:
                fixed.append(node)
        elif isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            continue  # module docstring
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            continue  # constants
        else:
            v.problems.append(
                f"Line {node.lineno}: only imports, constants and functions belong at the top level of a module."
            )
    if not fixed:
        v.problems.append(
            f"`{path}` has none of the practice functions. Copy one file from `{bugs.BROKEN_DIR}/` to `{path}`, "
            "keep the function's name, and fix the bug in your copy."
        )
        return
    if len(fixed) > 1:
        names = ", ".join(f"`{f.name}`" for f in fixed)
        v.problems.append(f"Fix one bug per pull request. `{path}` has {names}; keep one.")
        return
    theirs = fixed[0]
    ours = next(n for n in ast.parse(bugs.BY_NAME[theirs.name].code).body if isinstance(n, ast.FunctionDef))
    if ast.dump(theirs) == ast.dump(ours):
        v.problems.append(
            f"`{theirs.name}` is the same as the broken one. Read its docstring, find what it gets wrong, and fix it."
        )


def _check_quest5(v: Verdict, mod: str, code: str, test: str) -> None:
    tree = _parse(v, code, f"dojo/contrib/{mod}.py")
    ttree = _parse(v, test, f"tests/contrib/test_{mod}.py")
    if tree is None or ttree is None:
        return
    public: list[str] = []
    for node in tree.body:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""]
            for name in names:
                if name.split(".")[0] not in ALLOWED_IMPORTS:
                    v.problems.append(
                        f"`{name}` isn't allowed here. Use only the standard maths and text modules "
                        f"({', '.join(sorted(ALLOWED_IMPORTS - {'__future__'}))})."
                    )
        elif isinstance(node, ast.FunctionDef):
            if node.name.startswith("_"):
                continue
            public.append(node.name)
            if not ast.get_docstring(node):
                v.problems.append(f"Give `{node.name}` a docstring saying what it returns.")
            args = node.args.posonlyargs + node.args.args + node.args.kwonlyargs
            if any(a.annotation is None for a in args) or node.returns is None:
                v.problems.append(f"Add type hints to every argument of `{node.name}` and to its return value.")
        elif isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            continue  # module docstring
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            continue  # constants
        else:
            v.problems.append(
                f"Line {node.lineno}: only imports, constants and functions belong at the top level of a module."
            )
    if not public:
        v.problems.append(f"Add at least one function to `dojo/contrib/{mod}.py`.")
        return
    imported = {
        a.asname or a.name
        for n in ast.walk(ttree)
        if isinstance(n, ast.ImportFrom) and n.module == f"dojo.contrib.{mod}"
        for a in n.names
    }
    if not imported:
        v.problems.append(f"Import your function in the test, like `from dojo.contrib.{mod} import {public[0]}`.")
    tests = _test_functions(ttree)
    if not tests:
        v.problems.append("Add at least one function whose name starts with `test_`.")
    for fn in tests:
        if not _has_check(fn):
            v.problems.append(f"`{fn.name}` checks nothing. Add an `assert` (or `pytest.raises`).")
    called = {n.func.id for n in ast.walk(ttree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
    untested = [name for name in public if name not in called]
    if imported and untested:
        v.problems.append(f"Every function needs a test that calls it. Untested: {', '.join(untested)}.")
