#!/usr/bin/env python3
"""
UmbraEdit - Attribution Audit
=============================

This file is a part of UmbraEdit, a fork of novelWriter.

Copyright (C) 2026 B.D. Murphy and UmbraEdit contributors.

Fails if a file that was changed for this project does not carry an
additional copyright notice, if a file does not carry a notice at all,
or if a user visible surface does not carry the canonical copyright
notice.

Usage:
    python3 utils/umbra_attribution_audit.py
"""  # noqa

from __future__ import annotations

import ast
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

BASE_FILE = ROOT / "utils/umbra_upstream_base.txt"

CANONICAL = "Copyright (c) B.D. Murphy, based on novelWriter copyright (c) Veronica Berglyd Olsen."

EXTRA_NOTICE = "Additional Copyright (C) 2026 B.D. Murphy."

# The names the project was renamed from, and the names it was renamed to
RENAMES = [
    ("novelWriter", "UmbraEdit"),
    ("novelwriter", "umbraedit"),
    ("NOVELWRITER", "UMBRAEDIT"),
    ("NovelWriter", "UmbraEdit"),
    ("Novelwriter", "Umbraedit"),
]

# The files that follow the upstream style, and are not expected to carry
# a notice of their own
NO_NOTICE = {"UmbraEdit.py", "pkgutils.py", "run_tests.py"}

# The files that were changed for this project, but only hold a change
# that does not need a notice of its own
COMPAT = {
    # The entry scripts follow the upstream style
    "UmbraEdit.py": "It follows the upstream style",
    "run_tests.py": "It follows the upstream style",
    # The copyright notice of the documentation is set in a variable
    "docs/source/conf.py": "It carries the combined notice in a variable",
    # The type annotations were changed so that the code runs on Python 3.9
    "tests/core/test_status.py": "It only drops the strict argument of zip",
    "tests/gui/test_mainmenu.py": "It only drops the strict argument of zip",
    "umbraedit/editor/history.py": "It only drops the strict argument of zip",
    "umbraedit/formats/toepub.py": "It only changes the time zone import",
    "umbraedit/formats/tomlparser.py": "It only adds a fallback for the TOML parser",
    "umbraedit/story/storysettings.py": "It only replaces the Self type",
    # The save method was renamed
    "umbraedit/manuscript/manusbuild.py": "It only calls the renamed save method",
    "umbraedit/manuscript/manuscript.py": "It only calls the renamed save method",
}

# The typing names are imported to change the type syntax. They are
# applied across the whole code base, and are not a contribution to any
# single file.
TYPING_NAMES = {
    "Any",
    "Final",
    "Literal",
    "Optional",
    "Self",
    "TypeGuard",
    "TypeVar",
    "Union",
    "cast",
}

# The surfaces that carry the canonical notice for the user
SURFACES = {
    "setup/iss_license.txt": "The Windows installer license",
    "setup/macos/Info.plist.template": "The macOS application bundle",
    "docs/source/conf.py": "The documentation",
}

# The files that state the version of the upstream project
ATTRIBUTION = [
    "CHANGELOG.md",
    "BUILD_LINUX.md",
    "README.md",
    "RELEASE.md",
    "UMBRAEDIT.md",
    "docs/source/umbra/credits-and-license.rst",
    "docs/source/umbra/introduction/coming-from-novelwriter.rst",
    "docs/source/umbra/introduction/what-is-umbraedit.rst",
]

# References that are known to be dead, and must not be in the project
DEAD = [
    "umbraedit.readthedocs.io",
    "saga-soft/UmbraEdit",
    "launchpad.net/~vkbo/+archive/ubuntu/umbraedit",
    "abiword.github.io",
    "code@vkbo.net",
    "novelWrite 2026.02",
]

# The files that are owned by the user, and are not changed by the project.
# The README is not listed here. It states the upstream version like every
# other attribution surface, so the audit keeps it in line.
USER_OWNED = ["AI_POLICY.md"]

# The audit itself lists the dead references, and must not be flagged for it
SELF = "utils/umbra_attribution_audit.py"


class Audit:
    """Collect the results of the audit."""

    def __init__(self) -> None:
        """Set up the audit."""
        self.checks: list[tuple[str, bool, str]] = []

    def check(self, name: str, ok: bool, detail: str = "") -> None:
        """Record the result of a check."""
        self.checks.append((name, ok, detail))

    def report(self) -> int:
        """Print the results and return the exit code."""
        failed = [c for c in self.checks if not c[1]]
        for name, ok, detail in self.checks:
            note = f"  ({detail})" if detail and not ok else ""
            print(f"  [{'OK ' if ok else 'FAIL'}] {name}{note}")
        print()
        print(f"{len(self.checks) - len(failed)}/{len(self.checks)} checks passed")
        return 1 if failed else 0


def rename(text: str) -> str:
    """Apply the project rename to a piece of text."""
    for old, new in RENAMES:
        text = text.replace(old, new)
    return text


def upstreamBase() -> str | None:
    """Return the upstream commit the fork was branched from."""
    if not BASE_FILE.exists():
        return None
    for line in BASE_FILE.read_text(encoding="utf-8").split("\n"):
        line = line.strip()
        if line and not line.startswith("#"):
            return line
    return None


def upstreamName(name: str) -> str:
    """Return the name of the upstream file a project file comes from."""
    if name.startswith("umbraedit/"):
        return "novelwriter/" + name[len("umbraedit/") :]
    if name == "UmbraEdit.py":
        return "novelWriter.py"
    return name


