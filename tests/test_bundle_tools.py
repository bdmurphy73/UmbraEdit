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

from pathlib import Path

import pytest

from setup.macos import bundle_tools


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
