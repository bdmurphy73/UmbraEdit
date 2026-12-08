"""
UmbraEdit - Plugin System
==========================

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

import importlib.abc
import importlib.util
import inspect
import json
import logging
import sys

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import TYPE_CHECKING, Any, Callable, Optional

from PyQt6.QtCore import QObject, Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QDialogButtonBox,
    QDockWidget,
    QHBoxLayout,
    QMenu,
    QPushButton,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from umbraedit import SHARED

if TYPE_CHECKING:
    from PyQt6.QtGui import QAction

    from umbraedit.core.item import ProjectItem
    from umbraedit.core.project import NWProject
    from umbraedit.guimain import GuiMain

logger = logging.getLogger(__name__)


class PluginType(Enum):
    """Types of plugins."""

    EXPORT = "export"
    IMPORT = "import"
    EDITOR_TOOL = "editor_tool"
    VIEW = "view"
    ANALYSIS = "analysis"
    UTILITY = "utility"
    THEME = "theme"
    LANGUAGE = "language"


@dataclass
class PluginMetadata:
    """Metadata for a plugin."""

    id: str
    name: str
    version: str
    author: str
    description: str
    plugin_type: PluginType
    min_umbra_version: str = "1.0.0"
    max_umbra_version: str = ""
    dependencies: list[str] = field(default_factory=list)
    entry_point: str = "main"
    homepage: str = ""
    license: str = "MIT"
    tags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "version": self.version,
            "author": self.author,
            "description": self.description,
            "plugin_type": self.plugin_type.value,
            "min_umbra_version": self.min_umbra_version,
            "max_umbra_version": self.max_umbra_version,
            "dependencies": self.dependencies,
            "entry_point": self.entry_point,
            "homepage": self.homepage,
            "license": self.license,
            "tags": self.tags,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "PluginMetadata":
        return cls(
            id=data["id"],
            name=data["name"],
            version=data["version"],
            author=data["author"],
            description=data["description"],
            plugin_type=PluginType(data["plugin_type"]),
            min_umbra_version=data.get("min_umbra_version", "1.0.0"),
            max_umbra_version=data.get("max_umbra_version", ""),
            dependencies=data.get("dependencies", []),
            entry_point=data.get("entry_point", "main"),
            homepage=data.get("homepage", ""),
            license=data.get("license", "MIT"),
            tags=data.get("tags", []),
        )


class PluginInterface(ABC):
    """Base interface for all plugins."""

    def __init__(self, metadata: PluginMetadata) -> None:
        self.metadata = metadata
        self._enabled = True
        self._settings: dict = {}

    @property
    def id(self) -> str:
        return self.metadata.id

    @property
    def name(self) -> str:
        return self.metadata.name

    @property
    def version(self) -> str:
        return self.metadata.version

    @property
    def enabled(self) -> bool:
        return self._enabled

    def setEnabled(self, enabled: bool) -> None:
        self._enabled = enabled

    @property
    def settings(self) -> dict:
        return self._settings

    def setSettings(self, settings: dict) -> None:
        self._settings = settings

    @abstractmethod
    def initialize(self, api: "PluginAPI") -> bool:
        """Initialize the plugin with the API. Return True on success."""

    @abstractmethod
    def shutdown(self) -> bool:
        """Shutdown the plugin. Return True on success."""

    def getMenuItems(self) -> list[QAction]:
        """Return menu items for the plugin."""
        return []

    def getWidgets(self) -> list[QWidget]:
        """Return widgets provided by the plugin."""
        return []

    def getCommands(self) -> dict[str, Callable]:
        """Return commands provided by the plugin."""
        return {}

    def getEventHandlers(self) -> dict[str, Callable]:
        """Return event handlers for the plugin."""
        return {}


class PluginAPI:
    """API exposed to plugins."""

    def __init__(self, main_window: "GuiMain") -> None:
        self._main_window = main_window

    # Project access
    def getProject(self) -> "NWProject":
        return SHARED.project

    def getCurrentDocument(self) -> Optional["ProjectItem"]:
        """Return the project item of the currently open document."""
        if SHARED.hasProject and (handle := SHARED.mainGui.docEditor.docHandle):
            return SHARED.project.tree[handle]
        return None

    def getCurrentDocumentText(self) -> str:
        if SHARED.hasProject:
            return SHARED.mainGui.docEditor.getText()
        return ""

    def setDocumentText(self, text: str) -> bool:
        if SHARED.hasProject:
            SHARED.mainGui.docEditor.replaceText(text)
            return True
        return False

    def getSelectedText(self) -> str:
        if SHARED.hasProject:
            return SHARED.mainGui.docEditor.getSelectedText()
        return ""

    def replaceSelectedText(self, text: str) -> bool:
        if SHARED.hasProject:
            SHARED.mainGui.docEditor.insertText(text)
            return True
        return False

    # UI access
    def getMainWindow(self) -> "GuiMain":
        return self._main_window

    def addMenuItem(self, menu_name: str, action: QAction) -> bool:
        """Add an action to a menu."""
        menu = self._main_window.mainMenu.findChild(QMenu, menu_name)
        if menu:
            menu.addAction(action)
            return True
        return False

    def addToolbarButton(self, toolbar_name: str, action: QAction) -> bool:
        """Add a button to a toolbar."""
        toolbar = self._main_window.findChild(QWidget, toolbar_name)
        if toolbar:
            toolbar.addAction(action)
            return True
        return False

    def addDockWidget(
        self,
        widget: QDockWidget,
        title: str,
        area: Qt.DockWidgetArea = Qt.DockWidgetArea.RightDockWidgetArea,
    ) -> bool:
        """Add a dock widget."""
        self._main_window.addDockWidget(area, widget)
        return True

    def showMessage(self, message: str, severity: str = "info") -> None:
        """Show a status message."""
        SHARED.mainGui.mainStatus.setStatusMessage(message)

    def showDialog(self, widget: QWidget) -> None:
        """Show a dialog."""
        from PyQt6.QtWidgets import QDialog

        if isinstance(widget, QDialog):
            widget.exec()
        else:
            widget.show()

    # Event system
    def onDocumentOpened(self, callback: Callable) -> None:
        """Register a callback for document opened."""
        SHARED.projectItemChanged.connect(callback)

    def onDocumentSaved(self, callback: Callable) -> None:
        """Register a callback for document saved."""
        SHARED.projectStatusChanged.connect(callback)

    def onProjectOpened(self, callback: Callable) -> None:
        """Register a callback for project opened."""
        SHARED.projectStatusChanged.connect(callback)

    def onTextChanged(self, callback: Callable) -> None:
        """Register a callback for text changed."""
        if SHARED.hasProject:
            SHARED.mainGui.docEditor.docTextChanged.connect(callback)

    # Settings
    def getPluginSetting(self, plugin_id: str, key: str, default: Any = None) -> Any:
        """Get a plugin setting."""
        settings = SHARED.project.options.getDict("Plugins", plugin_id, {})
        return settings.get(key, default)

    def setPluginSetting(self, plugin_id: str, key: str, value: Any) -> None:
        """Set a plugin setting."""
        settings = SHARED.project.options.getDict("Plugins", plugin_id, {})
        settings[key] = value
        SHARED.project.options.setValue("Plugins", plugin_id, settings)
        SHARED.project.options.saveSettings()

    # Commands
    def registerCommand(self, plugin_id: str, command: str, handler: Callable) -> None:
        """Register a command."""
        # Commands are handled by the main window

    def executeCommand(self, command: str) -> bool:
        """Execute a command."""
        return False

    # Logging
    def log(self, message: str, level: str = "info") -> None:
        """Log a message."""
        if level == "debug":
            logger.debug("[Plugin] %s", message)
        elif level == "info":
            logger.info("[Plugin] %s", message)
        elif level == "warning":
            logger.warning("[Plugin] %s", message)
        elif level == "error":
            logger.error("[Plugin] %s", message)


class PluginManager(QObject):
    """Manager for loading and managing plugins."""

    pluginLoaded = pyqtSignal(str)
    pluginUnloaded = pyqtSignal(str)
    pluginError = pyqtSignal(str, str)

    def __init__(self, main_window: "GuiMain") -> None:
        super().__init__()
        self._main_window = main_window
        self._api = PluginAPI(main_window)
        self._plugins: dict[str, PluginInterface] = {}
        self._metadata: dict[str, PluginMetadata] = {}
        self._plugin_paths: list[Path] = []
        self._loadPluginPaths()

    def _loadPluginPaths(self) -> None:
        """Load plugin search paths."""
        # Built-in plugins
        builtin_path = Path(__file__).parent / "plugins"
        if builtin_path.exists():
            self._plugin_paths.append(builtin_path)

        # User plugins
        user_path = Path.home() / ".umbraedit" / "plugins"
        if user_path.exists():
            self._plugin_paths.append(user_path)

        # Project plugins
        if SHARED.hasProject:
            storage_path = SHARED.project.storage.storagePath
            if storage_path:
                project_path = Path(storage_path) / "plugins"
                if project_path.exists():
                    self._plugin_paths.append(project_path)

    def discoverPlugins(self) -> list[PluginMetadata]:
        """Discover available plugins."""
        discovered = []
        for path in self._plugin_paths:
            for plugin_dir in path.iterdir():
                if not plugin_dir.is_dir():
                    continue
                manifest_path = plugin_dir / "plugin.json"
                if not manifest_path.exists():
                    continue
                try:
                    with open(manifest_path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                        metadata = PluginMetadata.from_dict(data)
                        self._metadata[metadata.id] = metadata
                        discovered.append(metadata)
                except Exception as e:
                    logger.error("Failed to load plugin manifest from %s: %s", plugin_dir, e)
        return discovered

    def loadPlugin(self, plugin_id: str) -> bool:
        """Load a plugin by ID."""
        if plugin_id in self._plugins:
            return True

        metadata = self._metadata.get(plugin_id)
        if not metadata:
            self.pluginError.emit(plugin_id, "Plugin metadata not found")
            return False

        # Find plugin directory
        plugin_dir = None
        for path in self._plugin_paths:
            candidate = path / plugin_id
            if candidate.exists() and candidate.is_dir():
                plugin_dir = candidate
                break

        if not plugin_dir:
            self.pluginError.emit(plugin_id, "Plugin directory not found")
            return False

        # Check dependencies
        for dep in metadata.dependencies:
            if dep not in self._plugins:
                self.pluginError.emit(plugin_id, f"Missing dependency: {dep}")
                return False

        # Load plugin module
        try:
            entry_file = plugin_dir / f"{metadata.entry_point}.py"
            if not entry_file.exists():
                entry_file = plugin_dir / "main.py"
                if not entry_file.exists():
                    self.pluginError.emit(plugin_id, "Entry point not found")
                    return False

            spec = importlib.util.spec_from_file_location(f"umbra_plugin_{plugin_id}", entry_file)
            if spec is None or spec.loader is None:
                self.pluginError.emit(plugin_id, "Failed to load plugin module")
                return False

            module = importlib.util.module_from_spec(spec)
            sys.modules[f"umbra_plugin_{plugin_id}"] = module
            loader = spec.loader
            if not isinstance(loader, importlib.abc.SourceLoader):
                self.pluginError.emit(plugin_id, "Unsupported plugin loader")
                return False
            loader.exec_module(module)

            # Get plugin class
            plugin_class = None
            for _name, obj in inspect.getmembers(module):
                if inspect.isclass(obj) and issubclass(obj, PluginInterface) and obj is not PluginInterface:
                    plugin_class = obj
                    break

            if plugin_class is None:
                self.pluginError.emit(plugin_id, "Plugin class not found")
                return False

            # Create plugin instance
            plugin = plugin_class(PluginMetadata.from_dict(metadata.to_dict()))

            # Initialize plugin
            if not plugin.initialize(self._api):
                self.pluginError.emit(plugin_id, "Plugin initialization failed")
                return False

            self._plugins[plugin_id] = plugin
            self.pluginLoaded.emit(plugin_id)
            logger.info("Loaded plugin: %s (%s)", metadata.name, plugin_id)
            return True

        except Exception as e:
            logger.exception("Failed to load plugin %s", plugin_id)
            self.pluginError.emit(plugin_id, f"Load error: {e}")
            return False

    def unloadPlugin(self, plugin_id: str) -> bool:
        """Unload a plugin."""
        plugin = self._plugins.get(plugin_id)
        if not plugin:
            return True

        try:
            if not plugin.shutdown():
                logger.warning("Plugin %s shutdown returned False", plugin_id)
        except Exception as e:
            logger.error("Error shutting down plugin %s: %s", plugin_id, e)

        del self._plugins[plugin_id]
        if f"umbra_plugin_{plugin_id}" in sys.modules:
            del sys.modules[f"umbra_plugin_{plugin_id}"]
        self.pluginUnloaded.emit(plugin_id)
        return True

    def getPlugin(self, plugin_id: str) -> Optional[PluginInterface]:
        """Get a loaded plugin."""
        return self._plugins.get(plugin_id)

    def getLoadedPlugins(self) -> list[PluginInterface]:
        """Get all loaded plugins."""
        return list(self._plugins.values())

    def getPluginMetadata(self, plugin_id: str) -> Optional[PluginMetadata]:
        """Get plugin metadata."""
        return self._metadata.get(plugin_id)

    def getAllMetadata(self) -> list[PluginMetadata]:
        """Get all discovered plugin metadata."""
        return list(self._metadata.values())

    def isLoaded(self, plugin_id: str) -> bool:
        """Check if a plugin is loaded."""
        return plugin_id in self._plugins

    def enablePlugin(self, plugin_id: str) -> bool:
        """Enable a plugin."""
        plugin = self._plugins.get(plugin_id)
        if plugin:
            plugin.setEnabled(True)
            return True
        return False

    def disablePlugin(self, plugin_id: str) -> bool:
        """Disable a plugin."""
        plugin = self._plugins.get(plugin_id)
        if plugin:
            plugin.setEnabled(False)
            return True
        return False

    def loadAllPlugins(self) -> int:
        """Load all discovered plugins."""
        loaded = 0
        for metadata in self._metadata.values():
            if self.loadPlugin(metadata.id):
                loaded += 1
        return loaded

    def unloadAllPlugins(self) -> int:
        """Unload all plugins."""
        unloaded = 0
        for plugin_id in list(self._plugins.keys()):
            if self.unloadPlugin(plugin_id):
                unloaded += 1
        return unloaded


class PluginDialog(QWidget):
    """Dialog for managing plugins."""

    def __init__(self, parent: QWidget, manager: PluginManager) -> None:
        super().__init__(parent)
        self._manager = manager
        self.setWindowTitle(self.tr("Plugin Manager"))
        self.resize(800, 600)

        layout = QVBoxLayout(self)

        # Toolbar
        toolbar = QHBoxLayout()
        self.btnDiscover = QPushButton(self.tr("Discover Plugins"))
        self.btnDiscover.clicked.connect(self._discoverPlugins)
        self.btnLoadAll = QPushButton(self.tr("Load All"))
        self.btnLoadAll.clicked.connect(self._loadAll)
        self.btnUnloadAll = QPushButton(self.tr("Unload All"))
        self.btnUnloadAll.clicked.connect(self._unloadAll)
        toolbar.addWidget(self.btnDiscover)
        toolbar.addWidget(self.btnLoadAll)
        toolbar.addWidget(self.btnUnloadAll)
        toolbar.addStretch(1)
        layout.addLayout(toolbar)

        # Plugin list
        self.pluginList = QTreeWidget()
        self.pluginList.setHeaderLabels([
            self.tr("Name"),
            self.tr("Version"),
            self.tr("Type"),
            self.tr("Author"),
            self.tr("Status"),
            self.tr("Actions"),
        ])
        self.pluginList.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        layout.addWidget(self.pluginList)

        # Buttons
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.close)
        layout.addWidget(buttons)

        self._refreshList()

    def _discoverPlugins(self) -> None:
        """Discover available plugins."""
        self._manager.discoverPlugins()
        self._refreshList()

    def _loadAll(self) -> None:
        """Load all discovered plugins."""
        self._manager.loadAllPlugins()
        self._refreshList()

    def _unloadAll(self) -> None:
        """Unload all plugins."""
        self._manager.unloadAllPlugins()
        self._refreshList()

    def _refreshList(self) -> None:
        """Refresh the plugin list."""
        self.pluginList.clear()
        for metadata in self._manager.getAllMetadata():
            item = QTreeWidgetItem()
            item.setText(0, metadata.name)
            item.setText(1, metadata.version)
            item.setText(2, metadata.plugin_type.value)
            item.setText(3, metadata.author)
            is_loaded = self._manager.isLoaded(metadata.id)
            item.setText(4, self.tr("Loaded") if is_loaded else self.tr("Not Loaded"))

            # Actions
            actions_widget = QWidget()
            actions_layout = QHBoxLayout(actions_widget)
            actions_layout.setContentsMargins(0, 0, 0, 0)

            if self._manager.isLoaded(metadata.id):
                btn_unload = QPushButton(self.tr("Unload"))
                btn_unload.clicked.connect(lambda _, pid=metadata.id: self._unloadPlugin(pid))
                actions_layout.addWidget(btn_unload)
            else:
                btn_load = QPushButton(self.tr("Load"))
                btn_load.clicked.connect(lambda _, pid=metadata.id: self._loadPlugin(pid))
                actions_layout.addWidget(btn_load)

            self.pluginList.setItemWidget(item, 5, actions_widget)
            self.pluginList.addTopLevelItem(item)

    def _loadPlugin(self, plugin_id: str) -> None:
        self._manager.loadPlugin(plugin_id)
        self._refreshList()

    def _unloadPlugin(self, plugin_id: str) -> None:
        self._manager.unloadPlugin(plugin_id)
        self._refreshList()
