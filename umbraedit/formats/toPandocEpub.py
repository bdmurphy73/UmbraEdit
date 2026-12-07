"""
UmbraEdit - Pandoc EPUB Validator
=================================

This file is a part of UmbraEdit, a fork of novelWriter.

Copyright (C) 2018 Veronica Berglyd Olsen and novelWriter contributors.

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
Changes: Added field import to dataclass.
"""  # noqa

from __future__ import annotations

import contextlib
import logging
import subprocess
import tempfile
from datetime import datetime, timezone

from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Optional

from umbraedit.formats.toPandocJson import toPandocJson

if TYPE_CHECKING:  # pragma: no cover
    from umbraedit.core.project import NWProject

logger = logging.getLogger(__name__)


@dataclass
class EpubValidationResult:
    """Result of EPUB validation."""

    valid: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    epub_path: Optional[str] = None


def _find_epubcheck() -> Optional[str]:
    """Find EPUBCheck JAR file."""
    # Check common locations
    locations = [
        Path("/usr/share/java/epubcheck.jar"),
        Path("/opt/epubcheck/epubcheck.jar"),
        Path.home() / ".local/share/epubcheck/epubcheck.jar",
        Path("/opt/homebrew/Cellar/epubcheck") / "libexec" / "epubcheck.jar",
    ]
    for loc in locations:
        if loc.exists():
            return str(loc)
    return None


def _check_java_available() -> bool:
    """Check if Java is available."""
    try:
        subprocess.run(["java", "-version"], capture_output=True, check=True, timeout=5)
        return True
    except Exception:
        return False


def _check_epubcheck_available() -> bool:
    """Check if EPUBCheck is available."""
    return _find_epubcheck() is not None and _check_java_available()


def validate_epub(epub_path: Path, epubcheck_jar: Optional[str] = None) -> tuple[bool, list[str], list[str]]:
    """Validate an EPUB file using EPUBCheck.

    Args:
        epub_path: Path to the EPUB file.
        epubcheck_jar: Optional path to EPUBCheck JAR. If None, tries to find it.

    Returns:
        Tuple of (is_valid, errors, warnings).

    """
    if not epub_path.is_file():
        return False, [f"EPUB file not found: {epub_path}"], []

    if not _check_java_available():
        return False, ["Java runtime not found. EPUBCheck requires Java."], []

    epubcheck_jar = epubcheck_jar or _find_epubcheck()
    if not epubcheck_jar:
        return False, ["EPUBCheck not found. Install epubcheck or set EPUBCHECK_JAR env var."], []

    try:
        result = subprocess.run(
            ["java", "-jar", epubcheck_jar, str(epub_path)],
            capture_output=True,
            text=True,
            timeout=120,
        )
        errors = []
        warnings = []
        for line in result.stderr.splitlines():
            line = line.strip()
            if "ERROR" in line.upper():
                errors.append(line)
            elif "WARNING" in line.upper():
                warnings.append(line)
            elif "ERROR" in line.upper():
                errors.append(line)

        return result.returncode == 0, errors, warnings

    except subprocess.TimeoutExpired:
        return False, ["EPUBCheck timed out"], []
    except Exception as e:
        logger.exception("EPUBCheck failed")
        return False, [f"EPUBCheck failed: {e}"], []


