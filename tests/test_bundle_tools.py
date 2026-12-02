"""
UmbraEdit - macOS Bundle Tests
==============================

This file is a part of UmbraEdit.

Copyright (C) 2026 B.D. Murphy and UmbraEdit contributors.

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful, but
WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU
General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program.  If not, see <https://www.gnu.org/licenses/>.
"""  # noqa

from __future__ import annotations

import json
import re

from pathlib import Path

import pytest

from setup.macos import bundle_tools

ROOT = Path(__file__).resolve().parent.parent


class _FakeResult:
    """A stand-in for the result of a subprocess call."""

    def __init__(self, stdout: str = "", returncode: int = 0):
        self.stdout = stdout
        self.returncode = returncode


def _pythonTree(root: Path, version: str = "3.12") -> Path:
    """Create a folder tree that looks like a managed Python runtime."""
    binDir = root / "bin"
    libDir = root / "lib"
    binDir.mkdir(parents=True)
    libDir.mkdir(parents=True)
    binary = binDir / f"python{version}"
    binary.write_bytes(b"\xcf\xfa\xed\xfe")
    return binary


def _fakeUv(monkeypatch: pytest.MonkeyPatch, entries: list[dict], managedRoot: Path) -> None:
    """Make the bundle tools see a fixed list of Python installations."""

    def fakeRun(command, **kwargs):  # noqa: N803
        if command[:2] == ["uv", "python"]:
            if command[2] == "dir":
                return _FakeResult(f"{managedRoot}\n")
            return _FakeResult(json.dumps(entries))
        return _FakeResult("", 1)

    monkeypatch.setattr(bundle_tools.subprocess, "run", fakeRun)


