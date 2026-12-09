"""
UmbraEdit - GUI MetaData View
==============================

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

from typing import TYPE_CHECKING, Any, Optional, Union

from PyQt6.QtCore import Qt, QTimer, pyqtSignal, pyqtSlot
from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMenu,
    QPlainTextEdit,
    QScrollArea,
    QSizePolicy,
    QSplitter,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QToolBar,
    QTreeWidget,
    QTreeWidgetItem,
    QTreeWidgetItemIterator,
    QVBoxLayout,
    QWidget,
)

from umbraedit import SHARED
from umbraedit.extensions.modified import NFlatIconButton
from umbraedit.types import QtAlignCenter, QtUserRole
from umbraedit.umbra.metadata import (
    FORMAT_LABELS,
    Metadata,
    MetaField,
    getBookFields,
    getFormatFields,
    loadMetadata,
    saveMetadata,
)
from umbraedit.umbra.pages import PageField, PageManager, PageType, createDefaultPages

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from umbraedit.guimain import GuiMain

logger = logging.getLogger(__name__)

# The node types used in the tree
NODE_GROUP = "group"
NODE_PAGE = "page"
NODE_BOOK = "book"
NODE_FORMAT = "format"
NODE_CUSTOM = "custom"

# The delay in milliseconds before changes are written to disk
SAVE_DELAY = 500


class GuiMetaDataView(QWidget):
    """GUI: MetaData View Panel.

    The MetaData View is a permanent part of every project. It holds
    the front matter, the book metadata and the back matter of the
    project. The data is stored in the project's ``umbra`` sidecar
    folder, and is the same data the publishing gates check.
    """

    def __init__(self, mainGui: GuiMain) -> None:
        super().__init__(parent=mainGui)

        logger.debug("Create: GuiMetaDataView")

        self.mainGui = mainGui

        self._metadata: Optional[Metadata] = None
        self._manager: Optional[PageManager] = None
        self._pageTypes: dict[str, PageType] = {}
        self._projectPath: Optional[Path] = None
        self._currentPage = ""
        self._currentMeta = ""
        self._loading = False

        self.setContentsMargins(0, 0, 0, 0)

        iSz = SHARED.theme.baseIconSize

        # Header
        self.viewLabel = QLabel(self.tr("MetaData View"), self)
        self.viewLabel.setFont(SHARED.theme.guiFontB)
        self.viewLabel.setContentsMargins(4, 4, 0, 2)

        # Toolbar
        self.mdBar = QToolBar(self)
        self.mdBar.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)
        self.mdBar.setIconSize(iSz)
        self.mdBar.setContentsMargins(0, 0, 0, 0)

        self.tbAdd = NFlatIconButton(self, iSz, "add:tool")
        self.tbAdd.setToolTip(self.tr("Add Page"))
        self.tbAdd.clicked.connect(self._showAddMenu)

        self.tbRemove = NFlatIconButton(self, iSz, "remove:tool")
        self.tbRemove.setToolTip(self.tr("Remove Page"))
        self.tbRemove.clicked.connect(self._removePage)

        self.mdBar.addWidget(self.tbAdd)
        self.mdBar.addWidget(self.tbRemove)

        # Tree
        self.mdTree = QTreeWidget(self)
        self.mdTree.setHeaderHidden(True)
        self.mdTree.setMinimumHeight(160)
        self.mdTree.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.mdTree.currentItemChanged.connect(self._treeSelectionChanged)

        # Editors
        self.pageEditor = _PageEditor(self)
        self.pageEditor.valueChanged.connect(self._queueSave)

        self.metaEditor = _MetaEditor(self)
        self.metaEditor.valueChanged.connect(self._queueSave)

        self.infoLabel = QLabel(self.tr("Select an entry to edit it."), self)
        self.infoLabel.setWordWrap(True)
        self.infoLabel.setAlignment(QtAlignCenter)

        self.mdStack = QStackedWidget(self)
        self.mdStack.addWidget(self.infoLabel)
        self.mdStack.addWidget(self.pageEditor)
        self.mdStack.addWidget(self.metaEditor)

        # Assemble
        self.mdSplit = QSplitter(Qt.Orientation.Vertical, self)
        self.mdSplit.setContentsMargins(0, 0, 0, 0)
        self.mdSplit.addWidget(self.mdTree)
        self.mdSplit.addWidget(self.mdStack)
        self.mdSplit.setStretchFactor(0, 1)
        self.mdSplit.setStretchFactor(1, 2)
        self.mdSplit.setSizes([350, 350])

        self.outerBox = QVBoxLayout()
        self.outerBox.addWidget(self.viewLabel)
        self.outerBox.addWidget(self.mdBar)
        self.outerBox.addWidget(self.mdSplit)
        self.outerBox.setContentsMargins(0, 0, 0, 0)
        self.outerBox.setSpacing(4)

        self.setLayout(self.outerBox)

        # The timer that delays writing changes to disk
        self.saveTimer = QTimer(self)
        self.saveTimer.setSingleShot(True)
        self.saveTimer.setInterval(SAVE_DELAY)
        self.saveTimer.timeout.connect(self._saveChanges)

        self.tbAdd.setEnabled(False)
        self.tbRemove.setEnabled(False)

        logger.debug("Ready: GuiMetaDataView")

    ##
    #  Methods
    ##

    def openProjectTasks(self) -> None:
        """Run open project tasks."""
        storagePath = SHARED.project.storage.storagePath
        if storagePath is None:  # pragma: no cover
            self.closeProjectTasks()
            return

        self._projectPath = storagePath
        self._metadata = loadMetadata(storagePath)
        self._manager = PageManager(storagePath)
        self._pageTypes = self._manager.getPageTypes()

        if not self._manager.getAllPages():
            # A project always has a front and back matter set
            createDefaultPages(storagePath, self._metadata.toDict())
            self._manager = PageManager(storagePath)

        self._buildTree()
        self.tbAdd.setEnabled(True)
        self.tbRemove.setEnabled(False)

    def closeProjectTasks(self) -> None:
        """Clear project-related GUI content."""
        self.saveTimer.stop()
        self._metadata = None
        self._manager = None
        self._pageTypes = {}
        self._projectPath = None
        self._currentPage = ""
        self._currentMeta = ""
        self._loading = True
        self.mdTree.clear()
        self._loading = False
        self.pageEditor.clear()
        self.metaEditor.clear()
        self.mdStack.setCurrentWidget(self.infoLabel)
        self.tbAdd.setEnabled(False)
        self.tbRemove.setEnabled(False)

    def updateTheme(self) -> None:
        """Update theme dependent elements."""
        logger.debug("Theme Update: GuiMetaDataView")
        page = self._currentPage
        meta = self._currentMeta
        self._buildTree()
        if page:
            self._selectPage(page)
        elif meta:
            self._selectMeta(meta)

    ##
    #  Public Slots
    ##

    @pyqtSlot()
    def _queueSave(self) -> None:
        """Queue a save of the current entry."""
        if not self._loading:
            self.saveTimer.start()

    ##
    #  Internal Functions
    ##

    def _buildTree(self) -> None:
        """Build the tree of front matter, metadata and back matter."""
        self._loading = True
        self.mdTree.clear()

        if self._manager is not None:
            pages = self._manager.getAllPages()
            self._addGroup(self.tr("Front Matter"), "front", "prj_title", pages)
            self._addMetaGroup()
            self._addGroup(self.tr("Back Matter"), "back", "prj_document", pages)

        self._loading = False

    def _addGroup(self, label: str, matter: str, icon: str, pages: list[dict[str, Any]]) -> None:
        """Add a group node and its pages to the tree."""
        group = QTreeWidgetItem([label])
        group.setData(0, QtUserRole, (NODE_GROUP, matter))
        group.setIcon(0, SHARED.theme.getIcon(icon))
        group.setFlags(Qt.ItemFlag.ItemIsEnabled)
        self.mdTree.addTopLevelItem(group)

        for page in pages:
            if page.get("matter") != matter:
                continue
            handle = page.get("handle", "")
            pageType = self._pageTypes.get(page.get("pageType", ""))
            name = pageType.label if pageType else page.get("pageType", handle)
            item = QTreeWidgetItem([name])
            item.setData(0, QtUserRole, (NODE_PAGE, handle))
            item.setIcon(0, SHARED.theme.getIcon("document"))
            group.addChild(item)

        group.setExpanded(True)

    def _addMetaGroup(self) -> None:
        """Add the metadata group and its entries to the tree."""
        group = QTreeWidgetItem([self.tr("Metadata")])
        group.setData(0, QtUserRole, (NODE_GROUP, "metadata"))
        group.setIcon(0, SHARED.theme.getIcon("cls_metadata"))
        group.setFlags(Qt.ItemFlag.ItemIsEnabled)
        self.mdTree.addTopLevelItem(group)

        book = QTreeWidgetItem([self.tr("Book")])
        book.setData(0, QtUserRole, (NODE_BOOK, "book"))
        book.setIcon(0, SHARED.theme.getIcon("cls_metadata"))
        group.addChild(book)

        if self._metadata is not None:
            for key in self._metadata.formats:
                label = FORMAT_LABELS.get(key, key.capitalize())
                item = QTreeWidgetItem([label])
                item.setData(0, QtUserRole, (NODE_FORMAT, key))
                item.setIcon(0, SHARED.theme.getIcon("document"))
                group.addChild(item)

        custom = QTreeWidgetItem([self.tr("Custom Fields")])
        custom.setData(0, QtUserRole, (NODE_CUSTOM, "custom"))
        custom.setIcon(0, SHARED.theme.getIcon("document"))
        group.addChild(custom)

        group.setExpanded(True)

    def _treeSelectionChanged(self, current: Optional[QTreeWidgetItem], previous: Optional[QTreeWidgetItem]) -> None:
        """Handle a change of the selected tree entry."""
        if self._loading:
            return

        # Save the entry that is being left
        self._saveChanges()

        self._currentPage = ""
        self._currentMeta = ""

        if current is None:
            self.mdStack.setCurrentWidget(self.infoLabel)
            self.tbRemove.setEnabled(False)
            return

        data = current.data(0, QtUserRole)
        if not isinstance(data, tuple) or len(data) != 2:
            self.mdStack.setCurrentWidget(self.infoLabel)
            self.tbRemove.setEnabled(False)
            return

        node, value = data
        if node == NODE_PAGE:
            self._showPage(value)
        elif node == NODE_BOOK:
            self._showBook()
        elif node == NODE_FORMAT:
            self._showFormat(value)
        elif node == NODE_CUSTOM:
            self._showCustom()
        else:
            self.mdStack.setCurrentWidget(self.infoLabel)

    def _showPage(self, handle: str) -> None:
        """Show the editor of a front or back matter page."""
        if self._manager is None:
            return
        page = self._manager.getPage(handle)
        if page is None:
            return

        self._currentPage = handle
        pageType = self._pageTypes.get(page.get("pageType", ""))
        fields = pageType.getEffectiveFields("print") if pageType else []
        self.pageEditor.setPage(pageType, fields, page)
        self.mdStack.setCurrentWidget(self.pageEditor)
        self.tbRemove.setEnabled(True)

    def _showBook(self) -> None:
        """Show the editor of the book metadata."""
        if self._metadata is None:
            return
        self._currentMeta = "book"
        self.metaEditor.setFields(self.tr("Book"), getBookFields(), self._metadata.book)
        self.mdStack.setCurrentWidget(self.metaEditor)
        self.tbRemove.setEnabled(False)

    def _showFormat(self, key: str) -> None:
        """Show the editor of a publication format."""
        if self._metadata is None:
            return
        self._currentMeta = f"format:{key}"
        values = self._metadata.formats.get(key, {})
        label = FORMAT_LABELS.get(key, key.capitalize())
        self.metaEditor.setFields(label, getFormatFields(key), values)
        self.mdStack.setCurrentWidget(self.metaEditor)
        self.tbRemove.setEnabled(False)

    def _showCustom(self) -> None:
        """Show the editor of the custom metadata fields."""
        if self._metadata is None:
            return
        self._currentMeta = "custom"
        self.metaEditor.setCustom(self._metadata.custom)
        self.mdStack.setCurrentWidget(self.metaEditor)
        self.tbRemove.setEnabled(False)

    def _saveChanges(self) -> None:
        """Write the current entry back to the project."""
        self.saveTimer.stop()

        if self._manager is not None and self._currentPage:
            page = self._manager.getPage(self._currentPage)
            if page is not None:
                fields = dict(page.get("fields", {}))
                fields.update(self.pageEditor.values())
                content = self.pageEditor.content()
                self._manager.updatePage(self._currentPage, fields=fields, content=content)
            return

        if self._metadata is not None and self._currentMeta:
            if self._currentMeta == "book":
                self._metadata.book.update(self.metaEditor.values())
            elif self._currentMeta.startswith("format:"):
                key = self._currentMeta.partition(":")[2]
                values = self._metadata.formats.setdefault(key, {})
                values.update(self.metaEditor.values())
            elif self._currentMeta == "custom":
                self._metadata.custom = self.metaEditor.customValues()
            else:  # pragma: no cover
                return
            if self._projectPath is not None:
                saveMetadata(self._projectPath, self._metadata)

    @pyqtSlot()
    def _showAddMenu(self) -> None:
        """Show the menu of page types that can be added."""
        if self._manager is None:
            return

        menu = QMenu(self)
        current = {page.get("pageType", "") for page in self._manager.getAllPages()}
        for matter, title in (("front", self.tr("Front Matter")), ("back", self.tr("Back Matter"))):
            entries = [
                (key, value)
                for key, value in sorted(self._pageTypes.items(), key=lambda kv: kv[1].order)
                if value.matter == matter and key not in current
            ]
            if not entries:
                continue
            subMenu = menu.addMenu(title)
            if subMenu is None:  # pragma: no cover
                continue
            for key, pageType in entries:
                action = subMenu.addAction(pageType.label)
                if action is None:  # pragma: no cover
                    continue
                action.setData(key)
                action.triggered.connect(self._addPage)
        if not menu.isEmpty():
            menu.exec(self.tbAdd.mapToGlobal(self.tbAdd.rect().bottomLeft()))

    @pyqtSlot()
    def _addPage(self) -> None:
        """Add a page of the selected type to the project."""
        if self._manager is None:
            return
        action = self.sender()
        if not isinstance(action, QAction):  # pragma: no cover
            return
        pageTypeId = action.data()
        pageType = self._pageTypes.get(pageTypeId)
        if pageType is None:  # pragma: no cover
            return

        handle = f"page-{pageTypeId}"
        if self._manager.getPage(handle) is not None:  # pragma: no cover
            return

        order = len(self._manager.getPagesByMatter(pageType.matter)) * 10
        self._manager.createPage(pageTypeId, handle, pageType.matter, order)
        self._buildTree()
        self._selectPage(handle)

    @pyqtSlot()
    def _removePage(self) -> None:
        """Remove the selected page from the project."""
        if self._manager is None or not self._currentPage:
            return
        self._saveChanges()
        handle = self._currentPage
        self._currentPage = ""
        self._manager.deletePage(handle)
        self._buildTree()
        self.mdStack.setCurrentWidget(self.infoLabel)
        self.tbRemove.setEnabled(False)

    def _selectPage(self, handle: str) -> None:
        """Select a page entry in the tree."""
        if self._selectNode(NODE_PAGE, handle):
            self._treeSelectionChanged(self.mdTree.currentItem(), None)

    def _selectMeta(self, key: str) -> None:
        """Select a metadata entry in the tree."""
        node = NODE_BOOK
        value = "book"
        if key.startswith("format:"):
            node = NODE_FORMAT
            value = key.partition(":")[2]
        elif key == "custom":
            node = NODE_CUSTOM
            value = "custom"
        if self._selectNode(node, value):
            self._treeSelectionChanged(self.mdTree.currentItem(), None)

    def _selectNode(self, node: str, value: str) -> bool:
        """Select a tree entry by its node type and value."""
        self._loading = True
        found = False
        iterator = QTreeWidgetItemIterator(self.mdTree)
        while (item := iterator.value()) is not None:
            data = item.data(0, QtUserRole)
            if isinstance(data, tuple) and len(data) == 2 and data[0] == node and data[1] == value:
                self.mdTree.setCurrentItem(item)
                found = True
                break
            iterator += 1
        self._loading = False
        return found


class _ValueForm(QWidget):
    """A form of labelled value editors."""

    valueChanged = pyqtSignal()

    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent=parent)

        self._layout = QFormLayout(self)
        self._layout.setContentsMargins(4, 4, 4, 4)
        self._layout.setSpacing(6)
        self._layout.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)

        self._fields: list[Union[MetaField, PageField]] = []
        self._editors: dict[str, QWidget] = {}
        self._types: dict[str, str] = {}
        self._loading = False

    def setFields(self, fields: Sequence[Union[MetaField, PageField]], values: dict[str, Any]) -> None:
        """Set the fields of the form and their values."""
        self.clear()
        self._fields = list(fields)
        self._loading = True
        for field in self._fields:
            editor = self._makeEditor(field.type, values.get(field.key))
            self._editors[field.key] = editor
            self._types[field.key] = field.type
            label = QLabel(field.label, self)
            if field.help:
                label.setToolTip(field.help)
                editor.setToolTip(field.help)
            self._layout.addRow(label, editor)
        self._loading = False
        self._layout.activate()

    def clear(self) -> None:
        """Remove all the fields of the form."""
        self._loading = True
        while self._layout.count():
            item = self._layout.takeAt(0)
            if item is None:  # pragma: no cover
                break
            widget = item.widget()
            if widget is not None:
                widget.setParent(None)
                widget.deleteLater()
        self._fields = []
        self._editors = {}
        self._types = {}
        self._loading = False

    def values(self) -> dict[str, Any]:
        """Return the current values of the form."""
        result = {}
        for key, editor in self._editors.items():
            result[key] = self._readValue(editor, self._types[key])
        return result

    ##
    #  Internal Functions
    ##

    def _makeEditor(self, fType: str, value: Any) -> QWidget:
        """Create the editor widget for a field type."""
        if fType == "textarea":
            editor = QPlainTextEdit(self)
            editor.setFixedHeight(70)
            editor.setPlainText(self._asText(value))
            editor.textChanged.connect(self._emitChanged)
            return editor
        elif fType == "boolean":
            editor = QCheckBox(self)
            editor.setChecked(bool(value))
            editor.toggled.connect(self._emitChanged)
            return editor
        elif fType == "json":
            editor = QPlainTextEdit(self)
            editor.setFixedHeight(70)
            editor.setPlainText(self._asJson(value))
            editor.textChanged.connect(self._emitChanged)
            return editor
        editor = QLineEdit(self)
        if fType == "list":
            editor.setText(", ".join(str(x) for x in value) if isinstance(value, list) else self._asText(value))
        else:
            editor.setText(self._asText(value))
        editor.textChanged.connect(self._emitChanged)
        return editor

    def _readValue(self, editor: QWidget, fType: str) -> Any:
        """Read the value of an editor widget."""
        if fType == "boolean":
            if isinstance(editor, QCheckBox):
                return editor.isChecked()
        elif fType == "textarea":
            if isinstance(editor, QPlainTextEdit):
                return editor.toPlainText()
        elif fType == "json":
            if isinstance(editor, QPlainTextEdit):
                text = editor.toPlainText().strip()
                if not text:
                    return {}
                try:
                    return json.loads(text)
                except ValueError:
                    return text
        elif fType == "number":
            if isinstance(editor, QLineEdit):
                text = editor.text().strip()
                if not text:
                    return None
                try:
                    number = float(text)
                except ValueError:
                    return None
                return int(number) if number.is_integer() else number
        elif fType == "list" and isinstance(editor, QLineEdit):
            return [x.strip() for x in editor.text().split(",") if x.strip()]
        if isinstance(editor, QLineEdit):
            return editor.text()
        return ""

    def _asText(self, value: Any) -> str:
        """Convert a value to a text string."""
        if value is None:
            return ""
        if isinstance(value, bool):
            return "true" if value else "false"
        return str(value)

    def _asJson(self, value: Any) -> str:
        """Convert a value to a JSON string."""
        if value is None:
            return ""
        if isinstance(value, str):
            return value
        try:
            return json.dumps(value, indent=2, sort_keys=True)
        except (TypeError, ValueError):  # pragma: no cover
            return str(value)

    @pyqtSlot()
    def _emitChanged(self) -> None:
        """Emit the changed signal when a value was edited."""
        if not self._loading:
            self.valueChanged.emit()


class _PageEditor(QWidget):
    """The editor of a single front or back matter page."""

    valueChanged = pyqtSignal()

    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent=parent)

        self.headerLabel = QLabel(self)
        self.headerLabel.setFont(SHARED.theme.guiFontB)
        self.headerLabel.setWordWrap(True)

        self.infoLabel = QLabel(self)
        self.infoLabel.setWordWrap(True)

        self.form = _ValueForm(self)
        self.form.valueChanged.connect(self.valueChanged)

        self.formScroll = QScrollArea(self)
        self.formScroll.setWidget(self.form)
        self.formScroll.setWidgetResizable(True)
        self.formScroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.formScroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.formScroll.setFrameShape(QFrame.Shape.NoFrame)
        self.formScroll.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)

        self.contentLabel = QLabel(self.tr("Content"), self)
        self.contentLabel.setFont(SHARED.theme.guiFontB)

        self.contentEdit = QPlainTextEdit(self)
        self.contentEdit.textChanged.connect(self._emitChanged)

        self.outerBox = QVBoxLayout()
        self.outerBox.addWidget(self.headerLabel)
        self.outerBox.addWidget(self.infoLabel)
        self.outerBox.addWidget(self.formScroll)
        self.outerBox.addWidget(self.contentLabel)
        self.outerBox.addWidget(self.contentEdit)
        self.outerBox.setContentsMargins(4, 4, 4, 4)
        self.outerBox.setSpacing(4)

        self.setLayout(self.outerBox)

    def setPage(self, pageType: Optional[PageType], fields: list[PageField], page: dict[str, Any]) -> None:
        """Set the page shown by the editor."""
        label = pageType.label if pageType else page.get("pageType", "")
        self.headerLabel.setText(label)

        info = self.tr("Page type: {0}").format(page.get("pageType", ""))
        if pageType is not None and pageType.requiredFor:
            info += self.tr(" | Required for: {0}").format(", ".join(pageType.requiredFor))
        self.infoLabel.setText(info)

        self.form.setFields(list(fields), dict(page.get("fields", {})))
        height = min(self.form.sizeHint().height(), 220)
        self.formScroll.setMinimumHeight(height)
        self.formScroll.setMaximumHeight(height)
        self.contentEdit.setPlainText(page.get("content", ""))

    def clear(self) -> None:
        """Clear the editor."""
        self.headerLabel.clear()
        self.infoLabel.clear()
        self.form.clear()
        self.contentEdit.clear()

    def values(self) -> dict[str, Any]:
        """Return the field values of the page."""
        return self.form.values()

    def content(self) -> str:
        """Return the content of the page."""
        return self.contentEdit.toPlainText()

    @pyqtSlot()
    def _emitChanged(self) -> None:
        """Emit the changed signal when the page was edited."""
        self.valueChanged.emit()


class _MetaEditor(QWidget):
    """The editor of the book metadata."""

    valueChanged = pyqtSignal()

    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent=parent)

        self.headerLabel = QLabel(self)
        self.headerLabel.setFont(SHARED.theme.guiFontB)

        self.form = _ValueForm(self)
        self.form.valueChanged.connect(self.valueChanged)

        self.formScroll = QScrollArea(self)
        self.formScroll.setWidget(self.form)
        self.formScroll.setWidgetResizable(True)
        self.formScroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.formScroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.formScroll.setFrameShape(QFrame.Shape.NoFrame)
        self.formScroll.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)

        self.customTable = QTableWidget(0, 2, self)
        self.customTable.setHorizontalHeaderLabels([self.tr("Key"), self.tr("Value")])
        if header := self.customTable.horizontalHeader():
            header.setStretchLastSection(True)
        self.customTable.itemChanged.connect(self._emitChanged)

        self.tbCustomAdd = NFlatIconButton(self, SHARED.theme.baseIconSize, "add:tool")
        self.tbCustomAdd.setToolTip(self.tr("Add Custom Field"))
        self.tbCustomAdd.clicked.connect(self._addCustomRow)

        self.tbCustomRemove = NFlatIconButton(self, SHARED.theme.baseIconSize, "remove:tool")
        self.tbCustomRemove.setToolTip(self.tr("Remove Custom Field"))
        self.tbCustomRemove.clicked.connect(self._removeCustomRow)

        self.customBar = QHBoxLayout()
        self.customBar.addWidget(self.tbCustomAdd)
        self.customBar.addWidget(self.tbCustomRemove)
        self.customBar.addStretch(1)

        self.customBox = QVBoxLayout()
        self.customBox.addLayout(self.customBar)
        self.customBox.addWidget(self.customTable)
        self.customBox.setContentsMargins(0, 0, 0, 0)
        self.customBox.setSpacing(4)

        self.customWidget = QWidget(self)
        self.customWidget.setLayout(self.customBox)

        self.outerBox = QVBoxLayout()
        self.outerBox.addWidget(self.headerLabel)
        self.outerBox.addWidget(self.formScroll)
        self.outerBox.addWidget(self.customWidget)
        self.outerBox.setContentsMargins(4, 4, 4, 4)
        self.outerBox.setSpacing(4)

        self.setLayout(self.outerBox)

        self.customWidget.setVisible(False)
        self.formScroll.setVisible(True)

    def setFields(self, label: str, fields: list[MetaField], values: dict[str, Any]) -> None:
        """Set the metadata fields shown by the editor."""
        self.headerLabel.setText(label)
        self.customWidget.setVisible(False)
        self.formScroll.setVisible(True)
        self.form.setFields(fields, values)

    def setCustom(self, values: dict[str, Any]) -> None:
        """Set the custom metadata fields shown by the editor."""
        self.headerLabel.setText(self.tr("Custom Fields"))
        self.formScroll.setVisible(False)
        self.customWidget.setVisible(True)
        self.customTable.blockSignals(True)
        self.customTable.setRowCount(0)
        for key, value in values.items():
            row = self.customTable.rowCount()
            self.customTable.insertRow(row)
            self.customTable.setItem(row, 0, QTableWidgetItem(str(key)))
            self.customTable.setItem(row, 1, QTableWidgetItem(self._asText(value)))
        self.customTable.blockSignals(False)

    def clear(self) -> None:
        """Clear the editor."""
        self.headerLabel.clear()
        self.form.clear()
        self.customTable.setRowCount(0)

    def values(self) -> dict[str, Any]:
        """Return the field values of the editor."""
        return self.form.values()

    def customValues(self) -> dict[str, Any]:
        """Return the custom field values of the editor."""
        result = {}
        for row in range(self.customTable.rowCount()):
            keyItem = self.customTable.item(row, 0)
            valueItem = self.customTable.item(row, 1)
            if keyItem is None:
                continue
            key = keyItem.text().strip()
            if not key:
                continue
            result[key] = valueItem.text() if valueItem is not None else ""
        return result

    ##
    #  Internal Functions
    ##

    def _asText(self, value: Any) -> str:
        """Convert a value to a text string."""
        if value is None:
            return ""
        if isinstance(value, bool):
            return "true" if value else "false"
        if isinstance(value, (dict, list)):
            try:
                return json.dumps(value, indent=2, sort_keys=True)
            except (TypeError, ValueError):  # pragma: no cover
                return str(value)
        return str(value)

    @pyqtSlot()
    def _addCustomRow(self) -> None:
        """Add a row to the custom fields table."""
        row = self.customTable.rowCount()
        self.customTable.insertRow(row)
        self.customTable.setItem(row, 0, QTableWidgetItem(""))
        self.customTable.setItem(row, 1, QTableWidgetItem(""))
        self.customTable.editItem(self.customTable.item(row, 0))

    @pyqtSlot()
    def _removeCustomRow(self) -> None:
        """Remove the selected row from the custom fields table."""
        row = self.customTable.currentRow()
        if row >= 0:
            self.customTable.removeRow(row)

    @pyqtSlot()
    def _emitChanged(self) -> None:
        """Emit the changed signal when a value was edited."""
        self.valueChanged.emit()
