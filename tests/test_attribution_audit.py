"""
UmbraEdit - Attribution Audit Tests
===================================

This file is a part of UmbraEdit.

Copyright (C) 2026 B.D. Murphy and UmbraEdit contributors.

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful, but
WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU
General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program. If not, see <https://www.gnu.org/licenses/>.
"""  # noqa

from __future__ import annotations

import subprocess
import sys

import pytest

from utils import umbra_attribution_audit as audit


@pytest.mark.base
def testAttribution_atomsIgnoreTypingOnly():
    """Test that a change of the type syntax does not change the atoms."""
    first = "def check(value: str | None) -> str:\n    return str(value)\n"
    second = "from typing import Optional\n\n\ndef check(value: Optional[str]) -> str:\n    return str(value)\n"
    assert audit.atoms(first) == audit.atoms(second)


@pytest.mark.base
def testAttribution_atomsIgnoreDocstring():
    """Test that the module docstring is not part of the atoms."""
    first = '"""One."""\n\n\nVALUE = 1\n'
    second = '"""Two."""\n\n\nVALUE = 1\n'
    assert audit.atoms(first) == audit.atoms(second)


@pytest.mark.base
def testAttribution_atomsSeeNewName():
    """Test that a new name is seen as a change."""
    first = "def check():\n    return 1\n"
    second = "def check():\n    return helper()\n\n\ndef helper():\n    return 1\n"
    assert audit.atoms(first) != audit.atoms(second)


@pytest.mark.base
def testAttribution_atomsSeeNewKeyword():
    """Test that a new keyword argument is seen as a change."""
    first = "def check(path):\n    return open(path)\n"
    second = "def check(path):\n    return open(path, encoding='utf-8')\n"
    assert audit.atoms(first) != audit.atoms(second)


@pytest.mark.base
def testAttribution_atomsOfBrokenSource():
    """Test that a source that cannot be parsed is reported as such."""
    assert audit.atoms("def check(:\n") is None


@pytest.mark.base
def testAttribution_upstreamName():
    """Test that the upstream file names are mapped correctly."""
    assert audit.upstreamName("umbraedit/core/storage.py") == "novelwriter/core/storage.py"
    assert audit.upstreamName("UmbraEdit.py") == "novelWriter.py"
    assert audit.upstreamName("utils/main.py") == "utils/main.py"


@pytest.mark.base
def testAttribution_baseIsRecorded():
    """Test that the upstream base commit is recorded."""
    base = audit.upstreamBase()
    assert base is not None
    assert len(base) == 40
    assert all(c in "0123456789abcdef" for c in base)


@pytest.mark.base
def testAttribution_auditRunsOnRepo():
    """Test that the audit passes on the actual repository.

    The audit needs the upstream commit the project was branched from. It
    is not part of a plain checkout, so the test is skipped when it is
    not available. The continuous integration checks fetch it.
    """
    base = audit.upstreamBase()
    if base is None:
        pytest.skip("The upstream base commit is not recorded")
    proc = subprocess.run(
        ["git", "cat-file", "-e", f"{base}^{{commit}}"],
        cwd=audit.ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        pytest.skip(f"The upstream commit {base} is not available")

    assert audit.main() == 0


if __name__ == "__main__":
    sys.exit(0)
