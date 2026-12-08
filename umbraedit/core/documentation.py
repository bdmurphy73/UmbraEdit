"""
UmbraEdit - Documentation System
=================================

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
import re

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import TYPE_CHECKING, Optional

from PyQt6.QtCore import QObject, QUrl, pyqtSignal
from PyQt6.QtGui import QDesktopServices

if TYPE_CHECKING:
    from umbraedit.core.project import NWProject

logger = logging.getLogger(__name__)


class DocFormat(Enum):
    """Documentation output formats."""

    HTML = "html"
    PDF = "pdf"
    MARKDOWN = "md"
    EPUB = "epub"
    PDF_LATEX = "pdf_latex"


class DocSection(Enum):
    """Documentation sections."""

    GETTING_STARTED = "getting_started"
    USER_GUIDE = "user_guide"
    REFERENCE = "reference"
    TUTORIALS = "tutorials"
    API_REFERENCE = "api_reference"
    PLUGIN_DEV = "plugin_development"
    THEME_DEV = "theme_development"
    CUSTOM_FOLDERS = "custom_folders"
    KEYBOARD_SHORTCUTS = "keyboard_shortcuts"
    FAQ = "faq"
    TROUBLESHOOTING = "troubleshooting"
    RELEASE_NOTES = "release_notes"
    CHANGELOG = "changelog"


@dataclass
class DocPage:
    """A documentation page."""

    id: str
    title: str
    section: DocSection
    content: str = ""
    markdown: str = ""
    order: int = 0
    tags: list[str] = field(default_factory=list)
    version_added: str = ""
    last_updated: str = ""
    author: str = ""
    keywords: list[str] = field(default_factory=list)
    related_pages: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "section": self.section.value,
            "content": self.content,
            "markdown": self.markdown,
            "order": self.order,
            "tags": self.tags,
            "version_added": self.version_added,
            "last_updated": self.last_updated,
            "author": self.author,
            "keywords": self.keywords,
            "related_pages": self.related_pages,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "DocPage":
        return cls(
            id=data["id"],
            title=data["title"],
            section=DocSection(data["section"]),
            content=data.get("content", ""),
            markdown=data.get("markdown", ""),
            order=data.get("order", 0),
            tags=data.get("tags", []),
            version_added=data.get("version_added", ""),
            last_updated=data.get("last_updated", ""),
            author=data.get("author", ""),
            keywords=data.get("keywords", []),
            related_pages=data.get("related_pages", []),
        )


@dataclass
class Tutorial:
    """A tutorial/video guide."""

    id: str
    title: str
    description: str = ""
    video_url: str = ""
    duration_seconds: int = 0
    difficulty: str = "beginner"  # beginner, intermediate, advanced
    category: str = ""
    tags: list[str] = field(default_factory=list)
    thumbnail: str = ""
    script: str = ""  # Script for video recording
    steps: list[dict] = field(default_factory=list)  # Step-by-step instructions

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "video_url": self.video_url,
            "duration_seconds": self.duration_seconds,
            "difficulty": self.difficulty,
            "category": self.category,
            "tags": self.tags,
            "thumbnail": self.thumbnail,
            "script": self.script,
            "steps": self.steps,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Tutorial":
        return cls(
            id=data["id"],
            title=data["title"],
            description=data.get("description", ""),
            video_url=data.get("video_url", ""),
            duration_seconds=data.get("duration_seconds", 0),
            difficulty=data.get("difficulty", "beginner"),
            category=data.get("category", ""),
            tags=data.get("tags", []),
            thumbnail=data.get("thumbnail", ""),
            script=data.get("script", ""),
            steps=data.get("steps", []),
        )


class DocumentationManager(QObject):
    """Manager for documentation."""

    documentationBuilt = pyqtSignal(str, bool, str)  # format, success, output_path
    documentationOpened = pyqtSignal(str)  # page_id

    def __init__(self, project: Optional["NWProject"] = None) -> None:
        super().__init__()
        self._project = project
        self._pages: dict[str, DocPage] = {}
        self._tutorials: dict[str, Tutorial] = {}
        self._built_docs: dict[str, str] = {}  # format -> output_path
        self._loadBuiltinDocs()
        self._loadCustomDocs()

    def _loadBuiltinDocs(self) -> None:
        """Load built-in documentation pages."""
        # Getting Started
        self._addPage(
            DocPage(
                id="getting_started",
                title="Getting Started",
                section=DocSection.GETTING_STARTED,
                order=0,
                markdown="""# Getting Started with UmbraEdit

