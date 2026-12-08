"""
UmbraEdit - Runtime Dependency Tests
====================================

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

import ast
import re
import sys
import sysconfig

from pathlib import Path

import pytest

try:  # Python 3.11 and later
    import tomllib
except ImportError:  # pragma: no cover
    import tomli as tomllib  # type: ignore[no-redef]

ROOT = Path(__file__).resolve().parent.parent

# The packages that provide a module under a name that differs from the
# name of the distribution they are published under
IMPORT_NAMES = {
    "pillow": "PIL",
    "pyenchant": "enchant",
    "pyobjc-framework-cocoa": "objc",
    "pyqt6": "PyQt6",
    "python-docx": "docx",
    "pyyaml": "yaml",
}

# The modules that are provided by the standard library, or by the
# project itself
IGNORED = {"umbraedit"}


def _stdlibModules() -> set[str]:
    """Return the names of the modules of the standard library.

    The list is built from the content of the standard library folder of
    the interpreter that runs the test, so that it is the same for all the
    supported versions of Python.
    """
    names = set(sys.builtin_module_names)
    stdlib = Path(sysconfig.get_paths()["stdlib"])
    if stdlib.is_dir():
        for item in stdlib.iterdir():
            names.add(item.name if item.is_dir() else item.stem)
    return names


def _declaredDependencies() -> set[str]:
    """Return the names of the runtime dependencies of the package."""
    data = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    names = set()
    for requirement in data["project"]["dependencies"]:
        name = re.split(r"[\s<>=!~;\[]", requirement.strip(), maxsplit=1)[0]
        names.add(name.lower().replace("_", "-"))
    return names


def _providedModules() -> set[str]:
    """Return the names of the modules the runtime dependencies provide."""
    modules = set()
    for name in _declaredDependencies():
        modules.add(IMPORT_NAMES.get(name, name.replace("-", "_")))
    return modules


def _moduleImports() -> dict[str, list[str]]:
    """Return the module level imports of the package.

    Only the imports that are run when the module is loaded are listed.
    Imports in a type checking block, and imports in a try block, are
    optional, and are not returned.
    """
    imports: dict[str, list[str]] = {}
    for path in sorted((ROOT / "umbraedit").rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in tree.body:
            names = []
            if isinstance(node, ast.Import):
                names = [alias.name.split(".")[0] for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                names = [node.module.split(".")[0]]
            for name in names:
                imports.setdefault(name, []).append(str(path.relative_to(ROOT)))
    return imports


@pytest.mark.umbra
def testDependencies_AllImportsAreDeclared():
    """Test that all module level imports are runtime dependencies."""
    stdlib = _stdlibModules()
    provided = _providedModules()

    missing = {}
    for name, files in _moduleImports().items():
        if name in stdlib or name in IGNORED:
            continue
        if name not in provided:
            missing[name] = files

    assert not missing, (
        "The following modules are imported by the package, but are not "
        "listed as runtime dependencies in pyproject.toml: "
        + ", ".join(f"{name} ({files[0]})" for name, files in sorted(missing.items()))
    )


@pytest.mark.umbra
def testDependencies_YamlIsARuntimeDependency():
    """Test that the YAML parser is a runtime dependency.

    The document module imports the YAML parser when it is loaded, and
    the document module is loaded when the application starts. If the
    parser is not a runtime dependency, the packaged builds cannot start.
    """
    assert "pyyaml" in _declaredDependencies()
    assert "yaml" in _moduleImports()