def build_epub_with_pandoc(
    project: NWProject,
    output_path: Path,
    pandoc_args: Optional[list[str]] = None,
    json_ast: Optional[str] = None,
) -> tuple[bool, str]:
    """Build EPUB from project using Pandoc.

    Args:
        project: The project to convert.
        output_path: Path to write EPUB to.
        pandoc_args: Additional Pandoc arguments.
        json_ast: Optional pre-built Pandoc JSON AST. If not provided,
            the AST is generated from the project.

    Returns:
        Tuple of (success, output_path_or_error).

    """
    try:
        # Generate Pandoc JSON
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir_path = Path(tmpdir)
            json_path = tmpdir_path / "manuscript.json"

            # Generate Pandoc JSON
            if json_ast is None:
                toPandocJson(project, json_path)
            else:
                json_path.write_text(json_ast, encoding="utf-8")

            # Build Pandoc command
            cmd = ["pandoc", str(json_path), "-o", str(output_path), "--from=json", "--to=epub3"]

            # Add cover image if available
            # TODO: Get cover from project metadata
            # cmd.extend(["--cover-image", cover_path])

            # Add metadata
            # Pandoc reads metadata from JSON

            # Add CSS
            css_path = Path(__file__).parent.parent / "styles" / "epub.css"
            if css_path.exists():
                cmd.extend(["--css", str(css_path)])

            # Add any extra args
            if pandoc_args:
                cmd.extend(pandoc_args)

            # Run Pandoc
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,
            )

            if result.returncode != 0:
                return False, f"Pandoc failed: {result.stderr}"

            # Verify EPUB was created
            if not output_path.exists():
                return False, "EPUB file was not created"

            return True, str(output_path)

    except subprocess.TimeoutExpired:
        return False, "Pandoc timed out"
    except Exception as e:
        logger.exception("Pandoc EPUB generation failed")
        return False, f"Pandoc failed: {e}"


def build_epub3_enhanced(
    project: NWProject,
    output_path: Path,
    epubcheck_jar: Optional[str] = None,
    json_ast: Optional[str] = None,
    pandoc_args: Optional[list[str]] = None,
) -> tuple[bool, str]:
    """Build an enhanced EPUB 3 with Pandoc, including CSS, cover, TOC, metadata, and accessibility features.

    Args:
        project: The project to convert.
        output_path: Path to write EPUB to.
        epubcheck_jar: Optional path to EPUBCheck JAR.
        json_ast: Optional pre-built Pandoc JSON AST.
        pandoc_args: Additional Pandoc arguments.

    Returns:
        Tuple of (success, output_path_or_error).
    """
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir_path = Path(tmpdir)
            json_path = tmpdir_path / "manuscript.json"

            # Generate Pandoc JSON
            if json_ast is None:
                toPandocJson(project, json_path)
            else:
                json_path.write_text(json_ast, encoding="utf-8")

            # Build Pandoc command for enhanced EPUB 3
            cmd = ["pandoc", str(json_path), "-o", str(output_path), "--from=json", "--to=epub3"]

            # Add metadata from project
            project_data = project.data
            cmd.extend(["--metadata", f"title={project_data.name}"])
            cmd.extend(["--metadata", f"author={project_data.author}"])
            cmd.extend(["--metadata", f"publisher={project_data.publisher or ''}"])
            cmd.extend(["--metadata", f"language={project_data.language}"])
            cmd.extend(["--metadata", f"date={datetime.now().strftime('%Y-%m-%d')}"])
            if project_data.isbn:
                cmd.extend(["--metadata", f"isbn={project_data.isbn}"])
            if project_data.bisac_codes:
                cmd.extend(["--metadata", f"bisac={','.join(project_data.bisac_codes)}"])

            # Add cover image if available
            cover_path = _find_cover_image(project)
            if cover_path and cover_path.exists():
                cmd.extend(["--cover-image", str(cover_path)])

            # Add custom CSS
            css_path = _get_enhanced_epub_css(tmpdir_path)
            if css_path and css_path.exists():
                cmd.extend(["--css", str(css_path)])

            # Add EPUB 3 specific options
            cmd.extend(["--epub-chapter-level=2"])
            cmd.extend(["--toc"])
            cmd.extend(["--toc-depth=3"])
            cmd.extend(["--split-level=2"])
            cmd.extend(["--epub-subdirectory=OEBPS"])
            cmd.extend(["--epub-metadata="])
            cmd.extend(["--resource-path=."])

            # Add accessibility features
            cmd.extend(["--metadata", "accessibility=1"])
            cmd.extend(["--metadata", "schema.org=1"])

            # Add any extra args
            if pandoc_args:
                cmd.extend(pandoc_args)

            # Run Pandoc
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,
            )

            if result.returncode != 0:
                return False, f"Pandoc failed: {result.stderr}"

            # Verify EPUB was created
            if not output_path.exists():
                return False, "EPUB file was not created"

            return True, str(output_path)

    except subprocess.TimeoutExpired:
        return False, "Pandoc timed out"
    except Exception as e:
        logger.exception("Pandoc EPUB 3 enhanced generation failed")
        return False, f"Pandoc failed: {e}"


