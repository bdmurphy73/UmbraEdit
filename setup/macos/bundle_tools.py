#!/usr/bin/env python3
"""
UmbraEdit - macOS Bundle Tools
===============================

Helper utilities used by setup/macos/build-app.sh to trim the self-contained
macOS application bundle.

The bundle contains a complete Python runtime and all of its dependencies.
Most of that payload is not needed by UmbraEdit, so this script removes the
unused parts. The set of Qt frameworks that are kept is computed from the
actual link dependencies of the PyQt6 modules and plugins that are shipped,
so the trimming remains correct when Qt is updated.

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

import argparse
import json
import re
import shutil
import subprocess
import sys

from collections import deque
from pathlib import Path
from typing import Optional

# The PyQt6 modules that are kept in the bundle. These are the modules
# imported by the UmbraEdit code base, plus the ones needed by the Qt
# plugins that are shipped.
QT_MODULES = (
    "QtCore",
    "QtDBus",
    "QtGui",
    "QtNetwork",
    "QtPrintSupport",
    "QtSvg",
    "QtWidgets",
)

# The Qt plugin categories that are kept in the bundle.
QT_PLUGINS = (
    "generic",
    "iconengines",
    "imageformats",
    "networkinformation",
    "platforms",
    "styles",
    "tls",
)

# The Qt translation catalogues that are kept. These are the translations
# for QtCore and QtBase, which cover the standard dialogs.
QT_TRANSLATION = re.compile(r"^qt(base)?_[a-z]{2,3}(_[A-Za-z]+)?\.qm$")

# Parts of the Python standard library that UmbraEdit never uses.
PYTHON_MODULES = (
    "ensurepip",
    "idlelib",
    "lib2to3",
    "test",
    "tkinter",
    "turtledemo",
)

# The magic numbers that identify a Mach-O file. A bundle contains a lot of
# files, so the file type is detected from the content rather than from the
# file name.
MACHO_MAGICS = (
    b"\xfe\xed\xfa\xce",  # 32-bit, big endian
    b"\xfe\xed\xfa\xcf",  # 64-bit, big endian
    b"\xce\xfa\xed\xfe",  # 32-bit, little endian
    b"\xcf\xfa\xed\xfe",  # 64-bit, little endian
    b"\xca\xfe\xba\xbe",  # Universal binary
)

# The load commands that make a Mach-O file depend on a dynamic library.
DYLIB_COMMANDS = (
    "LC_LOAD_DYLIB",
    "LC_LOAD_WEAK_DYLIB",
    "LC_REEXPORT_DYLIB",
    "LC_LOAD_UPWARD_DYLIB",
    "LC_LAZY_LOAD_DYLIB",
)

# The prefixes of a library reference that are resolved by the dynamic loader
# relative to the file that holds the reference.
RELATIVE_PREFIXES = ("@loader_path/", "@executable_path/", "@rpath/")


def remove(path: Path) -> None:
    """Remove a file, a symlink or a directory tree."""
    if path.is_symlink() or path.is_file():
        path.unlink(missing_ok=True)
    elif path.is_dir():
        shutil.rmtree(path, ignore_errors=True)


def tree_size(path: Path) -> int:
    """Return the size of a directory tree in kibibytes."""
    result = subprocess.run(["du", "-sk", str(path)], capture_output=True, text=True, check=False)
    if result.returncode == 0 and result.stdout:
        return int(result.stdout.split()[0])
    return 0


def missingBytecode(roots: list[Path], tag: Optional[str] = None) -> list[str]:
    """Return the modules that have no bytecode cache.

    Python writes a bytecode cache next to every module it imports, unless
    it is told not to. The application bundle is signed, and a file that is
    added after the signature was made breaks the seal. Every module in the
    bundle must therefore have its cache compiled into the bundle, so that
    the application never has to write one.

    The tag is the cache tag of the interpreter the bundle ships, for
    instance ``cpython-312``. It must be given when the tools are run with
    a different interpreter than the one the bundle ships.
    """
    if tag is None:
        tag = sys.implementation.cache_tag
        if not tag:  # pragma: no cover
            return []
    missing: list[str] = []
    for root in roots:
        if not root.exists():
            continue
        for source in sorted(root.rglob("*.py")):
            cache = source.parent / "__pycache__" / f"{source.stem}.{tag}.pyc"
            if not cache.exists():
                missing.append(str(source))
    return missing


def linked_libraries(path: Path) -> list[str]:
    """Return the libraries a Mach-O binary links against."""
    try:
        result = subprocess.run(["otool", "-L", str(path)], capture_output=True, text=True, check=False)
    except OSError:
        return []
    libraries = []
    for line in result.stdout.splitlines()[1:]:
        name = line.strip().split(" ")[0]
        if name:
            libraries.append(name)
    return libraries


def isMachO(path: Path) -> bool:
    """Return whether a file is a Mach-O binary."""
    try:
        with path.open("rb") as inFile:
            return inFile.read(4) in MACHO_MAGICS
    except OSError:
        return False


def machOFiles(root: Path) -> list[Path]:
    """Return all Mach-O files in a folder tree."""
    result: list[Path] = []
    for path in sorted(root.rglob("*")):
        if path.is_symlink() or not path.is_file():
            continue
        if isMachO(path):
            result.append(path)
    return result


def loadInfo(path: Path) -> tuple[list[str], list[str]]:
    """Return the library references and the run paths of a Mach-O file.

    The references are the dynamic libraries the file depends on, and the
    run paths are the search paths used to resolve an ``@rpath`` reference.
    """
    try:
        result = subprocess.run(["otool", "-l", str(path)], capture_output=True, text=True, check=False)
    except OSError:
        return [], []

    dependencies: list[str] = []
    rpaths: list[str] = []
    mode = ""
    for line in result.stdout.splitlines():
        stripped = line.strip()
        if stripped.startswith("cmd "):
            command = stripped[4:].strip()
            if command in DYLIB_COMMANDS:
                mode = "dependency"
            elif command == "LC_RPATH":
                mode = "rpath"
            else:
                mode = ""
            continue
        if not mode:
            continue
        if mode == "rpath" and stripped.startswith("path "):
            value = stripped[5:].split(" (offset")[0].strip()
            if value and value not in rpaths:
                rpaths.append(value)
            mode = ""
        elif mode == "dependency" and stripped.startswith("name "):
            value = stripped[5:].split(" (offset")[0].strip()
            if value and value not in dependencies:
                dependencies.append(value)
            mode = ""

    return dependencies, rpaths


def isSystemLibrary(reference: str) -> bool:
    """Return whether a library reference points at a system library."""
    return reference.startswith(("/System/", "/usr/lib/"))


def expandRunPath(runPath: str, source: Path, executableDir: Path) -> Optional[Path]:
    """Expand a run path into an absolute folder path."""
    if runPath.startswith("@loader_path/"):
        return source.parent / runPath[len("@loader_path/") :]
    if runPath.startswith("@executable_path/"):
        return executableDir / runPath[len("@executable_path/") :]
    if runPath.startswith("/"):
        return Path(runPath)
    return None


def resolveReference(
    reference: str,
    source: Path,
    rpaths: list[str],
    executableDir: Path,
    bundleRoot: Path,
) -> tuple[bool, str]:
    """Resolve a library reference and report whether it can be loaded.

    The second value of the result is a message describing the problem when
    the reference cannot be resolved.
    """
    if reference.startswith("@loader_path/"):
        target = source.parent / reference[len("@loader_path/") :]
        if target.exists():
            return True, ""
        return False, f"unresolved reference {reference}"

    if reference.startswith("@executable_path/"):
        target = executableDir / reference[len("@executable_path/") :]
        if target.exists():
            return True, ""
        return False, f"unresolved reference {reference}"

    if reference.startswith("@rpath/"):
        leaf = reference[len("@rpath/") :]
        for runPath in rpaths:
            folder = expandRunPath(runPath, source, executableDir)
            if folder is None:
                continue
            if (folder / leaf).exists():
                return True, ""
        return False, f"unresolved reference {reference}"

    if reference.startswith("/"):
        if isSystemLibrary(reference):
            return True, ""
        # A library that is not a system library must be shipped in the
        # bundle. An absolute path would only resolve on the machine that
        # built the bundle, so it is never acceptable.
        if (bundleRoot / reference.lstrip("/")).exists():
            return True, ""
        return False, f"absolute reference {reference} is not shipped in the bundle"

    # A plain file name is looked up in the default search paths of the
    # dynamic loader. It cannot be verified here.
    return True, ""


def relocationProblems(root: Path, bundleRoot: Optional[Path] = None) -> list[str]:
    """Return the problems that would stop a folder tree from being moved.

    A library reference that points at an absolute path outside the bundle
    only resolves on the machine that built it. Such a reference is the
    reason an application bundle can start on the build machine and fail on
    every other machine.
    """
    problems: list[str] = []
    base = bundleRoot if bundleRoot is not None else root
    for file in machOFiles(root):
        dependencies, _ = loadInfo(file)
        for reference in dependencies:
            if not reference.startswith("/") or isSystemLibrary(reference):
                continue
            if (base / reference.lstrip("/")).exists():
                continue
            problems.append(f"{file.relative_to(base)}: {reference}")

    return problems


def verifyBundle(appPath: Path) -> list[str]:
    """Return the relocatability problems of an application bundle."""
    problems: list[str] = []
    executableDir = appPath / "Contents/MacOS"
    pythonDir = appPath / "Contents/Resources/python/bin"
    for candidate in sorted(pythonDir.glob("python3.*")):
        if candidate.is_file() and not candidate.is_symlink():
            executableDir = candidate.parent
            break

    for file in machOFiles(appPath):
        dependencies, rpaths = loadInfo(file)
        for reference in dependencies:
            resolved, message = resolveReference(reference, file, rpaths, executableDir, appPath)
            if not resolved:
                problems.append(f"{file.relative_to(appPath)}: {message}")

    return problems


def resolve_rpath(library: str, qt_lib: Path) -> Optional[Path]:
    """Resolve an @rpath library reference to a file in the Qt lib folder."""
    if not library.startswith("@rpath/"):
        return None
    relative = library[len("@rpath/") :]
    if ".framework/" in relative:
        parts = relative.split("/")
        return qt_lib / parts[0] / "Versions" / "A" / parts[-1]
    return qt_lib / relative


def qt_closure(site: Path) -> tuple[set[str], set[Path]]:
    """Compute the Qt frameworks and libraries needed by the bundled app.

    The result is the set of framework names, and the set of all files that
    are reachable from the PyQt6 modules and the shipped Qt plugins.
    """
    pyqt = site / "PyQt6"
    qt_lib = pyqt / "Qt6" / "lib"
    plugins = pyqt / "Qt6" / "plugins"

    seeds: list[Path] = []
    for module in QT_MODULES:
        candidate = pyqt / f"{module}.abi3.so"
        if candidate.is_file():
            seeds.append(candidate)
    for category in QT_PLUGINS:
        folder = plugins / category
        if folder.is_dir():
            seeds.extend(item for item in sorted(folder.iterdir()) if item.is_file())

    frameworks: set[str] = set()
    libraries: set[Path] = set()
    seen: set[Path] = set()
    queue = deque(seeds)
    while queue:
        current = queue.popleft()
        if current in seen or not current.exists():
            continue
        seen.add(current)
        libraries.add(current)
        for part in current.parts:
            if part.endswith(".framework"):
                frameworks.add(part)
                break
        for library in linked_libraries(current):
            target = resolve_rpath(library, qt_lib)
            if target is not None and target.exists() and target not in seen:
                queue.append(target)

    return frameworks, libraries


def trim_qt(site: Path) -> None:
    """Remove the Qt components that UmbraEdit does not need."""
    pyqt = site / "PyQt6"
    qt6 = pyqt / "Qt6"
    qt_lib = qt6 / "lib"
    plugins = qt6 / "plugins"
    bindings = pyqt / "bindings"

    frameworks, libraries = qt_closure(site)
    print(f"Qt frameworks kept: {', '.join(sorted(frameworks))}")

    for framework in sorted(qt_lib.glob("*.framework")):
        if framework.name not in frameworks:
            remove(framework)

    for library in sorted(qt_lib.glob("*.dylib")):
        if library not in libraries:
            remove(library)

    for category in sorted(plugins.iterdir()):
        if category.name not in QT_PLUGINS:
            remove(category)

    for module in sorted(pyqt.glob("Qt*.abi3.so")):
        if module.name.split(".")[0] not in QT_MODULES:
            remove(module)

    for stub in sorted(pyqt.glob("Qt*.pyi")):
        if stub.stem not in QT_MODULES:
            remove(stub)

    if bindings.is_dir():
        for binding in sorted(bindings.iterdir()):
            if binding.name not in QT_MODULES:
                remove(binding)

    translations = qt6 / "translations"
    if translations.is_dir():
        for item in sorted(translations.iterdir()):
            if not QT_TRANSLATION.match(item.name):
                remove(item)

    remove(qt6 / "qml")
    remove(qt6 / "qsci")
    remove(pyqt / "lupdate")
    remove(pyqt / "uic")


def clean_bytecode(folder: Path) -> None:
    """Remove cached bytecode files that no longer have a source file."""
    for cache in sorted(folder.rglob("__pycache__")):
        for item in sorted(cache.iterdir()):
            if not item.is_file() or not item.name.endswith(".pyc"):
                continue
            stem = item.name.split(".")[0]
            if not (cache.parent / f"{stem}.py").exists():
                remove(item)


def removeUnusedLibPython(root: Path) -> None:
    """Remove the shared libpython when nothing links against it.

    The standalone runtime ships a shared libpython so that C extensions
    can be built against it. The interpreter itself links the library
    statically, so the file is not needed at runtime. It is also the only
    file in the runtime that refers to an absolute path from the machine
    where the runtime was built, which makes it a hazard for a bundle that
    is moved to another computer.
    """
    candidates = sorted((root / "lib").glob("libpython*.dylib"))
    if not candidates:
        return

    referenced: set[str] = set()
    for file in machOFiles(root):
        dependencies, _ = loadInfo(file)
        for dependency in dependencies:
            referenced.add(Path(dependency).name)

    for candidate in candidates:
        if candidate.name not in referenced:
            print(f"Removing unused library: {candidate.name}")
            remove(candidate)


def trim_python(root: Path) -> None:
    """Remove the parts of a standalone Python runtime that aren't needed."""
    remove(root / "include")
    remove(root / "share")
    remove(root / "lib" / "pkgconfig")

    # Tcl/Tk is only needed for the interactive interpreter
    for pattern in ("tcl*", "tk*", "thread*", "itcl*", "libtcl*", "libtk*"):
        for item in sorted((root / "lib").glob(pattern)):
            remove(item)

    # Scripts that are not needed to run the app
    for pattern in ("2to3*", "idle3*", "pydoc3*", "pip*"):
        for item in sorted((root / "bin").glob(pattern)):
            remove(item)

    for folder in sorted((root / "lib").glob("python3.*")):
        for name in PYTHON_MODULES:
            remove(folder / name)
        clean_bytecode(folder)

    # The Tk bindings cannot be used without the Tcl/Tk libraries
    for folder in sorted((root / "lib").glob("python3.*/lib-dynload")):
        for item in sorted(folder.glob("_tkinter*.so")):
            remove(item)

    removeUnusedLibPython(root)


