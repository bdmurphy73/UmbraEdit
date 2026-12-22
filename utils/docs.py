"""
UmbraEdit - Documentation
===========================

This file is a part of UmbraEdit.

Copyright (C) 2025 Veronica Berglyd Olsen and novelWriter contributors.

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
Changes: The documentation build reads the configuration on Python 3.9, and can build the PDF
manual with Tectonic when latexmk is not available.
"""  # noqa

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys

from pathlib import Path

try:
    import tomllib
except ImportError:
    import tomli as tomllib

from utils.common import ROOT_DIR, extractVersion, formatVersion, log, splitVersion, systemCall
from utils.manual import validate_manual_pdf

# Images folder sync
def sync_images_folder() -> None:
    """Sync /Volumes/1TB_APL_Storage/UmbraEdit/Images/ into docs/source/images/.

    This ensures the latest screenshots/logos from the source Images folder
    are available to the Sphinx build. Runs before every docs build.

    Also creates light/dark variants in _static/shots/ for the umbra-shot
    directive, which expects {name}-light.png and {name}-dark.png.
    """
    images_src = Path("/Volumes/1TB_APL_Storage/UmbraEdit/Images")
    images_dst = ROOT_DIR / "docs" / "source" / "images"
    shots_dst = ROOT_DIR / "docs" / "source" / "_static" / "shots"
    images_dst.mkdir(exist_ok=True, parents=True)
    shots_dst.mkdir(exist_ok=True, parents=True)

    if not images_src.is_dir():
        log(f"[cy]WARNING:[e] Images source folder not found: {images_src}")
        return

    copied = 0
    for src in images_src.iterdir():
        if src.name == ".DS_Store":
            continue
        dst = images_dst / src.name
        try:
            if not dst.exists() or src.stat().st_mtime > dst.stat().st_mtime:
                shutil.copy2(src, dst)
                log(f"  synced: {src.name}")
                copied += 1
        except (OSError, PermissionError) as exc:
            log(f"  ::warning::failed to copy {src.name}: {exc}")

    # Create light/dark variants for annotated screenshots (files ending in _annotated)
    annotated = list(images_dst.glob("*_annotated.*"))
    for src in annotated:
        for variant in ("-light", "-dark"):
            dst = shots_dst / f"{src.stem}{variant}{src.suffix}"
            try:
                if not dst.exists() or src.stat().st_mtime > dst.stat().st_mtime:
                    shutil.copy2(src, dst)
                    log(f"  shot variant: {dst.name}")
            except (OSError, PermissionError) as exc:
                log(f"  ::warning::failed to create shot variant {dst.name}: {exc}")

    if copied:
        log(f"  [cg]Synced {copied} image(s)[e]")
    else:
        log("  [cg]Images folder up to date[e]")


def updateDocsTranslationSources(args: argparse.Namespace) -> None:
    """Build the documentation .po files."""
    log("")
    log("[b]Building Docs Translation Files[e]")
    log("[b]===============================[e]")
    log("")

    docsDir = ROOT_DIR / "docs"
    locsDir = ROOT_DIR / "docs" / "source" / "locales"
    locsDir.mkdir(exist_ok=True)

    log("[b]Generating POT Files[e]")
    systemCall(["make", "gettext"], cwd=docsDir)
    log("")

    lang = args.lang
    update = []
    if lang == ["all"]:
        update = [i.stem for i in locsDir.iterdir() if i.is_dir()]
    else:
        update = lang

    log("[b]Generating PO Files[e]")
    log(f"Languages: {update}")
    log("")

    for code in update:
        systemCall(["sphinx-intl", "update", "-p", "build/gettext", "-l", code], cwd=docsDir)
        log("")

    log("[cg]Done[e]")
    log("")