Welcome to UmbraEdit, the professional novel writing and publishing software.

## Installation

Download the latest version from [umbraedit.com](https://umbraedit.com) and follow the installation instructions for your platform.

## Creating Your First Project

1. Launch UmbraEdit
2. Click "New Project" or press `Ctrl+N`
3. Enter your project name and choose a location
4. Select a template or start with a blank project
5. Click "Create"

## The Interface

UmbraEdit's interface consists of several key areas:

- **Project Tree** (left): Your project structure
- **Editor** (center): Where you write
- **Viewer/Outline** (right): Preview and navigation
- **Status Bar** (bottom): Word counts, goals, session info

## Writing Your First Scene

1. In the Project Tree, navigate to Novel > Chapters > Chapter 1
2. Double-click "Scene 1" or right-click and select "New Scene"
3. Start writing!

## Next Steps

- Read the [User Guide](user_guide) for detailed features
- Watch the [Getting Started Tutorial](tutorial_getting_started)
- Check out [Keyboard Shortcuts](keyboard_shortcuts)
""",
                tags=["beginner", "intro"],
                version_added="1.0",
            )
        )

        self._addPage(
            DocPage(
                id="user_guide",
                title="User Guide",
                section=DocSection.USER_GUIDE,
                order=1,
                markdown="""# User Guide

Comprehensive guide to all UmbraEdit features.

## Table of Contents

1. [Project Management](project_management)
2. [Writing & Editing](writing_editing)
3. [Organization](organization)
4. [Planning Tools](planning_tools)
5. [Publishing](publishing)
6. [Customization](customization)
7. [Advanced Features](advanced_features)

## Project Management

### Creating Projects
### Project Templates
### Project Settings
### Backup & Restore

## Writing & Editing

### The Editor
### Markdown Syntax
### Custom Syntax
### Auto-save & Snapshots
### Focus Mode

## Organization

### Project Tree
### Tags & Cross-references
### Search & Filter
### Custom Folders

## Planning Tools

### Beat Sheet
### Timeline
### Character Arcs
### Relationship Map
### Plot Board

## Publishing

### Manuscript Build
### EPUB Export
### Print PDF
### Audiobook Script
### Cover Generation
### Metadata

## Customization

### Themes
### Editor Settings
### Keyboard Shortcuts
### Custom Folder Types
### Plugins

## Advanced Features

### Collaboration
### Git Integration
### Cloud Backup
### Accessibility
""",
                tags=["guide", "comprehensive"],
                version_added="1.0",
            )
        )

        # Reference pages
        self._addPage(
            DocPage(
                id="keyboard_shortcuts",
                title="Keyboard Shortcuts",
                section=DocSection.REFERENCE,
                order=2,
                markdown="""# Keyboard Shortcuts

Complete list of keyboard shortcuts in UmbraEdit.

## Global Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+N` | New Project |
| `Ctrl+O` | Open Project |
| `Ctrl+S` | Save Document |
| `Ctrl+Shift+S` | Save All |
| `Ctrl+W` | Close Tab |
| `Ctrl+Q` | Quit |
| `F1` | Help |
| `F11` | Full Screen |
| `Ctrl+.` | Command Palette |

## Editor Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+B` | Bold |
| `Ctrl+I` | Italic |
| `Ctrl+K` | Insert Link |
| `Ctrl+Shift+K` | Insert Image |
| `Ctrl+Z` | Undo |
| `Ctrl+Shift+Z` / `Ctrl+Y` | Redo |
| `Ctrl+F` | Find |
| `Ctrl+H` | Replace |
| `Ctrl+G` | Go to Line |
| `Ctrl+D` | Duplicate Line |
| `Alt+Up/Down` | Move Line Up/Down |
| `Alt+Shift+Up/Down` | Duplicate Line Up/Down |

## Navigation Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+Tab` | Next Tab |
| `Ctrl+Shift+Tab` | Previous Tab |
| `Ctrl+1-9` | Switch to Tab 1-9 |
| `Alt+Left` | Go Back |
| `Alt+Right` | Go Forward |
| `F9` | Rebuild Index |
| `Ctrl+E` | Toggle Explorer |
| `Ctrl+B` | Toggle Sidebar |

## View Shortcuts

| Shortcut | Action |
|----------|--------|
| `F5` | Refresh View |
| `F6` | Next View |
| `F7` | Previous View |
| `Ctrl+E` | Toggle Explorer |
| `Ctrl+Shift+E` | Toggle Outline |
| `F12` | Toggle Problems Panel |

## Focus Mode

| Shortcut | Action |
|----------|--------|
| `F10` | Toggle Focus Mode |
| `Ctrl+Shift+F` | Toggle Typewriter Scroll |

## Customizing Shortcuts

Go to Preferences > Keyboard Shortcuts to customize any shortcut.
""",
                tags=["reference", "shortcuts"],
                version_added="1.0",
            )
        )

        # Tutorials
        self._addTutorial(
            Tutorial(
                id="tutorial_getting_started",
                title="Getting Started with UmbraEdit",
                description="Learn the basics of UmbraEdit in 10 minutes",
                video_url="https://youtube.com/umbraedit/getting_started",
                duration_seconds=600,
                difficulty="beginner",
                category="getting_started",
                tags=["intro", "basics"],
                script="""
            [0:00] Introduction to UmbraEdit
            [0:30] Creating your first project
            [1:00] Understanding the interface
            [1:30] Creating your first scene
            [2:00] Using the outline view
            [2:30] Setting writing goals
            [3:00] Using focus mode
            [3:30] Exporting your manuscript
            [4:00] Next steps and resources
            """,
                steps=[
                    {"title": "Create Project", "description": "Click New Project and enter details"},
                    {"title": "Explore Interface", "description": "Familiarize yourself with the three panes"},
                    {"title": "Write First Scene", "description": "Navigate to Chapter 1, Scene 1 and start writing"},
                    {
                        "title": "Set Goals",
                        "description": "Open Project Settings and set daily/project word count goals",
                    },
                    {"title": "Try Focus Mode", "description": "Press F10 to enter distraction-free writing mode"},
                ],
            )
        )

        self._addTutorial(
            Tutorial(
                id="tutorial_beat_sheet",
                title="Using the Beat Sheet",
                description="Learn to structure your story with the Save the Cat beat sheet",
                video_url="https://youtube.com/umbraedit/beat_sheet",
                duration_seconds=900,
                difficulty="beginner",
                category="planning",
                tags=["beat_sheet", "planning", "structure"],
                script="""
            [0:00] Introduction to Save the Cat beats
            [1:00] Opening the Beat Sheet view
            [1:30] Understanding the 15 beats
            [2:00] Linking beats to scenes
            [3:00] Tracking progress
            [4:00] Using subplots
            [5:00] Exporting beat sheet
            """,
                steps=[
                    {"title": "Open Beat Sheet", "description": "Navigate to Plot > Beat Sheet in the Project Tree"},
                    {"title": "Review Beats", "description": "Read through all 15 beats and their descriptions"},
                    {"title": "Link Scenes", "description": "Connect each beat to relevant scenes in your manuscript"},
                    {"title": "Track Progress", "description": "Mark beats as Planned, In Progress, or Done"},
                ],
            )
        )

        self._addTutorial(
            Tutorial(
                id="tutorial_character_arcs",
                title="Tracking Character Arcs",
                description="Visualize and track character development across your story",
                video_url="https://youtube.com/umbraedit/character_arcs",
                duration_seconds=600,
                difficulty="intermediate",
                category="planning",
                tags=["characters", "arcs", "development"],
                script="""
            [0:00] Introduction to character arcs
            [1:00] Creating character profiles
            [2:00] Defining arc stages
            [3:00] Linking beats to emotional states
            [4:00] Visualizing the arc
            [5:00] Exporting arc data
            """,
                steps=[
                    {"title": "Create Characters", "description": "Add character profiles in the Characters folder"},
                    {"title": "Define Arc Stages", "description": "Set up emotional beats for each character"},
                    {"title": "Visualize Arc", "description": "Use the Character Arc Tracker view"},
                    {"title": "Export", "description": "Export arc data for reference"},
                ],
            )
        )

    def _loadCustomDocs(self) -> None:
        """Load custom documentation from user directory."""
        doc_dir = Path.home() / ".umbraedit" / "docs"
        if not doc_dir.exists():
            return

        for doc_file in doc_dir.glob("*.json"):
            self._loadCustomDocFile(doc_file)

    def _loadCustomDocFile(self, doc_file: Path) -> None:
        """Load pages and tutorials from a single custom documentation file."""
        try:
            with open(doc_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                if "pages" in data:
                    for page_data in data["pages"]:
                        self._pages[page_data["id"]] = DocPage.from_dict(page_data)
                if "tutorials" in data:
                    for tutorial_data in data["tutorials"]:
                        self._tutorials[tutorial_data["id"]] = Tutorial.from_dict(tutorial_data)
        except Exception as e:
            logger.error("Failed to load custom docs from %s: %s", doc_file, e)

    def _addPage(self, page: DocPage) -> None:
        self._pages[page.id] = page

    def _addTutorial(self, tutorial: Tutorial) -> None:
        self._tutorials[tutorial.id] = tutorial

    # Page management
    def getPage(self, page_id: str) -> Optional[DocPage]:
        return self._pages.get(page_id)

    def getPagesBySection(self, section: DocSection) -> list[DocPage]:
        return [p for p in self._pages.values() if p.section == section]

    def getAllPages(self) -> list[DocPage]:
        return sorted(self._pages.values(), key=lambda p: p.order)

    def searchPages(self, query: str) -> list[DocPage]:
        query = query.lower()
        return [
            page
            for page in self._pages.values()
            if (
                query in page.title.lower()
                or query in page.markdown.lower()
                or query in page.content.lower()
                or any(query in tag.lower() for tag in page.tags)
                or any(query in kw.lower() for kw in page.keywords)
            )
        ]

    def getPageById(self, page_id: str) -> Optional[DocPage]:
        return self._pages.get(page_id)

    # Tutorial management
    def getTutorial(self, tutorial_id: str) -> Optional[Tutorial]:
        return self._tutorials.get(tutorial_id)

    def getTutorialsByCategory(self, category: str) -> list[Tutorial]:
        return [t for t in self._tutorials.values() if t.category == category]

    def getAllTutorials(self) -> list[Tutorial]:
        return list(self._tutorials.values())

    def getTutorialsByDifficulty(self, difficulty: str) -> list[Tutorial]:
        return [t for t in self._tutorials.values() if t.difficulty == difficulty]

    # Building documentation
    def buildDocumentation(
        self, docFormat: DocFormat = DocFormat.HTML, output_dir: Optional[Path] = None
    ) -> tuple[bool, str]:
        """Build documentation in the specified format."""
        if output_dir is None:
            output_dir = Path.home() / "UmbraEdit_Docs"

        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        try:
            if docFormat == DocFormat.HTML:
                return self._buildHTML(output_dir)
            elif docFormat == DocFormat.PDF:
                return self._buildPDF(output_dir)
            elif docFormat == DocFormat.MARKDOWN:
                return self._buildMarkdown(output_dir)
            elif docFormat == DocFormat.EPUB:
                return self._buildEPUB(output_dir)
            else:
                return False, f"Unsupported format: {docFormat.value}"
        except Exception as e:
            logger.exception("Documentation build failed")
            return False, str(e)

    def _buildHTML(self, output_dir: Path) -> tuple[bool, str]:
        """Build HTML documentation."""
        output_dir.mkdir(parents=True, exist_ok=True)

        # Generate index.html
        index_html = self._generateIndexHTML()
        (output_dir / "index.html").write_text(index_html, encoding="utf-8")

        # Generate page HTML files
        for page in self.getAllPages():
            page_html = self._generatePageHTML(page)
            safe_name = page.id.replace("/", "_") + ".html"
            (output_dir / safe_name).write_text(page_html, encoding="utf-8")

        # Generate tutorial pages
        for tutorial in self.getAllTutorials():
            tutorial_html = self._generateTutorialHTML(tutorial)
            safe_name = f"tutorial_{tutorial.id}.html"
            (output_dir / safe_name).write_text(tutorial_html, encoding="utf-8")

        # Copy assets
        self._copyAssets(output_dir)

        return True, str(output_dir)

    def _buildPDF(self, output_dir: Path) -> tuple[bool, str]:
        """Build PDF documentation."""
        # Would use pandoc or weasyprint
        return False, "PDF generation not yet implemented"

    def _buildMarkdown(self, output_dir: Path) -> tuple[bool, str]:
        """Build Markdown documentation."""
        output_dir.mkdir(parents=True, exist_ok=True)

        for page in self.getAllPages():
            md_content = f"# {page.title}\n\n{page.markdown}"
            safe_name = page.id.replace("/", "_") + ".md"
            (output_dir / safe_name).write_text(md_content, encoding="utf-8")

        # Tutorials
        for tutorial in self.getAllTutorials():
            md_content = f"# {tutorial.title}\n\n{tutorial.description}\n\n"
            if tutorial.video_url:
                md_content += f"[Watch Video]({tutorial.video_url})\n\n"
            md_content += f"**Duration:** {tutorial.duration_seconds // 60} minutes\n\n"
            md_content += f"**Difficulty:** {tutorial.difficulty}\n\n"
            if tutorial.steps:
                md_content += "## Steps\n\n"
                for i, step in enumerate(tutorial.steps, 1):
                    md_content += f"{i}. **{step['title']}**: {step['description']}\n\n"

            safe_name = f"tutorial_{tutorial.id}.md"
            (output_dir / safe_name).write_text(md_content, encoding="utf-8")

        return True, str(output_dir)

    def _buildEPUB(self, output_dir: Path) -> tuple[bool, str]:
        return False, "EPUB generation not yet implemented"

    def _generateIndexHTML(self) -> str:
        """Generate the main index.html."""
        sections_html = []
        for section in DocSection:
            pages = self.getPagesBySection(section)
            if not pages:
                continue
            section_html = f'<section id="{section.value}"><h2>{section.value.replace("_", " ").title()}</h2><ul>'
            for page in sorted(pages, key=lambda p: p.order):
                section_html += f'<li><a href="{page.id}.html">{page.title}</a></li>'
            section_html += "</ul></section>"
            sections_html.append(section_html)

        tutorials_html = '<section id="tutorials"><h2>Tutorials</h2><ul>'
        for tutorial in self.getAllTutorials():
            tutorials_html += f'<li><a href="tutorial_{tutorial.id}.html">{tutorial.title}</a> ({tutorial.duration_seconds // 60} min)</li>'
        tutorials_html += "</ul></section>"

        return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>UmbraEdit Documentation</title>
    <link rel="stylesheet" href="styles.css">
</head>
<body>
    <header>
        <h1>UmbraEdit Documentation</h1>
        <nav>
            <a href="#getting_started">Getting Started</a>
            <a href="#user_guide">User Guide</a>
            <a href="#reference">Reference</a>
            <a href="#tutorials">Tutorials</a>
        </nav>
    </header>
    <main>
        <section id="getting_started">
            <h2>Getting Started</h2>
            <p>Welcome to UmbraEdit! Choose a topic below to get started.</            </section>
        {"".join(sections_html)}
        {tutorials_html}
    </main>
    <footer>
        <p>UmbraEdit Documentation v1.0 | <a href="https://umbraedit.com">umbraedit.com</a></p>
    </footer>
</body>
</html>"""

    def _generatePageHTML(self, page: DocPage) -> str:
        """Generate HTML for a documentation page."""
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{page.title} - UmbraEdit Documentation</title>
    <link rel="stylesheet" href="styles.css">
</head>
<body>
    <header>
        <h1>{page.title}</h1>
        <nav>
            <a href="index.html">Home</a> / <a href="#{page.section.value}">{page.section.value.replace("_", " ").title()}</a> / {page.title}
        </nav>
    </header>
    <main>
        <article>
            {self._markdownToHTML(page.markdown)}
        </article>
    </main>
    <footer>
        <p>Last updated: {page.last_updated} | Version: {page.version_added}</p>
    </footer>
</body>
</html>"""

    def _generateTutorialHTML(self, tutorial: Tutorial) -> str:
        """Generate the HTML page for a tutorial."""
        steps = "".join(
            f"<li><strong>{step.get('title', '')}</strong>: {step.get('description', '')}</li>"
            for step in tutorial.steps
        )
        video = ""
        if tutorial.video_url:
            video = f'<p><a href="{tutorial.video_url}" target="_blank">Watch Video</a></p>'
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{tutorial.title} - UmbraEdit Tutorial</title>
    <link rel="stylesheet" href="styles.css">
</head>
<body>
    <header>
        <h1>{tutorial.title}</h1>
        <p>{tutorial.description}</p>
        <p><strong>Duration:</strong> {tutorial.duration_seconds // 60} minutes | <strong>Difficulty:</strong> {tutorial.difficulty.capitalize()}</p>
        {video}
    </header>
    <main>
        <section>
            <h2>Steps</h2>
            <ol>
                {steps}
            </ol>
        </section>
    </main>
</body>
</html>"""

    def _markdownToHTML(self, markdown: str) -> str:
        """Convert markdown to HTML (simplified)."""
        # In a real implementation, use a proper markdown parser
        html = markdown
        # Headers
        html = re.sub(r"^### (.*$)", r"<h3>\1</h3>", html, flags=re.MULTILINE)
        html = re.sub(r"^## (.*$)", r"<h2>\1</h2>", html, flags=re.MULTILINE)
        html = re.sub(r"^# (.*$)", r"<h1>\1</h1>", html, flags=re.MULTILINE)
        # Bold
        html = re.sub(r"\*\*(.*?)\*\*", r"<strong>\1</strong>", html)
        # Italic
        html = re.sub(r"\*(.*?)\*", r"<em>\1</em>", html)
        # Links
        html = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', html)
        # Code
        html = re.sub(r"`([^`]+)`", r"<code>\1</code>", html)
        # Lists
        html = re.sub(r"^\- (.*$)", r"<li>\1</li>", html, flags=re.MULTILINE)
        html = re.sub(r"(<li>.*</li>)", r"<ul>\1</ul>", html, flags=re.DOTALL)
        # Paragraphs
        return re.sub(r"^(?!<[hulp])(.+)$", r"<p>\1</p>", html, flags=re.MULTILINE)

    def _copyAssets(self, output_dir: Path) -> None:
        """Copy CSS and other assets."""
        css = """
body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    line-height: 1.6;
    color: #1a1a1a;
    max-width: 900px;
    margin: 0 auto;
    padding: 2em 1em;
}

header {
    border-bottom: 1px solid #eee;
    padding-bottom: 1em;
    margin-bottom: 2em;
}

nav a {
    margin-right: 1.5em;
    color: #0066cc;
    text-decoration: none;
}

nav a:hover {
    text-decoration: underline;
}

h1, h2, h3, h3, h4 {
    color: #1a1a1a;
    margin-top: 2em;
    margin-bottom: 0.5em;
}

h1 { font-size: 2.5em; }
h2 { font-size: 2em; }
h3 { font-size: 1.5em; }

code {
    background: #f5f5f5;
    padding: 0.2em 0.4em;
    border-radius: 3px;
    font-family: monospace;
}

pre {
    background: #f5f5f5;
    padding: 1em;
    overflow-x: auto;
    border-radius: 4px;
}

pre code {
    background: none;
    padding: 0;
}

table {
    width: 100%;
    border-collapse: collapse;
    margin: 1em 0;
}

th, td {
    border: 1px solid #ddd;
    padding: 0.5em 1em;
    text-align: left;
}

th {
    background: #f5f5f5;
    font-weight: bold;
}

blockquote {
    border-left: 4px solid #ccc;
    margin: 1em 2em;
    padding: 0.5em 1em;
    color: #666;
    font-style: italic;
}

a {
    color: #0066cc;
}

a:hover {
    text-decoration: underline;
}

footer {
    margin-top: 3em;
    padding-top: 1em;
    border-top: 1px solid #eee;
    color: #888;
    font-size: 0.9em;
    text-align: center;
}

section {
    margin-bottom: 3em;
}

section h2 {
    border-bottom: 2px solid #0066cc;
    padding-bottom: 0.3em;
}

ul, ol {
    padding-left: 1.5em;
}

li {
    margin: 0.3em 0;
}

table {
    width: 100%;
    border-collapse: collapse;
    margin: 1em 0;
}

th, td {
    border: 1px solid #ddd;
    padding: 0.5em 1em;
    text-align: left;
}

th {
    background: #f5f5f5;
    font-weight: bold;
}
"""
        css_dir = Path("/tmp/umbraedit_docs")
        css_dir.mkdir(exist_ok=True)
        (css_dir / "styles.css").write_text(css, encoding="utf-8")

    def openPage(self, page_id: str) -> bool:
        """Open a documentation page in the default browser."""
        page = self.getPage(page_id)
        if not page:
            return False

        # Build HTML if needed
        output_dir = Path.home() / ".umbraedit" / "docs_built"
        self.buildDocumentation(DocFormat.HTML, output_dir)

        page_file = output_dir / f"{page_id}.html"
        if page_file.exists():
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(page_file)))
            self.documentationOpened.emit(page_id)
            return True
        return False

    def openTutorial(self, tutorial_id: str) -> bool:
        """Open a tutorial page."""
        tutorial = self.getTutorial(tutorial_id)
        if not tutorial:
            return False

        if tutorial.video_url:
            QDesktopServices.openUrl(QUrl(tutorial.video_url))
            return True

        # Build and open tutorial page
        output_dir = Path.home() / ".umbraedit" / "docs_built"
        self.buildDocumentation(DocFormat.HTML, output_dir)

        tutorial_file = output_dir / f"tutorial_{tutorial_id}.html"
        if tutorial_file.exists():
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(tutorial_file)))
            return True
        return False
