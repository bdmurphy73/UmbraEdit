"""
UmbraEdit - PyPI Build
========================

This file is a part of UmbraEdit.

Copyright (C) 2026 Veronica Berglyd Olsen and novelWriter contributors.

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

Additional Copyright (C) 2026 B.D. Murphy.
Changes: The package is built with the name of this project.
"""  # noqa

from __future__ import annotations

import argparse
import shutil
import sys

from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from utils.common import ROOT_DIR, SETUP_DIR, copySourceCode, freshFolder, log, systemCall, updateMetaFile


def pypi(args: argparse.Namespace) -> None:
    """Build sdist and wheel packages for PyPI."""
    log("")
    log("[b]Build PyPI Packages[e]")
    log("[b]===================[e]")
    log("")

    bldDir = ROOT_DIR / "dist_pypi"
    outDir = bldDir / "umbraedit_src"

    bldDir.mkdir(exist_ok=True)
    freshFolder(outDir)

    log("[b]Copying UmbraEdit source ...[e]")
    log("")

    copySourceCode(outDir)
    updateMetaFile(outDir / "umbraedit" / "assets" / "meta.toml", buildFormat="pypi", installSource="pypi")

    log("")
    log("[b]Copying additional files ...[e]")
    log("")

    shutil.copyfile(ROOT_DIR / "pyproject.toml", outDir / "pyproject.toml")
    log("[cg]Copied:[e] pyproject.toml")
    shutil.copyfile(ROOT_DIR / "LICENSE.md", outDir / "LICENSE.md")
    log("[cg]Copied:[e] LICENSE.md")

    (outDir / "setup").mkdir(exist_ok=True)
    shutil.copyfile(SETUP_DIR / "description_pypi.md", outDir / "setup" / "description_pypi.md")
    log("[cg]Copied:[e] setup/description_pypi.md")

    log("")
    log("[b]Running uv build ...[e]")
    log("")

    systemCall(["uv", "build", "--out-dir", str(bldDir), str(outDir)])