def _buildTectonicPdf(docsDir: Path, code: str, env: dict[str, str]) -> str:
    """Build a PDF manual with Sphinx and Tectonic.

    Tectonic is used as a local fallback when latexmk is unavailable. The
    release CI uses latexmk, while this path keeps manual generation
    reproducible on developer machines that do not install a full TeX
    distribution.
    """
    latexDir = docsDir / "build" / "latex"
    doctreeDir = docsDir / "build" / "doctrees"
    if latexDir.exists():
        shutil.rmtree(latexDir)
    if doctreeDir.exists():
        shutil.rmtree(doctreeDir)

    sphinxCmd = [sys.executable, "-m", "sphinx", "-b", "latex"]
    if code != "en":
        sphinxCmd.extend(["-D", f"language={code}"])
    sphinxCmd.extend([str(docsDir / "source"), str(latexDir)])
    sphinxResult = subprocess.run(
        sphinxCmd,
        cwd=docsDir,
        env=env,
        check=True,
        capture_output=True,
        text=True,
    )

    tectonic = shutil.which("tectonic")
    if not tectonic:
        raise RuntimeError("Neither latexmk nor tectonic is available to build PDF manuals")
    tectonicCmd = [
        tectonic,
        "-X",
        "compile",
        "-r",
        "2",
        "--keep-logs",
        "--outdir",
        str(latexDir),
        str(latexDir / "manual.tex"),
    ]
    tectonicResult = subprocess.run(
        tectonicCmd,
        cwd=latexDir,
        env=env,
        check=True,
        capture_output=True,
        text=True,
    )
    return "\n".join((sphinxResult.stdout, sphinxResult.stderr, tectonicResult.stdout, tectonicResult.stderr))


def buildDocs(args: argparse.Namespace | None = None, *, pdf: bool = False) -> None:
    """Build the documentation files, either as HTML or PDF."""
    log("")
    log("[b]" + ("Building Docs Manuals" if pdf else "Building HTML Docs") + "[e]")
    log("[b]" + ("=====================" if pdf else "==================") + "[e]")
    log("")

    bldRoot = ROOT_DIR / "dist_doc" / "html"
    docsDir = ROOT_DIR / "docs"
    locsDir = ROOT_DIR / "docs" / "source" / "locales"
    pdfFile = docsDir / "build" / "latex" / "manual.pdf"
    locsDir.mkdir(exist_ok=True)
    bldRoot.mkdir(exist_ok=True, parents=True)
    locConf = tomllib.loads((locsDir / "config.toml").read_text(encoding="utf-8"))

    currVersion = extractVersion()[0]
    major, minor, _ = splitVersion(currVersion)
    intVersion = major * 100 + minor
    cutoffVersion = intVersion - 200

    lang = args.lang if args else ["all"]
    build = []
    if lang == ["all"]:
        build = ["en"] + [i.stem for i in locsDir.iterdir() if i.is_dir()]
    else:
        build = lang

    # Sync Images/ folder before building any language.
    sync_images_folder()

    for code in build:
        outDir = bldRoot / code
        env = os.environ.copy()
        env["SPHINX_I18N_VERSION"] = formatVersion(currVersion)
        pdfName = "manual.pdf"
        if code != "en":
            if code not in locConf:
                raise RuntimeError(f"No config for language code '{code}' in config.toml")

            locVersion = locConf[code].get("version", "")
            locMajor, locMinor, _ = splitVersion(locVersion)
            locIntVersion = locMajor * 100 + locMinor
            if locIntVersion < cutoffVersion:
                log(f"[cy]WARNING:[e] Skipping build for '{code}' because version is too old ({locVersion})")
                continue

            env["SPHINX_I18N_VERSION"] = formatVersion(locVersion)
            env["SPHINX_I18N_AUTHORS"] = ", ".join(locConf[code].get("authors", []))
            pdfName = f"manual_{code}.pdf"

        env["SPHINXOPTS"] = f"-D language={code}" if code != "en" else ""

        try:
            if pdf and not (shutil.which("latexmk") and shutil.which("make")):
                output = _buildTectonicPdf(docsDir, code, env)
            else:
                target = "latexpdf" if pdf else "html"
                result = subprocess.run(
                    ["make", "clean", target],
                    cwd=docsDir,
                    env=env,
                    check=True,
                    capture_output=True,
                    text=True,
                )
                output = "\n".join((result.stdout, result.stderr))
            log("\n".join(output.rstrip().splitlines()[-11:]))
            log("")
            if pdf:
                validate_manual_pdf(pdfFile)
                assetDir = ROOT_DIR / "umbraedit" / "assets"
                assetDir.mkdir(exist_ok=True, parents=True)
                os.replace(pdfFile, assetDir / pdfName)
            else:
                if outDir.exists():
                    shutil.rmtree(outDir)
                (docsDir / "build" / "html").rename(outDir)
        except subprocess.CalledProcessError as exc:
            raise RuntimeError(f"Documentation build returned error code {exc.returncode}") from exc
        except Exception as exc:
            raise RuntimeError(f"Documentation build failed for '{code}': {exc}") from exc

    log("")


def buildHtmlDocs(args: argparse.Namespace | None = None) -> None:
    """Build the documentation files."""
    buildDocs(args, pdf=False)


def buildPdfDocAssets(args: argparse.Namespace | None = None) -> None:
    """Build the documentation PDF files."""
    buildDocs(args, pdf=True)