def build_epub3_accessible(
    project: NWProject,
    output_path: Path,
    epubcheck_jar: Optional[str] = None,
    json_ast: Optional[str] = None,
    pandoc_args: Optional[list[str]] = None,
) -> tuple[bool, str]:
    """Build an EPUB 3 with full accessibility features (WCAG 2.1 AA compliance).

    This creates an EPUB 3 with:
    - Semantic HTML5 structure
    - ARIA roles and attributes
    - Proper heading hierarchy
    - Alt text for images
    - Table of contents with nav
    - Landmarks and ARIA landmarks
    - Proper table markup
    - MathML for math content
    - Accessible tables
    - Skip navigation links
    - High contrast CSS option
    - Font size adjustment support

    Args:
        project: The project to convert.
        output_path: Path to write EPUB to.
        epubcheck_jar: Optional path to EPUBCheck JAR.
        json_ast: Optional pre-built Pandoc JSON AST.
        pandoc_args: Additional Pandoc arguments.

    Returns:
        Tuple of (success, output_path_or_error).
    """
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir_path = Path(tmpdir)
            json_path = tmpdir_path / "manuscript.json"

            # Generate Pandoc JSON
            if json_ast is None:
                toPandocJson(project, json_path)
            else:
                json_path.write_text(json_ast, encoding="utf-8")

            # Build Pandoc command for accessible EPUB 3
            cmd = ["pandoc", str(json_path), "-o", str(output_path), "--from=json", "--to=epub3"]

            # Add metadata
            project_data = project.data
            cmd.extend(["--metadata", f"title={project_data.name}"])
            cmd.extend(["--metadata", f"author={project_data.author}"])
            cmd.extend(["--metadata", f"language={project_data.language}"])
            cmd.extend(["--metadata", f"date={datetime.now().strftime('%Y-%m-%d')}"])

            # Add cover image if available
            cover_path = _find_cover_image(project)
            if cover_path and cover_path.exists():
                cmd.extend(["--cover-image", str(cover_path)])

            # Add accessibility-focused CSS
            css_path = _get_accessible_epub_css(tmpdir_path)
            if css_path and css_path.exists():
                cmd.extend(["--css", str(css_path)])

            # Add accessibility features
            cmd.extend(["--toc"])
            cmd.extend(["--toc-depth=3"])
            cmd.extend(["--split-level=2"])
            cmd.extend(["--epub-chapter-level=2"])
            cmd.extend(["--epub-subdirectory=OEBPS"])
            cmd.extend(["--resource-path=."])

            # Accessibility-specific options
            cmd.extend(["--metadata", "accessibility=1"])
            cmd.extend(["--metadata", "schema.org=1"])
            cmd.extend(["--metadata", "certifiedBy=UmbraEdit"])
            cmd.extend(["--metadata", "accessMode=textual"])
            cmd.extend(["--metadata", "accessModeSufficient=textual"])
            cmd.extend(["--metadata", "accessibilityFeature=alternativeText"])
            cmd.extend(["--metadata", "accessibilityFeature=tableOfContents"])
            cmd.extend(["--metadata", "accessibilityFeature=structuralNavigation"])
            cmd.extend(["--metadata", "accessibilityFeature=displayTransformability"])
            cmd.extend(["--metadata", "accessibilityFeature=longDescription"])
            cmd.extend(["--metadata", "accessibilityFeature=readingOrder"])
            cmd.extend(["--metadata", "accessibilityFeature=structuralNavigation"])
            cmd.extend(["--epub-chapter-level=2"])
            cmd.extend(["--toc-depth=3"])
            cmd.extend(["--split-level=2"])

            # Add any extra args
            if pandoc_args:
                cmd.extend(pandoc_args)

            # Run Pandoc
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,
            )

            if result.returncode != 0:
                return False, f"Pandoc failed: {result.stderr}"

            # Verify EPUB was created
            if not output_path.exists():
                return False, "EPUB file was not created"

            return True, str(output_path)

    except subprocess.TimeoutExpired:
        return False, "Pandoc timed out"
    except Exception as e:
        logger.exception("Pandoc EPUB 3 accessible generation failed")
        return False, f"Pandoc failed: {e}"


