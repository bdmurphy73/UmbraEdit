"""
UmbraEdit - Theme System
========================

This file is a part of UmbraEdit.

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
from pathlib import Path
from typing import TYPE_CHECKING, Any, Optional

from PyQt6.QtCore import QObject, pyqtSignal, Qt
from PyQt6.QtGui import QColor, QFont, QPalette, QPen, QBrush, QTextDocument
from PyQt6.QtWidgets import QWidget, QApplication, QVBoxLayout, QHBoxLayout, QPushButton, QTreeWidget, QTreeWidgetItem, QAbstractItemView, QDialogButtonBox, QLabel, QLineEdit, QComboBox, QCheckBox, QTextEdit, QGraphicsScene, QGraphicsView, QGraphicsEllipseItem, QGraphicsTextItem, QGraphicsLineItem, QGraphicsItem, QPen, QBrush

from umbraedit import CONFIG, SHARED

if TYPE_CHECKING:
    from umbraedit.core.project import NWProject

logger = logging.getLogger(__name__)


@dataclass
class ThemeColors:
    """Color palette for a theme."""

    # Base colors
    background: str = "#ffffff"
    foreground: str = "#1a1a1a"
    selection: str = "#0066cc"
    selection_text: str = "#ffffff"

    # UI elements
    window: str = "#f5f5f5"
    window_text: str = "#1a1a1a"
    base: str = "#ffffff"
    alternate_base: str = "#f0f0f0"
    tool_tip_base: str = "#ffffdc"
    tool_tip_text: str = "#1a1a1a"
    text: str = "#1a1a1a"
    button: str = "#f0f0f0"
    button_text: str = "#1a1a1a"
    bright_text: str = "#ffffff"
    link: str = "#0066cc"
    link_visited: str = "#551a8b"

    # Highlight
    highlight: str = "#0066cc"
    highlighted_text: str = "#ffffff"

    # Editor
    editor_background: str = "#ffffff"
    editor_foreground: str = "#1a1a1a"
    editor_line_number: str = "#888888"
    editor_current_line: str = "#f0f0f0"
    editor_selection: str = "#b4d5fe"
    editor_line_highlight: str = "#ffffcc"

    # Syntax highlighting
    syntax_keyword: str = "#c678dd"
    syntax_function: str = "#61afef"
    syntax_string: str = "#98c379"
    syntax_comment: str = "#5c6370"
    syntax_number: str = "#d19a66"
    syntax_operator: str = "#56b6c2"
    syntax_type: str = "#e5c07b"
    syntax_constant: str = "#d19a66"
    syntax_variable: str = "#e06c75"
    syntax_tag: str = "#e06c75"
    syntax_attribute: str = "#d19a66"
    syntax_punctuation: str = "#abb2bf"

    # Terminal/Output
    terminal_background: str = "#1e1e1e"
    terminal_foreground: str = "#cccccc"
    terminal_cursor: str = "#ffffff"
    terminal_selection: str = "#264f78"

    # Diff
    diff_added: str = "#98c379"
    diff_removed: str = "#e06c75"
    diff_changed: str = "#61afef"

    # Git
    git_added: str = "#98c379"
    git_modified: str = "#e5c07b"
    git_deleted: str = "#e06c75"
    git_untracked: str = "#56b6c2"

    # Search
    search_match: str = "#ffbf47"
    search_current: str = "#ff6b47"

    # UI States
    disabled: str = "#888888"
    error: str = "#e06c75"
    warning: str = "#e5c07b"
    success: str = "#98c379"
    info: str = "#61afef"

    def to_dict(self) -> dict:
        return {k: v for k, v in self.__dict__.items()}

    @classmethod
    def from_dict(cls, data: dict) -> "ThemeColors":
        colors = cls()
        for key, value in data.items():
            if hasattr(cls, key):
                setattr(colors, key, value)
        return colors

    def apply_to_palette(self, palette: QPalette) -> None:
        """Apply colors to a QPalette."""
        palette.setColor(QPalette.ColorRole.Window, QColor(self.window))
        palette.setColor(QPalette.ColorRole.WindowText, QColor(self.window_text))
        palette.setColor(QPalette.ColorRole.Base, QColor(self.base))
        palette.setColor(QPalette.ColorRole.AlternateBase, QColor(self.alternate_base))
        palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(self.tool_tip_base))
        palette.setColor(QPalette.ColorRole.ToolTipText, QColor(self.tool_tip_text))
        palette.setColor(QPalette.ColorRole.Text, QColor(self.text))
        palette.setColor(QPalette.ColorRole.Button, QColor(self.button))
        palette.setColor(QPalette.ColorRole.ButtonText, QColor(self.button_text))
        palette.setColor(QPalette.ColorRole.BrightText, QColor(self.bright_text))
        palette.setColor(QPalette.ColorRole.Link, QColor(self.link))
        palette.setColor(QPalette.ColorRole.LinkVisited, QColor(self.link_visited))
        palette.setColor(QPalette.ColorRole.Highlight, QColor(self.highlight))
        palette.setColor(QPalette.ColorRole.HighlightedText, QColor(self.highlighted_text))


@dataclass
class ThemeFonts:
    """Font settings for a theme."""

    font_family: str = "system"
    font_size: int = 12
    monospace_family: str = "monospace"
    monospace_size: int = 11
    heading_family: str = "system"
    line_height: float = 1.5
    letter_spacing: float = 0.0

    def to_dict(self) -> dict:
        return {k: v for k, v in self.__dict__.items()}

    @classmethod
    def from_dict(cls, data: dict) -> "ThemeFonts":
        fonts = cls()
        for key, value in data.items():
            if hasattr(cls, key):
                setattr(fonts, key, value)
        return fonts

    def apply_to_fonts(self) -> tuple[QFont, QFont]:
        """Create QFont objects from settings."""
        if self.font_family == "system":
            font = QFont()
        else:
            font = QFont(self.font_family)
        font.setPointSize(self.font_size)
        font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, self.letter_spacing)

        mono = QFont(self.monospace_family)
        mono.setPointSize(self.monospace_size)
        mono.setStyleHint(QFont.StyleHint.Monospace)

        return font, mono


@dataclass
class ThemeMetadata:
    """Metadata for a theme."""

    id: str
    name: str
    author: str = ""
    description: str = ""
    version: str = "1.0.0"
    based_on: str = "default"
    is_dark: bool = False
    tags: list[str] = field(default_factory=list)
    preview_image: str = ""

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "author": self.author,
            "description": self.description,
            "version": self.version,
            "based_on": self.based_on,
            "is_dark": self.is_dark,
            "tags": self.tags,
            "preview_image": self.preview_image,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "ThemeMetadata":
        return cls(
            id=data["id"],
            name=data["name"],
            author=data.get("author", ""),
            description=data.get("description", ""),
            version=data.get("version", "1.0.0"),
            based_on=data.get("based_on", "default"),
            is_dark=data.get("is_dark", False),
            tags=data.get("tags", []),
            preview_image=data.get("preview_image", ""),
        )


@dataclass
class Theme:
    """Complete theme definition."""

    metadata: ThemeMetadata
    colors: ThemeColors
    fonts: ThemeFonts
    custom_css: str = ""
    syntax_css: str = ""

    def to_dict(self) -> dict:
        return {
            "metadata": self.metadata.to_dict(),
            "colors": self.colors.to_dict(),
            "fonts": self.fonts.to_dict(),
            "custom_css": self.custom_css,
            "syntax_css": self.syntax_css,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Theme":
        return cls(
            metadata=ThemeMetadata.from_dict(data["metadata"]),
            colors=ThemeColors.from_dict(data["colors"]),
            fonts=ThemeFonts.from_dict(data["fonts"]),
            custom_css=data.get("custom_css", ""),
            syntax_css=data.get("syntax_css", ""),
        )

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2)

    @classmethod
    def from_json(cls, json_str: str) -> "Theme":
        return cls.from_dict(json.loads(json_str))


class ThemeManager(QObject):
    """Manager for themes."""

    themeChanged = pyqtSignal(str)  # theme_id
    themeAdded = pyqtSignal(str)  # theme_id
    themeRemoved = pyqtSignal(str)  # theme_id

    def __init__(self) -> None:
        super().__init__()
        self._themes: dict[str, Theme] = {}
        self._current_theme_id: str = "default"
        self._theme_dirs: list[Path] = []
        self._loadBuiltinThemes()
        self._loadCustomThemes()

    def _loadBuiltinThemes(self) -> None:
        """Load built-in themes."""
        # Default light theme
        default_theme = Theme(
            metadata=ThemeMetadata(
                id="default",
                name="Default Light",
                author="UmbraEdit Team",
                description="Default light theme",
                version="1.0.0",
                is_dark=False,
                tags=["builtin", "light"],
            ),
            colors=ThemeColors(),
            fonts=ThemeFonts(),
        )
        self._themes["default"] = default_theme

        # Dark theme
        dark_colors = ThemeColors(
            background="#1e1e1e",
            foreground="#d4d4d4",
            selection="#264f78",
            selection_text="#ffffff",
            window="#1e1e1e",
            window_text="#d4d4d4",
            base="#252526",
            alternate_base="#2d2d2d",
            tool_tip_base="#2d2d2d",
            tool_tip_text="#cccccc",
            text="#d4d4d4",
            button="#333333",
            button_text="#cccccc",
            bright_text="#ffffff",
            link="#569cd6",
            link_visited="#c586c0",
            highlight="#094771",
            highlighted_text="#ffffff",
            editor_background="#1e1e1e",
            editor_foreground="#d4d4d4",
            editor_line_number="#858585",
            editor_current_line="#2d2d2d",
            editor_selection="#264f78",
            editor_line_highlight="#2d2d2d",
            terminal_background="#1e1e1e",
            terminal_foreground="#cccccc",
            terminal_cursor="#ffffff",
            terminal_selection="#264f78",
            diff_added="#4ec9b0",
            diff_removed="#f44747",
            diff_changed="#dcdcaa",
        )
        dark_theme = Theme(
            metadata=ThemeMetadata(
                id="dark",
                name="Default Dark",
                author="UmbraEdit Team",
                description="Default dark theme",
                version="1.0.0",
                based_on="default",
                is_dark=True,
                tags=["builtin", "dark"],
            ),
            colors=dark_colors,
            fonts=ThemeFonts(font_family="system", monospace_family="monospace"),
        )
        self._themes["dark"] = dark_theme

        # Solarized Light
        solarized_light = ThemeColors(
            background="#fdf6e3",
            foreground="#657b83",
            selection="#268bd2",
            selection_text="#fdf6e3",
            window="#eee8d5",
            window_text="#586e75",
            base="#fdf6e3",
            alternate_base="#eee8d5",
            tool_tip_base="#fdf6e3",
            tool_tip_text="#657b83",
            text="#657b83",
            button="#eee8d5",
            button_text="#657b83",
            bright_text="#fdf6e3",
            link="#268bd2",
            link_visited="#6c71c4",
            highlight="#268bd2",
            highlighted_text="#fdf6e3",
            editor_background="#fdf6e3",
            editor_foreground="#657b83",
            editor_line_number="#93a1a1",
            editor_current_line="#eee8d5",
            editor_selection="#93a1a1",
            editor_line_highlight="#eee8d5",
            syntax_keyword="#859900",
            syntax_function="#268bd2",
            syntax_string="#2aa198",
            syntax_comment="#93a1a1",
            syntax_number="#d33682",
            syntax_operator="#859900",
            syntax_type="#b58900",
            syntax_constant="#cb4b16",
            syntax_variable="#657b83",
            syntax_tag="#268bd2",
            syntax_attribute="#859900",
            syntax_punctuation="#93a1a1",
        )
        solarized_theme = Theme(
            metadata=ThemeMetadata(
                id="solarized_light",
                name="Solarized Light",
                author="Ethan Schoonover / UmbraEdit Team",
                description="Solarized light theme",
                version="1.0.0",
                based_on="default",
                is_dark=False,
                tags=["builtin", "light", "solarized"],
            ),
            colors=solarized_light,
            fonts=ThemeFonts(),
        )
        self._themes["solarized_light"] = solarized_theme

        # Solarized Dark
        solarized_dark = ThemeColors(
            background="#002b36",
            foreground="#839496",
            selection="#268bd2",
            selection_text="#002b36",
            window="#002b36",
            window_text="#839496",
            base="#073642",
            alternate_base="#002b36",
            tool_tip_base="#073642",
            tool_tip_text="#839496",
            text="#839496",
            button="#073642",
            button_text="#839496",
            bright_text="#fdf6e3",
            link="#268bd2",
            link_visited="#6c71c4",
            highlight="#268bd2",
            highlighted_text="#002b36",
            editor_background="#002b36",
            editor_foreground="#839496",
            editor_line_number="#586e75",
            editor_current_line="#073642",
            editor_selection="#073642",
            editor_line_highlight="#002b36",
            syntax_keyword="#859900",
            syntax_function="#268bd2",
            syntax_string="#2aa198",
            syntax_comment="#586e75",
            syntax_number="#d33682",
            syntax_operator="#859900",
            syntax_type="#b58900",
            syntax_constant="#cb4b16",
            syntax_variable="#839496",
            syntax_tag="#268bd2",
            syntax_attribute="#859900",
            syntax_punctuation="#93a1a1",
        )
        solarized_dark_theme = Theme(
            metadata=ThemeMetadata(
                id="solarized_dark",
                name="Solarized Dark",
                author="Ethan Schoonover / UmbraEdit Team",
                description="Solarized dark theme",
                version="1.0.0",
                based_on="dark",
                is_dark=True,
                tags=["builtin", "dark", "solarized"],
            ),
            colors=solarized_dark,
            fonts=ThemeFonts(font_family="system", monospace_family="monospace"),
        )
        self._themes["solarized_dark"] = solarized_dark_theme

        # Dracula theme
        dracula = ThemeColors(
            background="#282a36",
            foreground="#f8f8f2",
            selection="#44475a",
            selection_text="#f8f8f2",
            window="#282a36",
            window_text="#f8f8f2",
            base="#282a36",
            alternate_base="#2d2d36",
            tool_tip_base="#282a36",
            tool_tip_text="#f8f8f2",
            text="#f8f8f2",
            button="#44475a",
            button_text="#f8f8f2",
            bright_text="#f8f8f2",
            link="#8be9fd",
            link_visited="#bd93f9",
            highlight="#44475a",
            highlighted_text="#f8f8f2",
            editor_background="#282a36",
            editor_foreground="#f8f8f2",
            editor_line_number="#6272a4",
            editor_current_line="#44475a",
            editor_selection="#44475a",
            editor_line_highlight="#44475a",
            syntax_keyword="#ff79c6",
            syntax_function="#50fa7b",
            syntax_string="#f1fa8c",
            syntax_comment="#6272a4",
            syntax_number="#bd93f9",
            syntax_operator="#ff79c6",
            syntax_type="#8be9fd",
            syntax_constant="#bd93f9",
            syntax_variable="#f8f8f2",
            syntax_tag="#ff79c6",
            syntax_attribute="#50fa7b",
            syntax_punctuation="#f8f8f2",
        )
        dracula_theme = Theme(
            metadata=ThemeMetadata(
                id="dracula",
                name="Dracula",
                author="Dracula Theme / UmbraEdit Team",
                description="Dracula theme",
                version="1.0.0",
                based_on="dark",
                is_dark=True,
                tags=["builtin", "dark", "dracula"],
            ),
            colors=dracula,
            fonts=ThemeFonts(font_family="system", monospace_family="monospace"),
        )
        self._themes["dracula"] = dracula_theme

        # Nord theme
        nord = ThemeColors(
            background="#2e3440",
            foreground="#d8dee9",
            selection="#3b4252",
            selection_text="#eceff4",
            window="#2e3440",
            window_text="#d8dee9",
            base="#3b4252",
            alternate_base="#434c5e",
            tool_tip_base="#3b4252",
            tool_tip_text="#d8dee9",
            text="#d8dee9",
            button="#434c5e",
            button_text="#eceff4",
            bright_text="#eceff4",
            link="#88c0d0",
            link_visited="#b48ead",
            highlight="#3b4252",
            highlighted_text="#eceff4",
            editor_background="#2e3440",
            editor_foreground="#d8dee9",
            editor_line_number="#4c566a",
            editor_current_line="#3b4252",
            editor_selection="#434c5e",
            editor_line_highlight="#3b4252",
            syntax_keyword="#81a1c1",
            syntax_function="#88c0d0",
            syntax_string="#a3be8c",
            syntax_comment="#4c566a",
            syntax_number="#b48ead",
            syntax_operator="#81a1c1",
            syntax_type="#ebcb8b",
            syntax_constant="#b48ead",
            syntax_variable="#d8dee9",
            syntax_tag="#81a1c1",
            syntax_attribute="#8fbcbb",
            syntax_punctuation="#d8dee9",
        )
        nord_theme = Theme(
            metadata=ThemeMetadata(
                id="nord",
                name="Nord",
                author="Arctic Ice Studio / UmbraEdit Team",
                description="Nord theme",
                version="1.0.0",
                based_on="dark",
                is_dark=True,
                tags=["builtin", "dark", "nord"],
            ),
            colors=nord,
            fonts=ThemeFonts(font_family="system", monospace_family="monospace"),
        )
        self._themes["nord"] = nord_theme

    def _loadCustomThemes(self) -> None:
        """Load custom themes from user directory."""
        theme_dir = Path.home() / ".umbraedit" / "themes"
        if not theme_dir.exists():
            return

        for theme_file in theme_dir.glob("*.json"):
            try:
                with open(theme_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    theme = Theme.from_dict(data)
                    self._themes[theme.metadata.id] = theme
            except Exception as e:
                logger.error(f"Failed to load theme from {theme_file}: {e}")

    def getTheme(self, theme_id: str) -> Optional[Theme]:
        """Get a theme by ID."""
        return self._themes.get(theme_id)

    def getCurrentTheme(self) -> Theme:
        """Get the current theme."""
        return self._themes.get(self._current_theme_id, self._themes["default"])

    def getAllThemes(self) -> list[Theme]:
        """Get all available themes."""
        return list(self._themes.values())

    def getThemeIds(self) -> list[str]:
        """Get all theme IDs."""
        return list(self._themes.keys())

    def setCurrentTheme(self, theme_id: str) -> bool:
        """Set the current theme."""
        if theme_id not in self._themes:
            return False

        self._current_theme_id = theme_id
        theme = self._themes[theme_id]
        theme.colors.apply_to_palette(QApplication.palette())
        QApplication.setPalette(QApplication.palette())

        self.themeChanged.emit(theme_id)
        return True

    def getCurrentThemeId(self) -> str:
        """Get the current theme ID."""
        return self._current_theme_id

    def addTheme(self, theme: Theme) -> bool:
        """Add a custom theme."""
        if theme.metadata.id in self._themes:
            return False
        self._themes[theme.metadata.id] = theme
        self._saveCustomTheme(theme)
        self.themeAdded.emit(theme.metadata.id)
        return True

    def removeTheme(self, theme_id: str) -> bool:
        """Remove a custom theme."""
        if theme_id in ["default", "dark", "solarized_light", "solarized_dark", "dracula", "nord"]:
            return False  # Built-in themes cannot be removed
        if theme_id not in self._themes:
            return False

        if self._current_theme_id == theme_id:
            self.setCurrentTheme("default")

        del self._themes[theme_id]
        self._removeCustomTheme(theme_id)
        self.themeRemoved.emit(theme_id)
        return True

    def _saveCustomTheme(self, theme: Theme) -> bool:
        """Save a custom theme to user directory."""
        theme_dir = Path.home() / ".umbraedit" / "themes"
        theme_dir.mkdir(parents=True, exist_ok=True)
        theme_file = theme_dir / f"{theme.metadata.id}.json"
        try:
            with open(theme_dir / f"{theme.metadata.id}.json", "w", encoding="utf-8") as f:
                json.dump(theme.to_dict(), f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            logger.error(f"Failed to save theme: {e}")
            return False

    def _removeCustomTheme(self, theme_id: str) -> bool:
        """Remove a custom theme file."""
        theme_file = Path.home() / ".umbraedit" / "themes" / f"{theme_id}.json"
        try:
            theme_file.unlink(missing_ok=True)
            return True
        except Exception as e:
            logger.error(f"Failed to remove theme file: {e}")
            return False

    def createTheme(self, name: str, based_on: str = "default", is_dark: bool = False) -> Theme:
        """Create a new theme based on an existing one."""
        base_theme = self._themes.get(based_on, self._themes["default"])
        new_theme = Theme(
            metadata=ThemeMetadata(
                id=f"custom_{len([t for t in self._themes.values() if t.metadata.id.startswith('custom_')]) + 1}",
                name=name,
                based_on=base_theme.metadata.id,
                is_dark=is_dark,
            ),
            colors=ThemeColors(**base_theme.colors.to_dict()),
            fonts=ThemeFonts(**base_theme.fonts.to_dict()),
        )
        new_theme.metadata.name = name
        if is_dark:
            # Apply dark defaults
            new_theme.colors = ThemeColors(
                background="#1e1e1e",
                foreground="#d4d4d4",
                window="#1e1e1e",
                base="#252526",
                text="#d4d4d4",
            )
        return new_theme

    def exportTheme(self, theme_id: str, path: Path) -> bool:
        """Export a theme to a file."""
        theme = self._themes.get(theme_id)
        if not theme:
            return False
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(theme.to_dict(), f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            logger.error(f"Failed to export theme: {e}")
            return False

    def importTheme(self, path: Path) -> Optional[Theme]:
        """Import a theme from a file."""
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            theme = Theme.from_dict(data)
            if theme.metadata.id in self._themes:
                theme.metadata.id = f"custom_{len([t for t in self._themes.values() if t.metadata.id.startswith('custom_')]) + 1}"
            self._themes[theme.metadata.id] = theme
            self._saveCustomTheme(theme)
            self.themeAdded.emit(theme.metadata.id)
            return theme
        except Exception as e:
            logger.error(f"Failed to import theme: {e}")
            return None


class ThemeDialog(QWidget):
    """Dialog for managing themes."""

    def __init__(self, parent: QWidget, manager: "ThemeManager") -> None:
        super().__init__(parent)
        self._manager = manager
        self.setWindowTitle(self.tr("Theme Manager"))
        self.resize(800, 600)

        layout = QVBoxLayout(self)

        # Toolbar
        toolbar = QHBoxLayout()
        self.btnNew = QPushButton(self.tr("New Theme"))
        self.btnNew.clicked.connect(self._newTheme)
        self.btnImport = QPushButton(self.tr("Import"))
        self.btnImport.clicked.connect(self._importTheme)
        self.btnExport = QPushButton(self.tr("Export"))
        self.btnExport.clicked.connect(self._exportTheme)
        toolbar.addWidget(self.btnNew)
        toolbar.addWidget(self.btnImport)
        toolbar.addWidget(self.btnExport)
        toolbar.addStretch(1)
        layout.addLayout(toolbar)

        # Theme list
        self.themeList = QTreeWidget()
        self.themeList.setHeaderLabels([
            self.tr("Name"), self.tr("Author"), self.tr("Version"),
            self.tr("Type"), self.tr("Status")
        ])
        self.themeList.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.themeList.itemDoubleClicked.connect(self._onThemeDoubleClicked)
        layout.addWidget(self.themeList)

        # Buttons
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.close)
        layout.addWidget(buttons)

        self._refreshList()

    def _refreshList(self) -> None:
        """Refresh the theme list."""
        self.themeList.clear()
        for theme in self._manager.getAllThemes():
            item = QTreeWidgetItem()
            item.setText(0, theme.metadata.name)
            item.setText(1, theme.metadata.author)
            item.setText(2, theme.metadata.version)
            item.setText(3, "Dark" if theme.metadata.is_dark else "Light")
            is_current = theme.metadata.id == self._manager.getCurrentThemeId()
            item.setText(4, self.tr("Active") if is_current else "")
            item.setData(0, Qt.ItemDataRole.UserRole, theme.metadata.id)
            self.themeList.addTopLevelItem(item)

    def _onThemeDoubleClicked(self, item: QTreeWidgetItem, column: int) -> None:
        """Handle theme double-click to activate."""
        theme_id = item.data(0, Qt.ItemDataRole.UserRole)
        self._manager.setCurrentTheme(theme_id)
        self._refreshList()

    def _newTheme(self) -> None:
        """Create a new theme."""
        # Could open a dialog to configure new theme
        pass

    def _importTheme(self) -> None:
        """Import a theme from file."""
        from PyQt6.QtWidgets import QFileDialog
        file_path, _ = QFileDialog.getOpenFileName(
            self, self.tr("Import Theme"), "", "JSON Files (*.json)")
        if file_path:
            theme = self._manager.importTheme(Path(file_path))
            if theme:
                self._refreshList()

    def _exportTheme(self) -> None:
        """Export selected theme."""
        from PyQt6.QtWidgets import QFileDialog
        current = self.themeList.currentItem()
        if current:
            theme_id = current.data(0, Qt.ItemDataRole.UserRole)
            file_path, _ = QFileDialog.getSaveFileName(
                self, self.tr("Export Theme"), "", "JSON Files (*.json)")
            if file_path:
                self._manager.exportTheme(theme_id, Path(file_path))