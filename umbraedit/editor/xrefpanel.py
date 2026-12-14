"""
UmbraEdit - Cross Reference Panel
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

import logging

from typing import TYPE_CHECKING

from PyQt6.QtCore import QSize, Qt, pyqtSignal, pyqtSlot
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from umbraedit import SHARED
from umbraedit.enum import nwDocMode
from umbraedit.extensions.modified import NFlatIconButton

if TYPE_CHECKING:
    from umbraedit.core.project import NWProject

logger = logging.getLogger(__name__)


class CrossReferenceTable(QTableWidget):
    """Table widget for displaying cross-references."""

    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent)

        self.setColumnCount(4)
        self.setHorizontalHeaderLabels([
            self.tr("Type"),
            self.tr("Reference"),
            self.tr("Document"),
            self.tr("Context"),
        ])

        header = self.horizontalHeader()
        if header:
            header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
            header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
            header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
            header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)

        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.setAlternatingRowColors(True)
        self.setShowGrid(False)
        vheader = self.verticalHeader()
        if vheader:
            vheader.setVisible(False)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)

        # Store handle data in UserRole
        self.itemChanged.connect(self._onItemChanged)

    def addReference(
        self, refType: str, reference: str, document: str, context: str, handle: str = "", headingKey: str = ""
    ) -> None:
        """Add a reference row to the table."""
        row = self.rowCount()
        self.insertRow(row)

        typeItem = QTableWidgetItem(refType)
        typeItem.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        typeItem.setData(Qt.ItemDataRole.UserRole, handle)  # Store the target handle
        self.setItem(row, 0, typeItem)

        refItem = QTableWidgetItem(reference)
        refItem.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        refItem.setData(Qt.ItemDataRole.UserRole, reference)  # Store reference name
        self.setItem(row, 1, refItem)

        docItem = QTableWidgetItem(document)
        docItem.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.setItem(row, 2, docItem)

        ctxItem = QTableWidgetItem(context)
        ctxItem.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        ctxItem.setData(Qt.ItemDataRole.UserRole, headingKey)  # Store the heading key
        self.setItem(row, 3, ctxItem)

    def clearReferences(self) -> None:
        """Clear all references from the table."""
        self.setRowCount(0)

    def updateTheme(self) -> None:
        """Update the table theme."""
        # Table theme is handled by stylesheet

    def _onItemChanged(self, item: QTableWidgetItem) -> None:
        """Handle item changes."""


class CrossReferencePanel(QWidget):
    """Panel for displaying and managing cross-references."""

    openDocumentRequest = pyqtSignal(str, int, str, bool)

    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent)

        self._project = None  # type: ignore
        self._currentHandle = ""

        self._setupUi()

    def _setupUi(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        # Header
        headerLayout = QHBoxLayout()
        headerLayout.setContentsMargins(4, 4, 4, 4)

        self.titleLabel = QLabel(self.tr("Cross-References"))
        self.titleLabel.setStyleSheet("font-weight: bold; font-size: 12pt;")
        headerLayout.addWidget(self.titleLabel)

        headerLayout.addStretch()

        self.refreshBtn = NFlatIconButton(self, QSize(16, 16), "refresh:action")
        self.refreshBtn.setToolTip(self.tr("Refresh references"))
        self.refreshBtn.clicked.connect(self._refreshReferences)
        headerLayout.addWidget(self.refreshBtn)

        self.insertRefBtn = NFlatIconButton(self, QSize(16, 16), "document_add:add")
        self.insertRefBtn.setToolTip(self.tr("Insert cross-reference"))
        self.insertRefBtn.clicked.connect(self._showInsertDialog)
        headerLayout.addWidget(self.insertRefBtn)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        layout.addLayout(headerLayout)

        # Splitter for incoming/outgoing references
        self.splitter = QSplitter(Qt.Orientation.Vertical)

        # Outgoing references (references from this document)
        self.outgoingWidget = QWidget()
        outgoingLayout = QVBoxLayout(self.outgoingWidget)
        outgoingLayout.setContentsMargins(0, 0, 0, 0)

        self.outgoingLabel = QLabel(self.tr("References from this document"))
        self.outgoingLabel.setStyleSheet("font-weight: bold;")
        outgoingLayout.addWidget(self.outgoingLabel)

        self.outgoingTable = CrossReferenceTable(self)
        self.outgoingTable.itemDoubleClicked.connect(self._onReferenceDoubleClicked)
        outgoingLayout.addWidget(self.outgoingTable)

        self.splitter.addWidget(self.outgoingWidget)

        # Incoming references (references to this document)
        self.incomingWidget = QWidget()
        incomingLayout = QVBoxLayout(self.incomingWidget)
        incomingLayout.setContentsMargins(0, 0, 0, 0)

        self.incomingLabel = QLabel(self.tr("References to this document"))
        self.incomingLabel.setStyleSheet("font-weight: bold;")
        incomingLayout.addWidget(self.incomingLabel)

        self.incomingTable = CrossReferenceTable(self)
        self.incomingTable.itemDoubleClicked.connect(self._onReferenceDoubleClicked)
        incomingLayout.addWidget(self.incomingTable)

        self.splitter.addWidget(self.outgoingWidget)
        self.splitter.addWidget(self.incomingWidget)

        self.splitter.setSizes([200, 200])
        layout.addWidget(self.splitter)

    def setProject(self, project: NWProject) -> None:
        """Set the project for this panel."""
        self._project = project

    def setDocument(self, tHandle: str) -> None:
        """Set the current document and refresh references."""
        self._currentHandle = tHandle
        self._refreshReferences()

    def _refreshReferences(self) -> None:
        """Refresh the cross-reference tables."""
        if not hasattr(self, "_project") or not self._project or not hasattr(self, "_currentHandle"):
            return

        tHandle = self._currentHandle
        if not tHandle:
            self.outgoingTable.clearReferences()
            self.incomingTable.clearReferences()
            return

        # Get outgoing references (references from this document)
        self.outgoingTable.clearReferences()
        outgoingRefs = self._getOutgoingReferences(tHandle)
        for ref in outgoingRefs:
            self.outgoingTable.addReference(
                ref["type"],
                ref["reference"],
                ref["document"],
                ref["context"],
                ref.get("handle", ""),
                ref.get("headingKey", ""),
            )

        # Get incoming references (references to this document)
        self.incomingTable.clearReferences()
        incomingRefs = self._getIncomingReferences(tHandle)
        for ref in incomingRefs:
            self.incomingTable.addReference(
                ref["type"],
                ref["reference"],
                ref["document"],
                ref["context"],
                ref.get("handle", ""),
                ref.get("headingKey", ""),
            )

    def _getOutgoingReferences(self, tHandle: str) -> list[dict]:
        """Get outgoing references from a document."""
        refs = []
        index = SHARED.project.index

        # Get the document's index node
        node = index.getItemData(tHandle)
        if not node:
            return []

        # Iterate through all headings and their references
        for heading in node.values():  # type: ignore[attr-defined]
            for refType, refKeys in heading.references.items():
                for ref in refKeys:
                    # Get the referenced item's info
                    tagInfo = index.getSingleTag(ref)
                    if not tagInfo[0] or tagInfo[2] is None:
                        continue

                    refHandle = tagInfo[2].handle
                    if not refHandle:
                        continue

                    refItem = SHARED.project.tree.get(refHandle, None)
                    if not refItem:
                        continue

                    # Get the document containing the reference
                    docHandle = node.handle  # type: ignore[attr-defined]
                    docItem = SHARED.project.tree.get(docHandle, None)
                    docTitle = docItem.itemName if docItem else ""

                    # Get context (heading title)
                    context = heading.title

                    refs.append({
                        "type": self._getRefTypeLabel(refType),
                        "reference": refItem.itemName,  # type: ignore[union-attr]
                        "document": docTitle,
                        "context": context,
                        "handle": refHandle,
                        "headingKey": heading.key,
                    })

        return refs

    def _getIncomingReferences(self, tHandle: str) -> list[dict]:
        """Get incoming references to a document."""
        refs = []
        index = SHARED.project.index

        # Get this document's tag from its first heading
        docTag = None
        node = SHARED.project.index.getItemData(tHandle)
        if node:
            for heading in node.values():  # type: ignore[attr-defined]
                if heading.tag:
                    docTag = heading.tag
                    break

        if not docTag:
            return []

        # Search all documents for references to this document's tag
        for ref_tHandle, _, heading in index.iterAllHeaders():  # type: ignore[attr-defined]
            for refType, refs in heading.references.items():
                if tHandle in refs or (hasattr(heading, "tag") and heading.tag == docTag):
                    # Found a reference to this document
                    docHandle = ref_tHandle
                    docItem = SHARED.project.tree.get(docHandle, None)
                    docTitle = docItem.itemName if docItem else ""

                    for ref in refs:
                        tagInfo = index.getSingleTag(ref)
                        if not tagInfo[0] or tagInfo[2] is None:
                            continue
                        refHandle = tagInfo[2].handle
                        if not refHandle:
                            continue
                        refItem = SHARED.project.tree.get(refHandle, None)

                        refs.append({
                            "type": self._getRefTypeLabel(refType),
                            "reference": refItem.itemName if refItem else ref,
                            "document": docTitle,
                            "context": heading.title,
                            "handle": docHandle,
                            "headingKey": heading.key,
                        })

        return refs

    def _getRefTypeLabel(self, refType: str) -> str:
        """Get a human-readable label for a reference type."""
        typeMap = {
            "@char": self.tr("Character"),
            "@speaker": self.tr("Speaker"),
            "@alias": self.tr("Alias"),
            "@pov": self.tr("POV Character"),
            "@focus": self.tr("Focus Character"),
            "@location": self.tr("Location"),
            "@object": self.tr("Object"),
            "@entity": self.tr("Entity"),
            "@plot": self.tr("Plot"),
            "@time": self.tr("Timeline"),
            "@custom": self.tr("Custom"),
            "@tag": self.tr("Tag"),
            "@mention": self.tr("Mention"),
        }
        return typeMap.get(refType, refType)

    @pyqtSlot(QTableWidgetItem)
    def _onReferenceDoubleClicked(self, item: QTableWidgetItem) -> None:
        """Handle double-click on a reference."""
        table = item.tableWidget()
        if table is None:
            return
        row = item.row()

        # The handle is stored on the first column, the heading key on the last
        typeItem = table.item(row, 0)
        ctxItem = table.item(row, 3)
        if typeItem is None:
            return

        tHandle = str(typeItem.data(Qt.ItemDataRole.UserRole) or "")
        if not tHandle:
            return

        sTitle = str(ctxItem.data(Qt.ItemDataRole.UserRole) or "") if ctxItem else ""

        self.openDocumentRequest.emit(tHandle, nwDocMode.VIEW, sTitle, True)

    def _showInsertDialog(self) -> None:
        """Show dialog to insert a cross-reference."""
        # TODO: Implement insert dialog

    def updateTheme(self) -> None:
        """Update the panel theme."""
        self.outgoingTable.updateTheme()
        self.incomingTable.updateTheme()