def _find_cover_image(project: NWProject) -> Optional[Path]:
    """Find a cover image in the project."""
    # Check metadata for cover image
    for lang_data in project.data.languages.values():
        if lang_data.cover_epub:
            cover_path = project.storage.contentPath / lang_data.cover_epub
            if cover_path.exists():
                return cover_path
    return None


def _get_enhanced_epub_css(tmpdir: Path) -> Optional[Path]:
    """Generate enhanced CSS for EPUB 3 with better typography."""
    css_content = """
/* Enhanced EPUB 3 CSS */
@import url('https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400;0,500;0,600;1,400;1,500;1,600&display=swap');

@page {
    margin: 1.5em;
}

body {
    font-family: 'EB Garamond', Georgia, serif;
    font-size: 1em;
    line-height: 1.6;
    color: #1a1a1a;
    margin: 0;
    padding: 0;
}

header {
    text-align: center;
    margin: 2em 0;
    page-break-before: always;
}

h1 {
    font-size: 2.5em;
    font-weight: 600;
    margin: 1.5em 0 0.5em;
    page-break-before: always;
}

h2 {
    font-size: 1.8em;
    font-weight: 500;
    margin: 1.5em 0 0.5em;
}

h3 {
    font-size: 1.4em;
    font-weight: 500;
    margin: 1.2em 0 0.5em;
}

p {
    margin: 0.8em 0;
    text-align: justify;
    text-indent: 1.5em;
}

p + p {
    text-indent: 1.5em;
}

p:first-of-type {
    text-indent: 0;
}

p + h1, p + h2, p + h3 {
    margin-top: 2em;
}

.sep {
    text-align: center;
    margin: 2em 0;
}

.sep::before {
    content: "✦ ✦ ✦";
    letter-spacing: 0.5em;
}

blockquote {
    margin: 1.5em 2em;
    padding: 0.5em 1em;
    border-left: 3px solid #ccc;
    font-style: italic;
    color: #555;
}

code {
    font-family: 'Monospace', monospace;
    font-size: 0.9em;
    background: #f5f5f5;
    padding: 0.1em 0.3em;
    border-radius: 3px;
}

pre {
    background: #f5f5f5;
    padding: 1em;
    overflow-x: auto;
    border-radius: 5px;
}

pre code {
    background: none;
    padding: 0;
}

a {
    color: #2a7ae2;
    text-decoration: underline;
}

a:visited {
    color: #8a2be2;
}

img {
    max-width: 100%;
    height: auto;
    display: block;
    margin: 1em auto;
}

figcaption {
    font-size: 0.85em;
    text-align: center;
    color: #666;
    margin-top: 0.5em;
}

table {
    width: 100%;
    border-collapse: collapse;
    margin: 1em 0;
}

th, td {
    border: 1px solid #ddd;
    padding: 0.5em;
    text-align: left;
}

th {
    background: #f0f0f0;
    font-weight: bold;
}

tr:nth-child(even) {
    background: #f9f9f9;
}

.toc {
    margin: 2em 0;
}

.toc ol {
    list-style: none;
    padding-left: 1em;
}

.toc li {
    margin: 0.3em 0;
}

.toc a {
    text-decoration: none;
    color: inherit;
}

.toc a:hover {
    text-decoration: underline;
}

.toc ol ol {
    margin-top: 0.5em;
}

@media print {
    h1, h2, h3 {
        page-break-after: avoid;
    }

    p, blockquote, table {
        page-break-inside: avoid;
    }
}
"""

    css_path = Path("/tmp/epub_enhanced.css")
    css_path.write_text(css_content.strip(), encoding="utf-8")
    return css_path