@pytest.mark.base
def testBundle_findPythonRejectsSystemInterpreter(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Test that a Python outside the managed folder is not bundled.

    A Python framework build from python.org links against the fixed path
    /Library/Frameworks/Python.framework. It works on the machine where it
    was installed, and nowhere else, so it must never be bundled.
    """
    managedRoot = tmp_path / "managed"
    systemRoot = tmp_path / "system"
    managedRoot.mkdir()
    systemRoot.mkdir()

    managed = _pythonTree(managedRoot)
    system = _pythonTree(systemRoot)

    _fakeUv(
        monkeypatch,
        [
            {"version": "3.12.16", "path": str(managed), "symlink": None},
            {"version": "3.12.13", "path": str(system), "symlink": None},
        ],
        managedRoot,
    )
    monkeypatch.setattr(bundle_tools, "relocationProblems", lambda root: [])

    assert bundle_tools.find_python("3.12") == managed.resolve()


@pytest.mark.base
def testBundle_findPythonRejectsFrameworkBuild(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Test that a runtime with an absolute library reference is rejected."""
    managedRoot = tmp_path / "managed"
    managedRoot.mkdir()
    binary = _pythonTree(managedRoot)

    _fakeUv(
        monkeypatch,
        [{"version": "3.12.16", "path": str(binary), "symlink": None}],
        managedRoot,
    )
    monkeypatch.setattr(
        bundle_tools,
        "relocationProblems",
        lambda root: [f"{root}/bin/python3.12: /Library/Frameworks/Python.framework"],
    )

    assert bundle_tools.find_python("3.12") is None


@pytest.mark.base
def testBundle_findPythonRejectsMissingRuntime(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Test that no runtime is returned when the version is not installed."""
    managedRoot = tmp_path / "managed"
    managedRoot.mkdir()
    _fakeUv(monkeypatch, [], managedRoot)

    assert bundle_tools.find_python("3.12") is None


@pytest.mark.base
def testBundle_relocationProblemsDetectsAbsoluteReference(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Test that an absolute library reference is reported."""
    binary = tmp_path / "bin" / "python3.12"
    binary.parent.mkdir(parents=True)
    binary.write_bytes(b"\xcf\xfa\xed\xfe")

    monkeypatch.setattr(bundle_tools, "machOFiles", lambda root: [binary])
    monkeypatch.setattr(
        bundle_tools,
        "loadInfo",
        lambda path: (["/Library/Frameworks/Python.framework/Versions/3.12/Python"], []),
    )

    problems = bundle_tools.relocationProblems(tmp_path)
    assert len(problems) == 1
    assert "Python.framework" in problems[0]


@pytest.mark.base
def testBundle_relocationProblemsAcceptsSystemLibraries(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Test that the system libraries are not reported."""
    binary = tmp_path / "bin" / "python3.12"
    binary.parent.mkdir(parents=True)
    binary.write_bytes(b"\xcf\xfa\xed\xfe")

    monkeypatch.setattr(bundle_tools, "machOFiles", lambda root: [binary])
    monkeypatch.setattr(
        bundle_tools,
        "loadInfo",
        lambda path: (["/usr/lib/libSystem.B.dylib", "/System/Library/Foo"], []),
    )

    assert bundle_tools.relocationProblems(tmp_path) == []


@pytest.mark.base
def testBundle_verifyDetectsBrokenReference(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Test that a bundle with a broken reference fails the verification."""
    appPath = tmp_path / "UmbraEdit.app"
    binary = appPath / "Contents/Resources/python/bin/python3.12"
    binary.parent.mkdir(parents=True)
    binary.write_bytes(b"\xcf\xfa\xed\xfe")

    monkeypatch.setattr(bundle_tools, "machOFiles", lambda root: [binary])
    monkeypatch.setattr(
        bundle_tools,
        "loadInfo",
        lambda path: (["/Library/Frameworks/Python.framework/Versions/3.12/Python"], []),
    )

    problems = bundle_tools.verifyBundle(appPath)
    assert len(problems) == 1
    assert "not shipped in the bundle" in problems[0]


@pytest.mark.base
def testBundle_verifyAcceptsRelativeReference(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Test that a bundle with a relative reference passes the verification."""
    appPath = tmp_path / "UmbraEdit.app"
    binary = appPath / "Contents/Resources/python/bin/python3.12"
    binary.parent.mkdir(parents=True)
    binary.write_bytes(b"\xcf\xfa\xed\xfe")

    library = appPath / "Contents/Resources/python/lib/libpython3.12.dylib"
    library.parent.mkdir(parents=True)
    library.write_bytes(b"\xcf\xfa\xed\xfe")

    monkeypatch.setattr(bundle_tools, "machOFiles", lambda root: [binary])
    monkeypatch.setattr(
        bundle_tools,
        "loadInfo",
        lambda path: (["@rpath/libpython3.12.dylib"], ["@loader_path/../lib"]),
    )

    assert bundle_tools.verifyBundle(appPath) == []


@pytest.mark.base
def testBundle_resolveReferenceRelativeToLoader(tmp_path: Path):
    """Test that a loader path reference is resolved next to the file."""
    source = tmp_path / "lib" / "module.so"
    source.parent.mkdir(parents=True)
    library = tmp_path / "lib" / "libthing.dylib"
    library.write_bytes(b"\xcf\xfa\xed\xfe")

    resolved, message = bundle_tools.resolveReference("@loader_path/libthing.dylib", source, [], tmp_path, tmp_path)
    assert resolved is True
    assert message == ""


@pytest.mark.base
def testBundle_resolveReferenceRejectsMissingLibrary(tmp_path: Path):
    """Test that a reference to a missing library is rejected."""
    source = tmp_path / "lib" / "module.so"
    source.parent.mkdir(parents=True)

    resolved, message = bundle_tools.resolveReference("@loader_path/libthing.dylib", source, [], tmp_path, tmp_path)
    assert resolved is False
    assert "unresolved" in message


@pytest.mark.base
def testBundle_resolveReferenceRejectsAbsoluteLibrary(tmp_path: Path):
    """Test that an absolute reference outside the bundle is rejected."""
    source = tmp_path / "lib" / "module.so"
    source.parent.mkdir(parents=True)

    resolved, message = bundle_tools.resolveReference(
        "/Library/Frameworks/Python.framework/Versions/3.12/Python", source, [], tmp_path, tmp_path
    )
    assert resolved is False
    assert "not shipped in the bundle" in message


@pytest.mark.base
def testBundle_resolveReferenceAcceptsSystemLibrary(tmp_path: Path):
    """Test that a system library is accepted."""
    source = tmp_path / "lib" / "module.so"
    source.parent.mkdir(parents=True)

    resolved, message = bundle_tools.resolveReference("/usr/lib/libSystem.B.dylib", source, [], tmp_path, tmp_path)
    assert resolved is True
    assert message == ""


@pytest.mark.base
def testBundle_removeUnusedLibPython(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Test that an unreferenced libpython is removed from the runtime."""
    libDir = tmp_path / "lib"
    libDir.mkdir()
    libPython = libDir / "libpython3.12.dylib"
    libPython.write_bytes(b"\xcf\xfa\xed\xfe")

    binary = tmp_path / "bin" / "python3.12"
    binary.parent.mkdir(parents=True)
    binary.write_bytes(b"\xcf\xfa\xed\xfe")

    monkeypatch.setattr(bundle_tools, "machOFiles", lambda root: [binary])
    monkeypatch.setattr(bundle_tools, "loadInfo", lambda path: (["/usr/lib/libSystem.B.dylib"], []))

    bundle_tools.removeUnusedLibPython(tmp_path)
    assert not libPython.exists()


@pytest.mark.base
def testBundle_removeUnusedLibPythonKeepsReferenced(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Test that a referenced libpython is kept in the runtime."""
    libDir = tmp_path / "lib"
    libDir.mkdir()
    libPython = libDir / "libpython3.12.dylib"
    libPython.write_bytes(b"\xcf\xfa\xed\xfe")

    binary = tmp_path / "bin" / "python3.12"
    binary.parent.mkdir(parents=True)
    binary.write_bytes(b"\xcf\xfa\xed\xfe")

    monkeypatch.setattr(bundle_tools, "machOFiles", lambda root: [binary])
    monkeypatch.setattr(bundle_tools, "loadInfo", lambda path: (["libpython3.12.dylib"], []))

    bundle_tools.removeUnusedLibPython(tmp_path)
    assert libPython.exists()


@pytest.mark.base
def testBundle_missingBytecodeFindsModuleWithoutCache(tmp_path: Path):
    """Test that a module without a bytecode cache is reported."""
    package = tmp_path / "package"
    package.mkdir()
    (package / "module.py").write_text("VALUE = 1\n", encoding="utf-8")

    missing = bundle_tools.missingBytecode([tmp_path], "cpython-312")
    assert missing == [str(package / "module.py")]


@pytest.mark.base
def testBundle_missingBytecodeAcceptsCompleteFolder(tmp_path: Path):
    """Test that a module with a bytecode cache is not reported."""
    package = tmp_path / "package"
    package.mkdir()
    (package / "module.py").write_text("VALUE = 1\n", encoding="utf-8")
    cache = package / "__pycache__"
    cache.mkdir()
    (cache / "module.cpython-312.pyc").write_bytes(b"\x00")

    assert bundle_tools.missingBytecode([tmp_path], "cpython-312") == []


@pytest.mark.base
def testBundle_missingBytecodeIgnoresOtherTags(tmp_path: Path):
    """Test that a cache written by another interpreter is not accepted."""
    package = tmp_path / "package"
    package.mkdir()
    (package / "module.py").write_text("VALUE = 1\n", encoding="utf-8")
    cache = package / "__pycache__"
    cache.mkdir()
    (cache / "module.cpython-311.pyc").write_bytes(b"\x00")

    missing = bundle_tools.missingBytecode([tmp_path], "cpython-312")
    assert missing == [str(package / "module.py")]


@pytest.mark.base
def testBundle_launcherDoesNotWriteBytecode():
    """Test that the launcher stops Python from writing to the bundle.

    Python writes a bytecode cache next to every module it imports. The
    bundle is signed, and a file that is added after the signature was
    made breaks the seal. macOS can then refuse to start the application,
    or report it as damaged.
    """
    launcher = (ROOT / "setup/macos/umbraedit_launcher.sh").read_text(encoding="utf-8")
    match = re.search(r'^exec -a "UmbraEdit".*$', launcher, re.MULTILINE)
    assert match is not None, "the launcher does not start the application"
    flags = [tok for tok in match.group(0).split() if tok.startswith("-") and not tok.startswith("--")]
    assert any("B" in flag for flag in flags), "the launcher does not pass the -B flag"


@pytest.mark.base
def testBundle_buildScriptProtectsTheSignature():
    """Test that the build script keeps the signature of the bundle intact.

    The bytecode must be compiled into the bundle before it is signed, and
    the signature must be checked again after the application has been
    started. Without the second check, a bundle that changes itself while
    it runs is shipped without anyone noticing.
    """
    script = (ROOT / "setup/macos/build-app.sh").read_text(encoding="utf-8")
    assert "compileall" in script, "the bytecode is not compiled into the bundle"
    assert "--invalidation-mode checked-hash" in script, "the bytecode is not checked against the source"

    sign = script.index("codesign --force --deep --sign -")
    compile_ = script.index("compileall")
    assert compile_ < sign, "the bytecode is compiled after the bundle is signed"

    checks = [m.start() for m in re.finditer(r"codesign --verify --deep --strict", script)]
    assert len(checks) >= 3, "the signature is not checked after the application has run"