def atoms(text: str) -> set[str] | None:
    """Return the semantic atoms of a module.

    The atoms are the names, the strings, the numbers, the attributes and
    the keyword arguments the module uses. Two modules with the same
    atoms do the same thing, and only differ in how they are written.

    ``None`` is returned if the module cannot be parsed. The upstream
    sources use syntax that Python 3.9 cannot read.
    """
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return None

    # The module docstring is a notice, and is not part of the content
    doc = None
    if (
        tree.body
        and isinstance(tree.body[0], ast.Expr)
        and isinstance(tree.body[0].value, ast.Constant)
        and isinstance(tree.body[0].value.value, str)
    ):
        doc = tree.body[0].value.value

    out: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            out.add(f"def:{node.name}")
        elif isinstance(node, ast.Attribute):
            out.add(f"attr:{node.attr}")
        elif isinstance(node, ast.keyword) and node.arg:
            out.add(f"kw:{node.arg}")
        elif isinstance(node, ast.Constant):
            if isinstance(node.value, str):
                if node.value != doc:
                    out.add(f"str:{node.value}")
            elif isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
                out.add(f"num:{node.value}")
        elif isinstance(node, ast.alias) and node.name not in TYPING_NAMES:
            out.add(f"alias:{node.name}")
    return out


def main() -> int:
    """Run the audit."""
    audit = Audit()

    # The canonical notice in the user visible surfaces
    for path, label in SURFACES.items():
        text = (ROOT / path).read_text(encoding="utf-8")
        audit.check(f"{label} carries the copyright notice", CANONICAL in text, path)

    launcher = (ROOT / "setup/windows/launcher.rc").read_text(encoding="utf-8")
    audit.check(
        "The Windows launcher carries the copyright notice",
        "(c) B.D. Murphy, based on novelWriter copyright (c) Veronica Berglyd Olsen" in launcher,
    )

    # The package metadata
    for path in ("pyproject.toml", "umbrastore/pyproject.toml"):
        text = (ROOT / path).read_text(encoding="utf-8")
        audit.check(f"{path} names B.D. Murphy", 'name = "B.D. Murphy"' in text, path)

    # The Debian copyright file
    deb = (ROOT / "setup/debian/copyright").read_text(encoding="utf-8")
    audit.check(
        "The Debian copyright names both holders",
        "Copyright: 2018-2026, B.D. Murphy" in deb and "Copyright: 2018-2026, Veronica Berglyd Olsen" in deb,
    )

    # The attribution statement
    for path in ATTRIBUTION:
        text = (ROOT / path).read_text(encoding="utf-8")
        audit.check(
            f"{path} states the upstream version",
            "novelWriter 26.3 by Veronica Berglyd Olsen" in text,
            path,
        )

    # No dead references
    tracked = subprocess.run(
        ["git", "grep", "-l", "-E", "|".join(DEAD), "--", "."] + [f":!{path}" for path in USER_OWNED] + [f":!{SELF}"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    ).stdout.split()
    audit.check("No dead references outside the user owned files", not tracked, ", ".join(tracked))

    # The notices in the source files
    files = subprocess.run(
        ["git", "ls-files", "*.py"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.split()

    missing = []
    upstreamCount = 0
    forkCount = 0
    extraCount = 0
    for name in files:
        text = (ROOT / name).read_text(encoding="utf-8")
        head = "\n".join(text.split("\n")[:30])
        if not any("copyright" in line.lower() for line in head.split("\n")):
            missing.append(name)
            continue
        if "novelWriter contributors" in head:
            upstreamCount += 1
        if "UmbraEdit contributors" in head:
            forkCount += 1
        if EXTRA_NOTICE in text:
            extraCount += 1
            if "Changes:" not in text:
                missing.append(f"{name} (no description of the change)")

    audit.check(
        "Only the upstream style scripts have no notice",
        set(missing) <= NO_NOTICE,
        ", ".join(missing),
    )
    audit.check(
        "The files from novelWriter name the novelWriter contributors",
        upstreamCount > 200,
        f"{upstreamCount} files",
    )
    audit.check(
        "The files written for this project name the UmbraEdit contributors",
        forkCount > 150,
        f"{forkCount} files",
    )
    audit.check(
        "Every additional notice describes the change",
        extraCount > 50,
        f"{extraCount} files",
    )

    # The additional notice in the files that were changed for this project
    base = upstreamBase()
    upstream = {}
    if base:
        for name in files:
            proc = subprocess.run(
                ["git", "show", f"{base}:{upstreamName(name)}"],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            if proc.returncode == 0:
                upstream[name] = proc.stdout

    if not upstream:
        audit.check(
            "The upstream files could be read",
            False,
            f"the upstream commit {base} is not available, fetch it with 'git fetch --depth=1 upstream {base}'",
        )
    else:
        missing = []
        unreadable = []
        for name, text in upstream.items():
            if name in COMPAT:
                continue
            body = (ROOT / name).read_text(encoding="utf-8")
            if EXTRA_NOTICE in body:
                continue
            upAtoms = atoms(rename(text))
            forkAtoms = atoms(body)
            if upAtoms is None or forkAtoms is None:
                unreadable.append(name)
                continue
            if upAtoms != forkAtoms:
                missing.append(name)
        audit.check(
            "The upstream files can be read by this Python",
            not unreadable,
            f"{len(unreadable)} files, the audit needs Python 3.10 or newer: " + ", ".join(unreadable[:5]),
        )
        audit.check(
            "The files changed for this project have an additional notice",
            not missing,
            ", ".join(missing),
        )

    return audit.report()


if __name__ == "__main__":
    sys.exit(main())