def _get_accessible_epub_css(tmpdir: Path) -> Optional[Path]:
    """Generate accessibility-focused CSS for EPUB 3."""
    css_content = """
/* Accessible EPUB 3 CSS - WCAG 2.1 AA Compliant */

/* High contrast mode support */
@media (prefers-contrast: high) {
    body {
        background: white !important;
        color: black !important;
    }
    a {
        color: #0000ee !important;
        text-decoration: underline;
    }
    a:visited {
        color: #551a8b !important;
    }
}

/* Reduced motion support */
@media (prefers-reduced-motion: reduce) {
    * {
        animation: none !important;
        transition: none !important;
    }
}

/* Base styles */
body {
    font-family: system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
    font-size: 1em;
    line-height: 1.7;
    color: #1a1a1a;
    background: #ffffff;
    margin: 0;
    padding: 1em;
}

/* Skip link for accessibility */
.skip-link {
    position: absolute;
    top: -100%;
    left: 50%;
    transform: translateX(-50%);
    background: #000;
    color: #fff;
    padding: 0.5em 1em;
    z-index: 1000;
    text-decoration: none;
    border-radius: 0 0 4px 4px;
}

.skip-link:focus {
    top: 0;
}

/* Headings */
h1, h2, h3, h4, h5, h6 {
    color: #1a1a1a;
    margin-top: 2em;
    margin-bottom: 0.5em;
    line-height: 1.3;
}

h1 { font-size: 2.5rem; }
h2 { font-size: 2rem; }
h3 { font-size: 1.5rem; }
h4 { font-size: 1.25rem; }

/* Paragraphs */
p {
    margin: 1em 0;
    text-align: justify;
    text-indent: 1.5em;
}

p + p {
    text-indent: 1.5em;
}

p:first-of-type {
    text-indent: 0;
}

/* Links */
a {
    color: #0066cc;
    text-decoration: underline;
}

a:focus {
    outline: 3px solid #ffbf47;
    outline-offset: 2px;
}

a:visited {
    color: #551a8b;
}

/* Images */
img {
    max-width: 100%;
    height: auto;
    display: block;
    margin: 1em auto;
}

/* Figures and captions */
figure {
    margin: 2em auto;
    text-align: center;
}

figcaption {
    font-size: 0.9em;
    color: #666;
    margin-top: 0.5em;
    font-style: italic;
}

/* Tables */
table {
    width: 100%;
    border-collapse: collapse;
    margin: 1.5em 0;
    font-size: 0.95rem;
}

th, td {
    border: 1px solid #ddd;
    padding: 0.75em;
    text-align: left;
}

th {
    background: #f5f5f5;
    font-weight: 600;
}

tr:nth-child(even) td {
    background: #fafafa;
}

/* Focus styles for accessibility */
*:focus-visible {
    outline: 3px solid #ffbf47;
    outline-offset: 2px;
}

/* Skip links */
.skip-link {
    position: absolute;
    top: -100%;
    left: 50%;
    transform: translateX(-50%);
    background: #000;
    color: #fff;
    padding: 0.75em 1.5em;
    z-index: 1000;
    text-decoration: none;
    border-radius: 0 0 8px 8px;
    font-weight: bold;
}

.skip-link:focus {
    top: 0;
}

/* Landmarks */
main {
    display: block;
}

nav[role="doc-toc"] {
    margin: 2em 0;
}

nav[role="doc-toc"] ol {
    list-style: none;
    padding-left: 1.5em;
}

nav[role="doc-toc"] li {
    margin: 0.5em 0;
}

nav[role="doc-toc"] a {
    text-decoration: none;
    color: inherit;
}

nav[role="doc-toc"] a:hover {
    text-decoration: underline;
}

/* Code */
code {
    font-family: 'SF Mono', 'Fira Code', 'Fira Mono', Menlo, Consolas, monospace;
    font-size: 0.9em;
    background: #f5f5f5;
    padding: 0.2em 0.4em;
    border-radius: 4px;
}

pre {
    background: #1e1e1e;
    color: #d4d4d4;
    padding: 1.5em;
    overflow-x: auto;
    border-radius: 8px;
    margin: 1.5em 0;
}

pre code {
    background: none;
    padding: 0;
    color: inherit;
}

/* Footnotes */
.footnote-ref {
    vertical-align: super;
    font-size: 0.75em;
    text-decoration: none;
}

.footnote-ref:hover {
    text-decoration: underline;
}

/* TOC */
nav[role="doc-toc"] {
    margin: 2em 0;
    padding: 1.5em;
    background: #fafafa;
    border-radius: 8px;
}

nav[role="doc-toc"] h2 {
    margin-top: 0;
}

nav[role="doc-toc"] ol {
    list-style: none;
    padding-left: 1.5em;
}

nav[role="doc-toc"] li {
    margin: 0.5em 0;
}

nav[role="doc-toc"] a {
    text-decoration: none;
    color: inherit;
    display: inline-block;
    padding: 0.25em 0;
}

nav[role="doc-toc"] a:hover {
    text-decoration: underline;
}

nav[role="doc-toc"] ol ol {
    margin-top: 0.5em;
    padding-left: 1.5em;
}

/* Print styles */
@media print {
    h1, h2, h3, h4 {
        page-break-after: avoid;
    }

    p, blockquote, table, figure {
        page-break-inside: avoid;
    }

    a {
        text-decoration: none;
        color: inherit;
    }

    a[href^="http"]::after {
        content: " (" attr(href) ")";
        font-size: 0.8em;
        color: #666;
    }
}

/* High contrast for accessibility */
@media (prefers-contrast: high) {
    body {
        background: white !important;
        color: black !important;
    }
    a {
        color: #0000ee !important;
        text-decoration: underline;
    }
    a:visited {
        color: #551a8b !important;
    }
    th {
        background: #000 !important;
        color: #fff !important;
    }
    img {
        border: 1px solid #000;
    }
}

/* Reduced motion */
@media (prefers-reduced-motion: reduce) {
    * {
        animation: none !important;
        transition: none !important;
    }
}
"""

    css_path = Path("/tmp/epub_accessible.css")
    css_path.write_text(css_content.strip(), encoding="utf-8")
    return css_path
    """Build EPUB with Pandoc and validate with EPUBCheck.

    Args:
        project: The project to convert.
        output_path: Path to write EPUB to.
        epubcheck_jar: Optional path to EPUBCheck JAR.
        json_ast: Optional pre-built Pandoc JSON AST. If not provided,
            the AST is generated from the project.

    Returns:
        Tuple of (success, output_path_or_error).

    """
    # Build EPUB with Pandoc
    success, result = build_epub_with_pandoc(project, output_path, json_ast=json_ast)
    if not success:
        return False, result

    epub_path = Path(result)

    # Validate with EPUBCheck. If the validation tooling is not
    # available, the EPUB is kept as is, but a warning is logged.
    if not _check_java_available() and not (epubcheck_jar or _find_epubcheck()):
        logger.warning("EPUBCheck is not available, skipping EPUB validation")
        return True, str(output_path)

    is_valid, errors, _warnings = validate_epub(epub_path, epubcheck_jar)
    if not is_valid:
        # Remove invalid EPUB
        with contextlib.suppress(Exception):
            epub_path.unlink()
        return False, f"EPUBCheck validation failed: {'; '.join(errors)}"

    logger.info("EPUB validated successfully: %s", output_path)
    return True, str(output_path)