def trim_site(site: Path) -> None:
    """Remove the parts of the installed packages that aren't needed."""
    for cache in sorted(site.rglob("__pycache__")):
        remove(cache)
    for item in sorted(site.glob("*.dist-info")):
        for record in ("RECORD", "INSTALLER", "REQUESTED", "direct_url.json"):
            remove(item / record)


def managedPythonRoot() -> Optional[Path]:
    """Return the folder where uv keeps the Python runtimes it manages.

    Only the runtimes in this folder can be bundled with the application.
    A Python that is installed elsewhere on the system is either part of
    another application bundle, or it is a framework build that links
    against a fixed path in ``/Library/Frameworks``. Such a build works on
    the machine that built the bundle, and fails on every other machine.
    """
    try:
        result = subprocess.run(["uv", "python", "dir"], capture_output=True, text=True, check=False)
    except OSError:
        return None
    if result.returncode != 0 or not result.stdout.strip():
        return None
    root = Path(result.stdout.strip()).resolve()
    return root if root.is_dir() else None


def find_python(version: str) -> Optional[Path]:
    """Find a managed Python interpreter that can be bundled with the app.

    An interpreter that lives inside another application bundle must never
    be used. macOS derives the identity of a running application from the
    path of the executable that was launched, so an interpreter inside, for
    instance, Xcode's Python.app would make UmbraEdit register itself as
    "Python" in the menu bar and the Dock.

    The interpreter must also be relocatable, meaning that it must not
    depend on any library that lives outside the runtime itself. A Python
    framework build from python.org links against the fixed path
    ``/Library/Frameworks/Python.framework``, which only exists on the
    machine where it was installed.
    """
    result = subprocess.run(
        ["uv", "python", "list", "--only-installed", "--output-format", "json"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0 or not result.stdout.strip():
        return None

    try:
        entries = json.loads(result.stdout)
    except json.JSONDecodeError:
        return None

    managedRoot = managedPythonRoot()

    candidates: list[tuple[bool, Path]] = []
    for entry in entries:
        entryVersion = str(entry.get("version", ""))
        if entryVersion != version and not entryVersion.startswith(f"{version}."):
            continue
        path = Path(str(entry.get("path", "")))
        if not path.is_file():
            continue
        candidates.append((bool(entry.get("symlink")), path))

    # Prefer an interpreter that is installed directly over a symlink
    candidates.sort(key=lambda item: item[0])
    for _, path in candidates:
        resolved = path.resolve()
        if not resolved.is_file() or not resolved.name.startswith("python"):
            continue
        if ".app" in resolved.parts:
            continue
        if str(resolved).startswith(("/usr/bin/", "/bin/")):
            continue
        root = resolved.parent.parent
        if not (root / "lib").is_dir():
            continue
        if managedRoot is not None and not resolved.is_relative_to(managedRoot):
            continue
        if relocationProblems(root):
            continue
        return resolved

    return None


def main() -> int:
    """Run the bundle tools."""
    parser = argparse.ArgumentParser(description="Tools for the UmbraEdit macOS bundle")
    sub = parser.add_subparsers(dest="command", required=True)

    cmdFind = sub.add_parser("find-python", help="Find a Python interpreter to bundle")
    cmdFind.add_argument("--version", required=True, help="Python version, for instance 3.12")

    cmdTrim = sub.add_parser("trim", help="Trim the bundle")
    cmdTrim.add_argument("--python", required=True, help="Path to the bundled Python runtime")
    cmdTrim.add_argument("--site", required=True, help="Path to the bundled site-packages folder")

    cmdVerify = sub.add_parser("verify", help="Verify that the bundle can be moved")
    cmdVerify.add_argument("--app", required=True, help="Path to the application bundle")

    cmdBytecode = sub.add_parser("check-bytecode", help="Check that every module has its bytecode cache")
    cmdBytecode.add_argument("--root", action="append", required=True, help="Folder to check")
    cmdBytecode.add_argument(
        "--tag", default=None, help="The cache tag of the bundled interpreter, for instance cpython-312"
    )

    args = parser.parse_args()

    if args.command == "find-python":
        path = find_python(args.version)
        if path is None:
            return 1
        print(path)
        return 0

    if args.command == "verify":
        appPath = Path(args.app)
        problems = verifyBundle(appPath)
        if problems:
            print(f"Bundle verification FAILED for {appPath}:")
            for problem in problems:
                print(f"  {problem}")
            return 1
        print(f"Bundle verification PASSED: {appPath} does not depend on the build machine.")
        return 0

    if args.command == "check-bytecode":
        missing = missingBytecode([Path(root) for root in args.root], args.tag)
        if missing:
            print("The following modules have no bytecode cache:")
            for name in missing:
                print(f"  {name}")
            return 1
        print("Every module in the bundle has its bytecode cache.")
        return 0

    root = Path(args.python)
    site = Path(args.site)

    print(f"Trimming the Python runtime at {root}")
    trim_python(root)
    trim_site(site)
    print(f"Trimming Qt at {site}")
    trim_qt(site)

    print(f"Bundle size: {tree_size(root) // 1024} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
