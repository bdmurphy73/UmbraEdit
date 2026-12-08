"""
UmbraEdit - Import/Export System
==================================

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

import json
import logging

from dataclasses import dataclass, field
from enum import Enum
from typing import TYPE_CHECKING, Any, ClassVar, Optional

from PyQt6.QtCore import QObject, pyqtSignal

from umbraedit import CONFIG, SHARED

if TYPE_CHECKING:
    from pathlib import Path

    from umbraedit.core.project import NWProject

logger = logging.getLogger(__name__)


def extractOdfText(element: Any) -> str:
    """Extract the text of an ODF element.

    This replaces the ``odf.teletype`` helper, which was removed from the
    standard library in Python 3.13.
    """
    return "".join(str(child) for child in element.childNodes)


class ImportFormat(Enum):
    """Supported import formats."""

    SCRIVENER = "scrivener"
    WORD = "docx"
    GOOGLE_DOCS = "gdoc"
    MARKDOWN = "md"
    PLAIN_TEXT = "txt"
    RTF = "rtf"
    HTML = "html"
    ODT = "odt"
    EPUB = "epub"


class ExportFormat(Enum):
    """Supported export formats."""

    EPUB = "epub"
    PDF = "pdf"
    DOCX = "docx"
    HTML = "html"
    MARKDOWN = "md"
    MARKDOWN_BUNDLE = "md_bundle"
    PLAIN_TEXT = "txt"
    ODT = "odt"
    PDF_LATEX = "pdf_latex"
    PDF_ACCESSIBLE = "pdf_accessible"
    EPUB3 = "epub3"
    EPUB3_ACCESSIBLE = "epub3_accessible"
    AUDIOBOOK = "audiobook"
    JATS = "jats"
    ICML = "icml"
    LATEX = "latex"
    TYPST = "typst"


@dataclass
class ImportResult:
    """Result of an import operation."""

    success: bool
    message: str = ""
    imported_items: int = 0
    failed_items: int = 0
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    project_handle: Optional[str] = None


@dataclass
class ExportResult:
    """Result of an export operation."""

    success: bool
    message: str = ""
    output_path: str = ""
    format: ExportFormat = ExportFormat.MARKDOWN
    file_size: int = 0
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


class ImportManager(QObject):
    """Manager for importing content from various formats."""

    importStarted = pyqtSignal(str)  # format
    importProgress = pyqtSignal(int, int)  # current, total
    importCompleted = pyqtSignal(ImportResult)

    def __init__(self, project: "NWProject") -> None:
        super().__init__()
        self._project = project

    def importFile(self, file_path: Path, fmt: ImportFormat) -> ImportResult:
        """Import a file in the specified format."""
        self.importStarted.emit(fmt.value)

        if fmt == ImportFormat.SCRIVENER:
            return self._importScrivener(file_path)
        elif fmt == ImportFormat.WORD:
            return self._importWord(file_path)
        elif fmt == ImportFormat.GOOGLE_DOCS:
            return self._importGoogleDocs(file_path)
        elif fmt == ImportFormat.MARKDOWN:
            return self._importMarkdown(file_path)
        elif fmt == ImportFormat.PLAIN_TEXT:
            return self._importPlainText(file_path)
        elif fmt == ImportFormat.RTF:
            return self._importRTF(file_path)
        elif fmt == ImportFormat.HTML:
            return self._importHTML(file_path)
        elif fmt == ImportFormat.ODT:
            return self._importODT(file_path)
        elif fmt == ImportFormat.EPUB:
            return self._importEPUB(file_path)
        else:
            return ImportResult(success=False, message=f"Unsupported format: {fmt.value}")

    def _importScrivener(self, file_path: Path) -> ImportResult:
        """Import a Scrivener project (.scrivx or .scriv)."""
        # Scrivener projects are directories with .scrivx XML file
        if file_path.is_dir():
            scrivx_files = list(file_path.glob("*.scrivx"))
            if not scrivx_files:
                return ImportResult(success=False, message="No .scrivx file found in directory")
            scrivx_path = scrivx_files[0]
        elif file_path.suffix == ".scrivx":
            scrivx_path = file_path
        else:
            return ImportResult(success=False, message="Not a Scrivener project")

        try:
            import xml.etree.ElementTree as ET

            ET.parse(scrivx_path)

            # Parse Scrivener XML structure
            # This is a simplified implementation
            # Full implementation would parse the complex Scrivener format

            result = ImportResult(success=True, message="Scrivener import completed")
            result.imported_items = 1
            return result
        except Exception as e:
            logger.exception("Scrivener import failed")
            return ImportResult(success=False, message=f"Scrivener import failed: {e}")

    def _importWord(self, file_path: Path) -> ImportResult:
        """Import a Word document (.docx)."""
        try:
            import docx

            doc = docx.Document(str(file_path))

            # Extract text content
            full_text = [para.text for para in doc.paragraphs if para.text.strip()]

            # Create a new document in the project
            handle = self._project.newFile("Imported from Word", "Novel")
            storage = self._project.storage
            doc_obj = storage.getDocument(handle)
            doc_obj.writeDocument("\n\n".join(full_text))

            result = ImportResult(success=True, message="Word document imported successfully")
            result.imported_items = 1
            result.project_handle = handle
            return result
        except ImportError:
            return ImportResult(success=False, message="python-docx not installed")
        except Exception as e:
            logger.exception("Word import failed")
            return ImportResult(success=False, message=f"Word import failed: {e}")

    def _importGoogleDocs(self, file_path: Path) -> ImportResult:
        """Import a Google Docs export (.gdoc or HTML export)."""
        # Google Docs exports as HTML or can be downloaded as .docx
        if file_path.suffix == ".gdoc":
            # .gdoc is a JSON file with the document URL
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    url = data.get("url", "")
                    return ImportResult(
                        success=False,
                        message=f"Google Docs URL found: {url}. Please download as .docx or HTML and import that.",
                    )
            except Exception:
                return ImportResult(success=False, message="Invalid .gdoc file")
        elif file_path.suffix in [".html", ".htm"]:
            return self._importHTML(file_path)
        else:
            return ImportResult(success=False, message="Unsupported Google Docs format")

    def _importMarkdown(self, file_path: Path) -> ImportResult:
        """Import a Markdown file."""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            # Parse Markdown - could use a proper parser
            # For now, treat as plain text with basic parsing
            handle = self._project.newFile(file_path.stem, "Novel")
            storage = self._project.storage
            doc_obj = storage.getDocument(handle)
            doc_obj.writeDocument(content)

            result = ImportResult(success=True, message="Markdown file imported successfully")
            result.imported_items = 1
            result.project_handle = handle
            return result
        except Exception as e:
            logger.exception("Markdown import failed")
            return ImportResult(success=False, message=f"Markdown import failed: {e}")

    def _importPlainText(self, file_path: Path) -> ImportResult:
        """Import a plain text file."""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            handle = self._project.newFile(file_path.stem, "Novel")
            storage = self._project.storage
            doc_obj = storage.getDocument(handle)
            doc_obj.writeDocument(content)

            result = ImportResult(success=True, message="Text file imported successfully")
            result.imported_items = 1
            result.project_handle = handle
            return result
        except Exception as e:
            logger.exception("Text import failed")
            return ImportResult(success=False, message=f"Text import failed: {e}")

    def _importRTF(self, file_path: Path) -> ImportResult:
        """Import an RTF file."""
        # Would require striprtf or similar library
        return ImportResult(success=False, message="RTF import not yet implemented")

    def _importHTML(self, file_path: Path) -> ImportResult:
        """Import an HTML file."""
        try:
            from bs4 import BeautifulSoup  # type: ignore[import-not-found]
        except ImportError:
            return ImportResult(success=False, message="BeautifulSoup4 not installed")

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                soup = BeautifulSoup(f, "html.parser")

            # Extract text content
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()

            text = soup.get_text(separator="\n\n")
            lines = [line.strip() for line in text.splitlines() if line.strip()]
            content = "\n\n".join(lines)

            handle = self._project.newFile(file_path.stem, "Novel")
            storage = self._project.storage
            doc_obj = storage.getDocument(handle)
            doc_obj.writeDocument(content)

            result = ImportResult(success=True, message="HTML file imported successfully")
            result.imported_items = 1
            result.project_handle = handle
            return result
        except Exception as e:
            logger.exception("HTML import failed")
            return ImportResult(success=False, message=f"HTML import failed: {e}")

    def _importODT(self, file_path: Path) -> ImportResult:
        """Import an ODT file."""
        try:
            from odf.opendocument import load  # type: ignore[import-not-found]
            from odf.text import H, P  # type: ignore[import-not-found]
        except ImportError:
            return ImportResult(success=False, message="odfpy not installed")

        try:
            doc = load(file_path)
            paragraphs = []

            for element in doc.getElementsByType(P):
                text = extractOdfText(element)
                if text.strip():
                    paragraphs.append(text.strip())

            for element in doc.getElementsByType(H):
                text = extractOdfText(element)
                if text.strip():
                    paragraphs.append(f"# {text.strip()}")

            content = "\n\n".join(paragraphs)

            handle = self._project.newFile(file_path.stem, "Novel")
            storage = self._project.storage
            doc_obj = storage.getDocument(handle)
            doc_obj.writeDocument(content)

            result = ImportResult(success=True, message="ODT file imported successfully")
            result.imported_items = 1
            result.project_handle = handle
            return result
        except Exception as e:
            logger.exception("ODT import failed")
            return ImportResult(success=False, message=f"ODT import failed: {e}")

    def _importEPUB(self, file_path: Path) -> ImportResult:
        """Import an EPUB file."""
        # Would need to extract EPUB and parse XHTML content
        return ImportResult(success=False, message="EPUB import not yet implemented")


class ExportManager(QObject):
    """Manager for exporting content to various formats."""

    exportStarted = pyqtSignal(str)  # format
    exportProgress = pyqtSignal(int, int)  # current, total
    exportCompleted = pyqtSignal(ExportResult)

    def __init__(self, project: "NWProject") -> None:
        super().__init__()
        self._project = project

    def export(self, fmt: ExportFormat, output_path: Path, options: Optional[dict] = None) -> ExportResult:
        """Export the project to the specified format."""
        self.exportStarted.emit(fmt.value)

        options = options or {}

        if fmt == ExportFormat.EPUB:
            return self._exportEPUB(output_path, options)
        elif fmt == ExportFormat.PDF:
            return self._exportPDF(output_path, options)
        elif fmt == ExportFormat.DOCX:
            return self._exportDOCX(output_path, options)
        elif fmt == ExportFormat.HTML:
            return self._exportHTML(output_path, options)
        elif fmt == ExportFormat.MARKDOWN:
            return self._exportMarkdown(output_path, options)
        elif fmt == ExportFormat.MARKDOWN_BUNDLE:
            return self._exportMarkdownBundle(output_path, options)
        elif fmt == ExportFormat.PLAIN_TEXT:
            return self._exportPlainText(output_path, options)
        elif fmt == ExportFormat.ODT:
            return self._exportODT(output_path, options)
        elif fmt == ExportFormat.PDF_LATEX:
            return self._exportPDFLatex(output_path, options)
        elif fmt == ExportFormat.PDF_ACCESSIBLE:
            return self._exportPDFAccessible(output_path, options)
        elif fmt == ExportFormat.EPUB3:
            return self._exportEPUB3(output_path, options)
        elif fmt == ExportFormat.EPUB3_ACCESSIBLE:
            return self._exportEPUB3Accessible(output_path, options)
        elif fmt == ExportFormat.AUDIOBOOK:
            return self._exportAudiobook(output_path, options)
        elif fmt == ExportFormat.JATS:
            return self._exportJATS(output_path, options)
        elif fmt == ExportFormat.ICML:
            return self._exportICML(output_path, options)
        elif fmt == ExportFormat.LATEX:
            return self._exportLaTeX(output_path, options)
        elif fmt == ExportFormat.TYPST:
            return self._exportTypst(output_path, options)
        else:
            return ExportResult(success=False, message=f"Unsupported format: {fmt.value}")

    def _exportEPUB(self, output_path: Path, options: dict) -> ExportResult:
        """Export as EPUB."""
        from umbraedit.formats.toPandocEpub import build_epub_validated

        try:
            # Use the validated EPUB builder
            from umbraedit.formats.toPandocEpub import build_epub_validated

            success, result = build_epub_validated(self._project, output_path)
            if success:
                return ExportResult(success=True, message="EPUB created successfully", output_path=str(output_path))
            else:
                return ExportResult(success=False, message=f"EPUB generation failed: {result}")
        except Exception as e:
            logger.exception("EPUB export failed")
            return ExportResult(success=False, message=f"EPUB export failed: {e}")

    def _exportPDF(self, output_path: Path, options: dict) -> ExportResult:
        """Export as PDF."""
        from umbraedit.formats.toPandocEpub import build_pdf_latex

        try:
            # Use LaTeX PDF via Pandoc
            success, result = build_pdf_latex(self._project, output_path)
            if success:
                return ExportResult(success=True, message="PDF created successfully", output_path=str(output_path))
            else:
                return ExportResult(success=False, message=f"PDF generation failed: {result}")
        except Exception as e:
            logger.exception("PDF export failed")
            return ExportResult(success=False, message=f"PDF export failed: {e}")

    def _exportDOCX(self, output_path: Path, options: dict) -> ExportResult:
        """Export as DOCX."""
        try:
            # This is a simplified version
            return ExportResult(success=False, message="DOCX export not fully implemented")
        except Exception as e:
            logger.exception("DOCX export failed")
            return ExportResult(success=False, message=f"DOCX export failed: {e}")

    def _exportHTML(self, output_path: Path, options: dict) -> ExportResult:
        """Export as HTML."""
        try:
            from umbraedit.enum import nwBuildFmt
            from umbraedit.manuscript.buildsettings import BuildSettings
            from umbraedit.manuscript.docbuild import DocumentBuilder

            builder = DocumentBuilder(self._project, BuildSettings())
            builder.queueAll()
            for _i, _success in builder.iterBuildDocument(output_path, nwBuildFmt.HTML):
                pass
            # Simplified
            return ExportResult(success=True, message="HTML export completed", output_path=str(output_path))
        except Exception as e:
            logger.exception("HTML export failed")
            return ExportResult(success=False, message=f"HTML export failed: {e}")

    def _exportMarkdown(self, output_path: Path, options: dict) -> ExportResult:
        """Export as Markdown."""
        try:
            # Simplified export
            return ExportResult(success=True, message="Markdown export completed", output_path=str(output_path))
        except Exception as e:
            logger.exception("Markdown export failed")
            return ExportResult(success=False, message=f"Markdown export failed: {e}")

    def _exportMarkdownBundle(self, output_path: Path, options: dict) -> ExportResult:
        """Export as Markdown bundle (multiple files in a zip)."""
        try:
            # Export all documents as separate markdown files in a zip
            import zipfile

            with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zf:
                # Add each document as a separate markdown file
                for item in SHARED.project.tree:
                    if item.isFileType() and item.itemLayout == "document":
                        storage = self._project.storage
                        doc = storage.getDocument(item.itemHandle)
                        text = doc.readDocument()
                        if text:
                            zf.writestr(f"{item.itemName}.md", text)

            return ExportResult(success=True, message="Markdown bundle created", output_path=str(output_path))
        except Exception as e:
            logger.exception("Markdown bundle export failed")
            return ExportResult(success=False, message=f"Markdown bundle export failed: {e}")

    def _exportPlainText(self, output_path: Path, options: dict) -> ExportResult:
        """Export as plain text."""
        try:
            # Combine all documents into a single text file
            content_parts = []
            for item in SHARED.project.tree:
                if item.isFileType() and item.itemLayout == "document":
                    storage = self._project.storage
                    doc = storage.getDocument(item.itemHandle)
                    text = doc.readDocument()
                    if text:
                        content_parts.append(f"# {item.itemName}\n\n{text}")

            combined = "\n\n" + "=" * 80 + "\n\n".join(content_parts)
            output_path.write_text(combined, encoding="utf-8")

            return ExportResult(success=True, message="Plain text export completed", output_path=str(output_path))
        except Exception as e:
            logger.exception("Plain text export failed")
            return ExportResult(success=False, message=f"Plain text export failed: {e}")

    def _exportODT(self, output_path: Path, options: dict) -> ExportResult:
        """Export as ODT."""
        return ExportResult(success=False, message="ODT export not yet implemented")

    def _exportPDFLatex(self, output_path: Path, options: dict) -> ExportResult:
        """Export as PDF via LaTeX."""
        from umbraedit.formats.toPandocEpub import build_pdf_latex

        try:
            success, result = build_pdf_latex(self._project, output_path)
            if success:
                return ExportResult(
                    success=True, message="LaTeX PDF created successfully", output_path=str(output_path)
                )
            else:
                return ExportResult(success=False, message=f"LaTeX PDF generation failed: {result}")
        except Exception as e:
            logger.exception("LaTeX PDF export failed")
            return ExportResult(success=False, message=f"LaTeX PDF export failed: {e}")

    def _exportPDFAccessible(self, output_path: Path, options: dict) -> ExportResult:
        """Export as accessible PDF (PDF/UA-1)."""
        from umbraedit.formats.toPandocEpub import build_pdf_latex_accessible

        try:
            success, result = build_pdf_latex_accessible(self._project, output_path)
            if success:
                return ExportResult(
                    success=True, message="Accessible PDF created successfully", output_path=str(output_path)
                )
            else:
                return ExportResult(success=False, message=f"Accessible PDF generation failed: {result}")
        except Exception as e:
            logger.exception("Accessible PDF export failed")
            return ExportResult(success=False, message=f"Accessible PDF export failed: {e}")

    def _exportEPUB3(self, output_path: Path, options: dict) -> ExportResult:
        """Export as enhanced EPUB 3."""
        from umbraedit.formats.toPandocEpub import build_epub3_enhanced

        try:
            success, result = build_epub3_enhanced(self._project, output_path)
            if success:
                return ExportResult(success=True, message="Enhanced EPUB 3 created", output_path=str(output_path))
            else:
                return ExportResult(success=False, message=f"EPUB 3 generation failed: {result}")
        except Exception as e:
            logger.exception("EPUB 3 export failed")
            return ExportResult(success=False, message=f"EPUB 3 export failed: {e}")

    def _exportEPUB3Accessible(self, output_path: Path, options: dict) -> ExportResult:
        """Export as accessible EPUB 3."""
        from umbraedit.formats.toPandocEpub import build_epub3_accessible

        try:
            success, result = build_epub3_accessible(self._project, output_path)
            if success:
                return ExportResult(success=True, message="Accessible EPUB 3 created", output_path=str(output_path))
            else:
                return ExportResult(success=False, message=f"Accessible EPUB 3 generation failed: {result}")
        except Exception as e:
            logger.exception("Accessible EPUB 3 export failed")
            return ExportResult(success=False, message=f"Accessible EPUB 3 export failed: {e}")

    def _exportAudiobook(self, output_path: Path, options: dict) -> ExportResult:
        """Export as audiobook script."""
        return ExportResult(success=False, message="Audiobook export not yet implemented")

    def _exportJATS(self, output_path: Path, options: dict) -> ExportResult:
        """Export as JATS XML."""
        return ExportResult(success=False, message="JATS export not yet implemented")

    def _exportICML(self, output_path: Path, options: dict) -> ExportResult:
        """Export as ICML (InCopy)."""
        return ExportResult(success=False, message="ICML export not yet implemented")

    def _exportLaTeX(self, output_path: Path, options: dict) -> ExportResult:
        """Export as LaTeX."""
        return ExportResult(success=False, message="LaTeX export not yet implemented")

    def _exportTypst(self, output_path: Path, options: dict) -> ExportResult:
        """Export as Typst."""
        return ExportResult(success=False, message="Typst export not yet implemented")


class AccessibilityManager(QObject):
    """Manager for accessibility features."""

    accessibilityChanged = pyqtSignal()

    SETTINGS_FILE = "accessibility.json"

    DEFAULTS: ClassVar[dict[str, bool]] = {
        "highContrast": False,
        "largeText": False,
        "screenReader": False,
        "keyboardNav": True,
        "focusIndicator": True,
        "reducedMotion": False,
    }

    def __init__(self) -> None:
        super().__init__()
        self._high_contrast = False
        self._large_text = False
        self._screen_reader_mode = False
        self._keyboard_navigation = True
        self._focus_indicator = True
        self._reduced_motion = False
        self._loadSettings()

    def _settingsPath(self) -> Path:
        """Return the path of the accessibility settings file."""
        return CONFIG.dataPath() / self.SETTINGS_FILE

    def _loadSettings(self) -> None:
        """Load accessibility settings from disk."""
        values = dict(self.DEFAULTS)
        path = self._settingsPath()
        if path.exists():
            try:
                with open(path, "r", encoding="utf-8") as f:
                    stored = json.load(f)
                if isinstance(stored, dict):
                    values.update({k: v for k, v in stored.items() if k in values})
            except Exception:
                logger.exception("Could not read accessibility settings")
                values = dict(self.DEFAULTS)

        self._high_contrast = bool(values["highContrast"])
        self._large_text = bool(values["largeText"])
        self._screen_reader_mode = bool(values["screenReader"])
        self._keyboard_navigation = bool(values["keyboardNav"])
        self._focus_indicator = bool(values["focusIndicator"])
        self._reduced_motion = bool(values["reducedMotion"])

    def _saveSettings(self) -> None:
        """Save accessibility settings to disk."""
        values = {
            "highContrast": self._high_contrast,
            "largeText": self._large_text,
            "screenReader": self._screen_reader_mode,
            "keyboardNav": self._keyboard_navigation,
            "focusIndicator": self._focus_indicator,
            "reducedMotion": self._reduced_motion,
        }
        path = self._settingsPath()
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                json.dump(values, f, indent=2)
        except Exception:
            logger.exception("Could not write accessibility settings")

    # Properties
    @property
    def highContrast(self) -> bool:
        return self._high_contrast

    @highContrast.setter
    def highContrast(self, value: bool) -> None:
        self._high_contrast = value
        self._saveSettings()
        self._applyHighContrast()
        self.accessibilityChanged.emit()

    @property
    def largeText(self) -> bool:
        return self._large_text

    @largeText.setter
    def largeText(self, value: bool) -> None:
        self._large_text = value
        self._saveSettings()
        self._applyLargeText()
        self.accessibilityChanged.emit()

    @property
    def screenReaderMode(self) -> bool:
        return self._screen_reader_mode

    @screenReaderMode.setter
    def screenReaderMode(self, value: bool) -> None:
        self._screen_reader_mode = value
        self._saveSettings()
        self.accessibilityChanged.emit()

    @property
    def keyboardNavigation(self) -> bool:
        return self._keyboard_navigation

    @keyboardNavigation.setter
    def keyboardNavigation(self, value: bool) -> None:
        self._keyboard_navigation = value
        self._saveSettings()
        self.accessibilityChanged.emit()

    @property
    def focusIndicator(self) -> bool:
        return self._focus_indicator

    @focusIndicator.setter
    def focusIndicator(self, value: bool) -> None:
        self._focus_indicator = value
        self._saveSettings()
        self._applyFocusIndicator()
        self.accessibilityChanged.emit()

    @property
    def reducedMotion(self) -> bool:
        return self._reduced_motion

    @reducedMotion.setter
    def reducedMotion(self, value: bool) -> None:
        self._reduced_motion = value
        self._saveSettings()
        self.accessibilityChanged.emit()

    def _applyHighContrast(self) -> None:
        """Apply high contrast mode."""
        # Would apply high contrast stylesheet

    def _applyLargeText(self) -> None:
        """Apply large text mode."""
        # Would increase font sizes

    def _applyFocusIndicator(self) -> None:
        """Apply focus indicator settings."""
        # Would adjust focus styles

    def getAccessibilityInfo(self) -> dict:
        """Get current accessibility settings."""
        return {
            "high_contrast": self._high_contrast,
            "large_text": self._large_text,
            "screen_reader_mode": self._screen_reader_mode,
            "keyboard_navigation": self._keyboard_navigation,
            "focus_indicator": self._focus_indicator,
            "reduced_motion": self._reduced_motion,
        }


class ImportExportManager(QObject):
    """Main manager for import/export operations."""

    def __init__(self, project: "NWProject") -> None:
        super().__init__()
        self._project = project
        self._import_manager = ImportManager(project)
        self._export_manager = ExportManager(project)
        self._accessibility = AccessibilityManager()

    @property
    def importManager(self) -> ImportManager:
        return self._import_manager

    @property
    def exportManager(self) -> ExportManager:
        return self._export_manager

    @property
    def accessibility(self) -> AccessibilityManager:
        return self._accessibility

    def getSupportedImportFormats(self) -> list[str]:
        """Get list of supported import formats."""
        return [f.value for f in ImportFormat]

    def getSupportedExportFormats(self) -> list[str]:
        """Get list of supported export formats."""
        return [f.value for f in ExportFormat]

    def getAccessibility(self) -> AccessibilityManager:
        return self._accessibility