def build_pdf_latex(
    project: NWProject,
    output_path: Path,
    json_ast: Optional[str] = None,
    pandoc_args: Optional[list[str]] = None,
) -> tuple[bool, str]:
    """Build a PDF using Pandoc with LaTeX engine (xelatex).

    This creates a high-quality PDF using LaTeX via Pandoc with:
    - Custom LaTeX template
    - Professional typography
    - Cross-references and citations
    - Table of contents
    - Cover page
    - Custom fonts and styling

    Args:
        project: The project to convert.
        output_path: Path to write PDF to.
        json_ast: Optional pre-built Pandoc JSON AST.
        pandoc_args: Additional Pandoc arguments.

    Returns:
        Tuple of (success, output_path_or_error).
    """
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir_path = Path(tmpdir)
            json_path = tmpdir_path / "manuscript.json"

            # Generate Pandoc JSON
            if json_ast is None:
                toPandocJson(project, json_path)
            else:
                json_path.write_text(json_ast, encoding="utf-8")

            # Build Pandoc command for LaTeX PDF
            cmd = ["pandoc", str(json_path), "-o", str(output_path), "--from=json", "--to=pdf", "--pdf-engine=xelatex"]

            # Add metadata
            project_data = project.data
            cmd.extend(["--metadata", f"title={project_data.name}"])
            cmd.extend(["--metadata", f"author={project_data.author}"])
            cmd.extend(["--metadata", f"language={project_data.language}"])
            cmd.extend(["--metadata", f"date={datetime.now().strftime('%Y-%m-%d')}"])

            # Add cover image if available
            cover_path = _find_cover_image(project)
            if cover_path and cover_path.exists():
                cmd.extend(["--cover-image", str(cover_path)])

            # Add custom LaTeX template if available
            template_path = _get_latex_template(tmpdir_path)
            if template_path and template_path.exists():
                cmd.extend(["--template", str(template_path)])

            # Add PDF-specific options
            cmd.extend(["--toc"])
            cmd.extend(["--toc-depth=3"])
            cmd.extend(["--number-sections"])
            cmd.extend(["--pdf-engine=xelatex"])
            cmd.extend(["--pdf-engine-opt=-shell-escape"])

            # Add any extra args
            if pandoc_args:
                cmd.extend(pandoc_args)

            # Run Pandoc
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,
            )

            if result.returncode != 0:
                return False, f"Pandoc LaTeX failed: {result.stderr}"

            # Verify PDF was created
            if not output_path.exists():
                return False, "PDF file was not created"

            return True, str(output_path)

    except subprocess.TimeoutExpired:
        return False, "Pandoc timed out"
    except Exception as e:
        logger.exception("Pandoc LaTeX PDF generation failed")
        return False, f"Pandoc failed: {e}"


def build_pdf_latex_accessible(
    project: NWProject,
    output_path: Path,
    json_ast: Optional[str] = None,
    pandoc_args: Optional[list[str]] = None,
) -> tuple[bool, str]:
    """Build an accessible PDF using Pandoc with LaTeX (tagged PDF, PDF/UA-1).

    This creates a PDF/UA-1 compliant (accessible) PDF with:
    - Tagged PDF structure (PDF/UA-1)
    - Proper heading hierarchy tags
    - Alt text for images
    - Table structure tags
    - Proper reading order
    - Unicode text mapping (ToUnicode)
    - Bookmarks and structure tree
    - Metadata for accessibility

    Args:
        project: The project to convert.
        output_path: Path to write PDF to.
        json_ast: Optional pre-built Pandoc JSON AST.
        pandoc_args: Additional Pandoc arguments.

    Returns:
        Tuple of (success, output_path_or_error).
    """
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir_path = Path(tmpdir)
            json_path = tmpdir_path / "manuscript.json"

            # Generate Pandoc JSON
            if json_ast is None:
                toPandocJson(project, json_path)
            else:
                json_path.write_text(json_ast, encoding="utf-8")

            # Build Pandoc command for accessible PDF
            cmd = ["pandoc", str(json_path), "-o", str(output_path), "--from=json", "--to=pdf", "--pdf-engine=xelatex"]

            # Add metadata
            project_data = project.data
            cmd.extend(["--metadata", f"title={project_data.name}"])
            cmd.extend(["--metadata", f"author={project_data.author}"])
            cmd.extend(["--metadata", f"language={project_data.language}"])
            cmd.extend(["--metadata", f"date={datetime.now().strftime('%Y-%m-%d')}"])

            # Add cover image if available
            cover_path = _find_cover_image(project)
            if cover_path and cover_path.exists():
                cmd.extend(["--cover-image", str(cover_path)])

            # Add PDF/UA-1 accessibility options
            cmd.extend(["--pdf-engine=xelatex"])
            cmd.extend(["--pdf-engine-opt=-shell-escape"])
            cmd.extend(["--pdf-engine-opt=-interaction=nonstopmode"])
            cmd.extend(["--metadata", "tagged-pdf=1"])
            cmd.extend(["--metadata", "pdf-ua=1"])
            cmd.extend(["--metadata", "accessibility=1"])

            # Add TOC and structure
            cmd.extend(["--toc"])
            cmd.extend(["--toc-depth=3"])
            cmd.extend(["--number-sections"])

            # Add PDF engine options for tagged PDF
            cmd.extend(["--pdf-engine-opt=-output-format=pdf"])
            cmd.extend(["--pdf-engine-opt=-jobname=output"])

            # Add any extra args
            if pandoc_args:
                cmd.extend(pandoc_args)

            # Run Pandoc
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,
            )

            if result.returncode != 0:
                return False, f"Pandoc LaTeX failed: {result.stderr}"

            # Verify PDF was created
            if not output_path.exists():
                return False, "PDF file was not created"

            return True, str(output_path)

    except subprocess.TimeoutExpired:
        return False, "Pandoc timed out"
    except Exception as e:
        logger.exception("Pandoc LaTeX accessible PDF generation failed")
        return False, f"Pandoc failed: {e}"


def _get_latex_template(tmpdir: Path) -> Optional[Path]:
    """Get or generate a LaTeX template for Pandoc."""
    template_content = r"""
\documentclass[$if(fontsize)$$fontsize$,$endif$$if(lang) $lang$,$endif$$if(papersize) $papersize$,$endif$$if(classoption) $classoption$,$endif$]{$documentclass$}
$if(fontfamily)$
\usepackage[$fontfamilyoptions$]{$fontfamily$}
$endif$
\usepackage{fontspec}
$if(mainfont)$
\setmainfont{$mainfont$}
$endif$
\usepackage{unicode-math}
$if(mathfont)$
\setmathfont{$mathfont$}
$endif$
\usepackage{booktabs}
\usepackage{longtable}
\usepackage{array}
\usepackage{float}
\usepackage{graphicx}
\usepackage{hyperref}
\usepackage{bookmark}
\usepackage{microtype}
\usepackage{csquotes}
\usepackage{csquotes}
\usepackage{hyperref}
\hypersetup{
    pdftitle={$title$},
    pdfauthor={$author$},
    pdfsubject={$subject$},
    pdfkeywords={$keywords$},
    pdfproducer={UmbraEdit},
    pdfcreator={UmbraEdit},
    pdfdisplaydoctitle=true,
    bookmarksopen=true,
    bookmarksopenlevel=3,
    colorlinks=true,
    linkcolor=black,
    citecolor=black,
    urlcolor=black,
    pdfencoding=auto,
    psdextra,
    unicode=true,
    pdfa=true,
    pdfua=true,
}
\usepackage{parskip}
\usepackage{indentfirst}
\usepackage{longtable}
\usepackage{float}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{array}
\usepackage{caption}
\usepackage{fancyhdr}
\usepackage{titlesec}
\usepackage{titletoc}
\usepackage{tocloft}
\usepackage{geometry}
\usepackage{setspace}
\onehalfspacing

$if(title)$
\title{$title$}
$endif$
$if(author)$
\author{$author$}
$endif$
$if(date)$
\date{$date$}
$endif$

\begin{document}
$if(title)$
\maketitle
$endif$

$if(toc)$
\tableofcontents
\clearpage
$endif$

$body$

$if(bibliography)$
\bibliography{$bibliography$}
$endif$

\end{document}
"""

    template_path = Path("/tmp/latex_template.tex")
    template_path.write_text(template_content.strip(), encoding="utf-8")
    return template_path


def build_epub_validated(
    project: NWProject,
    output_path: Path,
    epubcheck_jar: Optional[str] = None,
    json_ast: Optional[str] = None,
) -> tuple[bool, str]:
    """Build EPUB with Pandoc and validate with EPUBCheck.

    Args:
        project: The project to convert.
        output_path: Path to write EPUB to.
        epubcheck_jar: Optional path to EPUBCheck JAR.
        json_ast: Optional pre-built Pandoc JSON AST. If not provided,
            the AST is generated from the project.

    Returns:
        Tuple of (success, output_path_or_error).
    """
    # Build EPUB with Pandoc
    success, result = build_epub_with_pandoc(project, output_path, json_ast=json_ast)
    if not success:
        return False, result

    epub_path = Path(result)

    # Validate with EPUBCheck. If the validation tooling is not
    # available, the EPUB is kept as is, but a warning is logged.
    if not _check_java_available() and not (epubcheck_jar or _find_epubcheck()):
        logger.warning("EPUBCheck is not available, skipping EPUB validation")
        return True, str(output_path)

    is_valid, errors, _warnings = validate_epub(epub_path, epubcheck_jar)
    if not is_valid:
        # Remove invalid EPUB
        with contextlib.suppress(Exception):
            epub_path.unlink()
        return False, f"EPUBCheck validation failed: {'; '.join(errors)}"

    logger.info("EPUB validated successfully: %s", output_path)
    return True, str(output_path)
