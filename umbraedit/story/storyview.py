"""
UmbraEdit - GUI Story View
============================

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
Changes: The timeline, relationship map and heatmap views add the event, time scale and edge handlers
they connect to, and the settings objects are updated through their public API.
"""  # noqa

from __future__ import annotations

import csv
import logging
import math

from enum import Enum
from typing import TYPE_CHECKING, Optional

from PyQt6.QtCore import QPoint, Qt, pyqtSignal, pyqtSlot
from PyQt6.QtGui import QColor, QPainter, QPen
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QCompleter,
    QFileDialog,
    QFrame,
    QGraphicsEllipseItem,
    QGraphicsItem,
    QGraphicsLineItem,
    QGraphicsScene,
    QGraphicsTextItem,
    QGraphicsView,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from umbraedit import CONFIG, SHARED
from umbraedit.common import formatFileFilter
from umbraedit.constants import nwKeyWords, nwLabels, nwStats, trConst, trLabel, trStats
from umbraedit.enum import nwItemClass, nwStdLabel
from umbraedit.extensions.configlayout import NColorLabel
from umbraedit.extensions.modified import NComboBox, NIconButton, NPushButton
from umbraedit.extensions.novelselector import NovelSelector
from umbraedit.extensions.tabwidget import NTabWidget
from umbraedit.story.outline import (
    GuiBeatSheetSettings,
    GuiCharacterArcSettings,
    GuiConflictDetectorSettings,
    GuiPlotBoardSettings,
    GuiPlotThreadHeatmapSettings,
    GuiRelationshipMapSettings,
    GuiStoryBibleSettings,
    GuiStoryOutlineView,
    GuiTimelineSettings,
    _PlotBoardColumn,
)
from umbraedit.story.storysettings import (
    BeatSheetViewSettings,
    CharacterArcViewSettings,
    ConflictDetectorViewSettings,
    OutlineViewSettings,
    PlotBoardViewSettings,
    PlotThreadHeatmapViewSettings,
    RelationshipMapViewSettings,
    StoryBibleViewSettings,
    StoryViewCollection,
    StoryViewSettings,
    TimelineViewSettings,
)
from umbraedit.story.storyviewbase import GuiStorySettingsBase, GuiStoryViewBase

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable

    from umbraedit.enum import nwChange
else:
    from umbraedit.enum import nwChange

logger = logging.getLogger(__name__)


class GuiBeatSheetView(GuiStoryViewBase):
    """GUI: Beat Sheet View.

    Displays the Save the Cat 15 beats with progress tracking, scene links, and subplot management.
    """

    def __init__(self, parent: QWidget, settings: BeatSheetViewSettings) -> None:
        super().__init__(parent, settings)

        self._settings = settings

        # Tab widget for Beats and Subplots
        self._tabs = QTabWidget(self)
        self._tabs.setTabsClosable(False)
        self._tabs.setMovable(False)

        # Beats tab
        self._beatsWidget = QWidget()
        self._beatsLayout = QVBoxLayout(self._beatsWidget)
        self._beatsLayout.setContentsMargins(0, 0, 0, 0)

        self._tree = QTreeWidget(self)
        self._tree.setHeaderLabels([
            self.tr("#"),
            self.tr("Beat"),
            self.tr("Status"),
            self.tr("Progress"),
            self.tr("Linked Scenes"),
            self.tr("Notes"),
        ])
        self._tree.setColumnWidth(0, 40)
        self._tree.setColumnWidth(1, 200)
        self._tree.setColumnWidth(2, 100)
        self._tree.setColumnWidth(3, 100)
        self._tree.setColumnWidth(4, 200)
        self._tree.setIndentation(0)
        self._tree.setRootIsDecorated(False)
        self._tree.setAlternatingRowColors(True)
        self._tree.setSelectionBehavior(QTreeWidget.SelectionBehavior.SelectRows)
        self._tree.setSelectionMode(QTreeWidget.SelectionMode.SingleSelection)
        self._tree.itemDoubleClicked.connect(self._onItemDoubleClicked)
        self._tree.itemChanged.connect(self._onItemChanged)

        # Context menu
        self._tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self._tree.customContextMenuRequested.connect(self._showContextMenu)

        # Beats toolbar
        self._beatsToolbar = QHBoxLayout()
        self._btnRefresh = NPushButton(self, self.tr("Refresh"), SHARED.theme.toolButtonIconSize, "refresh:change")
        self._btnRefresh.clicked.connect(self._refreshBeats)
        self._btnAddScene = NPushButton(self, self.tr("Link Scene"), SHARED.theme.toolButtonIconSize, "link:add")
        self._btnAddScene.clicked.connect(self._linkScene)
        self._btnRemoveLink = NPushButton(self, self.tr("Remove Link"), SHARED.theme.toolButtonIconSize, "link:remove")
        self._btnRemoveLink.clicked.connect(self._removeSceneLink)
        self._beatsToolbar.addWidget(self._btnRefresh)
        self._beatsToolbar.addWidget(self._btnAddScene)
        self._beatsToolbar.addWidget(self._btnRemoveLink)
        self._beatsToolbar.addStretch(1)

        self._beatsLayout.addLayout(self._beatsToolbar)
        self._beatsLayout.addWidget(self._tree, 1)

        # Subplots tab
        self._subplotsWidget = QWidget()
        self._subplotsLayout = QVBoxLayout(self._subplotsWidget)
        self._subplotsLayout.setContentsMargins(0, 0, 0, 0)

        self._subplotsTree = QTreeWidget(self)
        self._subplotsTree.setHeaderLabels([
            self.tr("Subplot"),
            self.tr("Status"),
            self.tr("Characters"),
            self.tr("Beats"),
            self.tr("Description"),
        ])
        self._subplotsTree.setColumnWidth(0, 180)
        self._subplotsTree.setColumnWidth(1, 100)
        self._subplotsTree.setColumnWidth(2, 150)
        self._subplotsTree.setColumnWidth(3, 80)
        self._subplotsTree.setIndentation(0)
        self._subplotsTree.setRootIsDecorated(False)
        self._subplotsTree.setAlternatingRowColors(True)
        self._subplotsTree.setSelectionBehavior(QTreeWidget.SelectionBehavior.SelectRows)
        self._subplotsTree.setSelectionMode(QTreeWidget.SelectionMode.SingleSelection)
        self._subplotsTree.itemDoubleClicked.connect(self._onSubplotDoubleClicked)
        self._subplotsTree.itemChanged.connect(self._onSubplotChanged)

        # Subplots toolbar
        self._subplotsToolbar = QHBoxLayout()
        self._btnRefreshSubplots = NPushButton(
            self, self.tr("Refresh"), SHARED.theme.toolButtonIconSize, "refresh:change"
        )
        self._btnRefreshSubplots.clicked.connect(self._refreshSubplots)
        self._btnAddSubplot = NPushButton(self, self.tr("Add Subplot"), SHARED.theme.toolButtonIconSize, "add:add")
        self._btnAddSubplot.clicked.connect(self._addSubplot)
        self._btnRemoveSubplot = NPushButton(
            self, self.tr("Remove Subplot"), SHARED.theme.toolButtonIconSize, "remove:remove"
        )
        self._btnRemoveSubplot.clicked.connect(self._removeSubplot)
        self._subplotsToolbar.addWidget(self._btnRefreshSubplots)
        self._subplotsToolbar.addWidget(self._btnAddSubplot)
        self._subplotsToolbar.addWidget(self._btnRemoveSubplot)
        self._subplotsToolbar.addStretch(1)

        self._subplotsLayout.addLayout(self._subplotsToolbar)
        self._subplotsLayout.addWidget(self._subplotsTree, 1)

        # Add tabs
        self._tabs.addTab(self._beatsWidget, self.tr("Beats"))
        self._tabs.addTab(self._subplotsWidget, self.tr("Subplots"))

        # Assemble
        self.outerBox.addWidget(self._tabs, 1)

        self._refreshBeats()
        self._refreshSubplots()

    def settingsDialog(self) -> type[GuiStorySettingsBase]:
        """Return the settings dialog class of the view."""
        return GuiBeatSheetSettings

    def refresh(self, rootHandle: Optional[str], force: bool = False) -> None:
        """Refresh the beat sheet content."""
        self._refreshBeats()
        self._refreshSubplots()

    def saveViewState(self) -> None:
        """Save the view state to the settings object."""
        # Could save column widths, etc.

    def _refreshBeats(self) -> None:
        """Refresh the beat list from settings."""
        self._tree.blockSignals(True)
        self._tree.clear()

        beats = self._settings.beats
        for beat in beats:
            item = QTreeWidgetItem()
            item.setText(0, beat.get("number", ""))
            item.setText(1, beat.get("title", ""))

            status = beat.get("status", "planned")
            statusLabel = self._getStatusLabel(status)
            item.setText(2, statusLabel)
            item.setData(2, Qt.ItemDataRole.UserRole, status)

            progress = beat.get("progress", 0)
            item.setText(3, f"{progress}%")

            sceneLinks = beat.get("sceneLinks", [])
            item.setText(4, ", ".join(sceneLinks) if sceneLinks else "—")
            item.setData(4, Qt.ItemDataRole.UserRole, sceneLinks)

            notes = beat.get("notes", "")
            item.setText(5, notes[:50] + "..." if len(notes) > 50 else notes)
            item.setData(5, Qt.ItemDataRole.UserRole, notes)

            # Store beat index
            item.setData(0, Qt.ItemDataRole.UserRole, beat.get("number", ""))

            # Color code by status
            if status == "done":
                item.setBackground(2, QColor(144, 238, 144))  # Light green
            elif status == "in-progress":
                item.setBackground(2, QColor(255, 255, 153))  # Light yellow
            else:
                item.setBackground(2, QColor(255, 255, 255))  # White

            self._tree.addTopLevelItem(item)

        self._tree.blockSignals(False)

    def _getStatusLabel(self, status: str) -> str:
        """Get localized status label."""
        labels = {
            "planned": self.tr("Planned"),
            "in-progress": self.tr("In Progress"),
            "done": self.tr("Done"),
        }
        return labels.get(status, status)

    def _onItemDoubleClicked(self, item: QTreeWidgetItem, column: int) -> None:
        """Handle double click on beat item."""
        if column == 2:  # Status column - cycle status
            self._cycleStatus(item)
        elif column == 3:  # Progress column - edit progress
            self._editProgress(item)
        elif column == 5:  # Notes column - edit notes
            self._editNotes(item)

    def _onItemChanged(self, item: QTreeWidgetItem, column: int) -> None:
        """Handle item change (e.g., inline edit)."""
        beatNum = item.data(0, Qt.ItemDataRole.UserRole)
        if not beatNum:
            return

        beats = self._settings.beats
        beatIndex = int(beatNum) - 1
        if 0 <= beatIndex < len(beats):
            if column == 5:  # Notes
                beats[beatIndex]["notes"] = item.text(5)
                self._settings.setBeats(beats)
            elif column == 4:  # Scene links (text edit)
                beats[beatIndex]["sceneLinks"] = [s.strip() for s in item.text(4).split(",") if s.strip()]
                self._settings.setBeats(beats)

    def _cycleStatus(self, item: QTreeWidgetItem) -> None:
        """Cycle through beat statuses."""
        beatNum = item.data(0, Qt.ItemDataRole.UserRole)
        if not beatNum:
            return

        beats = self._settings.beats
        beatIndex = int(beatNum) - 1
        if 0 <= beatIndex < len(beats):
            current = beats[beatIndex].get("status", "planned")
            nextStatus = {"planned": "in-progress", "in-progress": "done", "done": "planned"}
            beats[beatIndex]["status"] = nextStatus.get(current, "planned")
            self._settings.setBeats(beats)
            self._refreshBeats()

    def _editProgress(self, item: QTreeWidgetItem) -> None:
        """Edit beat progress."""
        # Could open a dialog or use spinbox

    def _editNotes(self, item: QTreeWidgetItem) -> None:
        """Edit beat notes."""
        # Could open a dialog

    def _refreshSubplots(self) -> None:
        """Refresh the subplot list from settings."""
        self._subplotsTree.blockSignals(True)
        self._subplotsTree.clear()

        subplots = self._settings.subplots
        for i, subplot in enumerate(subplots):
            item = QTreeWidgetItem()
            item.setText(0, subplot.get("name", ""))

            status = subplot.get("status", "active")
            statusLabel = self._getSubplotStatusLabel(status)
            item.setText(1, statusLabel)
            item.setData(1, Qt.ItemDataRole.UserRole, status)

            characters = subplot.get("characters", [])
            item.setText(2, ", ".join(characters) if characters else "—")

            beats = subplot.get("beats", [])
            item.setText(3, ", ".join(str(b) for b in beats) if beats else "—")

            description = subplot.get("description", "")
            item.setText(4, description[:50] + "..." if len(description) > 50 else description)
            item.setData(4, Qt.ItemDataRole.UserRole, description)

            # Store subplot index
            item.setData(0, Qt.ItemDataRole.UserRole, i)

            # Color code by status
            if status == "completed":
                item.setBackground(1, QColor(144, 238, 144))  # Light green
            elif status == "dropped":
                item.setBackground(1, QColor(255, 182, 193))  # Light pink
            else:
                item.setBackground(1, QColor(255, 255, 255))  # White

            self._subplotsTree.addTopLevelItem(item)

        self._subplotsTree.blockSignals(False)

    def _getSubplotStatusLabel(self, status: str) -> str:
        """Get localized subplot status label."""
        labels = {
            "active": self.tr("Active"),
            "completed": self.tr("Completed"),
            "dropped": self.tr("Dropped"),
        }
        return labels.get(status, status)

    def _onSubplotDoubleClicked(self, item: QTreeWidgetItem, column: int) -> None:
        """Handle double click on subplot item."""
        if column == 1:  # Status column - cycle status
            self._cycleSubplotStatus(item)
        elif column == 2:  # Characters column
            self._editSubplotCharacters(item)
        elif column == 3:  # Beats column
            self._editSubplotBeats(item)
        elif column == 4:  # Description column
            self._editSubplotDescription(item)

    def _onSubplotChanged(self, item: QTreeWidgetItem, column: int) -> None:
        """Handle subplot item change (e.g., inline edit)."""
        subplotIndex = item.data(0, Qt.ItemDataRole.UserRole)
        if subplotIndex is None:
            return

        subplots = self._settings.subplots
        if 0 <= subplotIndex < len(subplots):
            if column == 0:  # Name
                subplots[subplotIndex]["name"] = item.text(0)
                self._settings.setSubplots(subplots)
            elif column == 4:  # Description
                subplots[subplotIndex]["description"] = item.text(4)
                self._settings.setSubplots(subplots)

    def _cycleSubplotStatus(self, item: QTreeWidgetItem) -> None:
        """Cycle through subplot statuses."""
        subplotIndex = item.data(0, Qt.ItemDataRole.UserRole)
        if subplotIndex is None:
            return

        subplots = self._settings.subplots
        if 0 <= subplotIndex < len(subplots):
            current = subplots[subplotIndex].get("status", "active")
            nextStatus = {"active": "completed", "completed": "dropped", "dropped": "active"}
            subplots[subplotIndex]["status"] = nextStatus.get(current, "active")
            self._settings.setSubplots(subplots)
            self._refreshSubplots()

    def _editSubplotCharacters(self, item: QTreeWidgetItem) -> None:
        """Edit subplot characters."""
        # Could open a dialog with character selector

    def _editSubplotBeats(self, item: QTreeWidgetItem) -> None:
        """Edit subplot beat associations."""
        # Could open a dialog with beat selector

    def _editSubplotDescription(self, item: QTreeWidgetItem) -> None:
        """Edit subplot description."""
        # Could open a dialog

    def _addSubplot(self) -> None:
        """Add a new subplot."""
        subplots = self._settings.subplots
        subplots.append({
            "name": self.tr("New Subplot"),
            "description": "",
            "color": "#3498db",
            "characters": [],
            "beats": [],
            "status": "active",
        })
        self._settings.setSubplots(subplots)
        self._refreshSubplots()

    def _removeSubplot(self) -> None:
        """Remove selected subplot."""
        current = self._subplotsTree.currentItem()
        if current:
            subplotIndex = current.data(0, Qt.ItemDataRole.UserRole)
            if subplotIndex is not None:
                subplots = self._settings.subplots
                if 0 <= subplotIndex < len(subplots):
                    subplots.pop(subplotIndex)
                    self._settings.setSubplots(subplots)
                    self._refreshSubplots()

    def _linkScene(self) -> None:
        """Link a scene to the selected beat."""
        # Open document selector

    def _removeSceneLink(self) -> None:
        """Remove scene link from selected beat."""
        current = self._tree.currentItem()
        if current:
            beatNum = current.data(0, Qt.ItemDataRole.UserRole)
            if beatNum:
                beats = self._settings.beats
                beatIndex = int(beatNum) - 1
                if 0 <= beatIndex < len(beats):
                    beats[beatIndex]["sceneLinks"] = []
                    self._settings.setBeats(beats)
                    self._refreshBeats()

    def _showContextMenu(self, pos: QPoint) -> None:
        """Show context menu for beat items."""
        # Could add context menu for more actions

    def indexHasAppeared(self) -> None:
        """Handle index availability."""
        self._refreshBeats()
        self._refreshSubplots()

    def indexWasCleared(self) -> None:
        """Handle index clearing."""

    def updateChangedTags(self, tagKeys: set[str]) -> None:
        """Handle tag changes."""

    def onProjectItemChanged(self, tHandle: str, change: nwChange) -> None:
        """Handle project item changes."""

    def openProjectTasks(self) -> None:
        """Run open project tasks."""
        self._refreshBeats()
        self._refreshSubplots()

    def closeProjectTasks(self) -> None:
        """Run close project tasks."""


class GuiPlotBoardView(GuiStoryViewBase):
    """GUI: Plot Board View.

    Kanban-style board for tracking story elements through stages.
    """

    def __init__(self, parent: QWidget, settings: PlotBoardViewSettings) -> None:
        super().__init__(parent, settings)

        self._settings = settings
        self._columns: list[_PlotBoardColumn] = []

        # Main layout with scroll area for horizontal scrolling
        self._scrollArea = QScrollArea(self)
        self._scrollArea.setWidgetResizable(True)
        self._scrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self._scrollArea.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._scrollArea.setFrameStyle(QFrame.Shape.NoFrame)

        self._container = QWidget()
        self._containerLayout = QHBoxLayout(self._container)
        self._containerLayout.setContentsMargins(8, 8, 8, 8)
        self._containerLayout.setSpacing(8)
        self._containerLayout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)

        self._scrollArea.setWidget(self._container)

        # Toolbar
        self._toolbar = QHBoxLayout()
        self._btnRefresh = NPushButton(self, self.tr("Refresh"), SHARED.theme.toolButtonIconSize, "refresh:change")
        self._btnRefresh.clicked.connect(self._refreshBoard)
        self._btnAddColumn = NPushButton(self, self.tr("Add Column"), SHARED.theme.toolButtonIconSize, "add:add")
        self._btnAddColumn.clicked.connect(self._addColumn)
        self._toolbar.addWidget(self._btnRefresh)
        self._toolbar.addWidget(self._btnAddColumn)
        self._toolbar.addStretch(1)

        # Assemble
        self.outerBox.addLayout(self._toolbar)
        self.outerBox.addWidget(self._scrollArea, 1)

        self._refreshBoard()

    def settingsDialog(self) -> type[GuiStorySettingsBase]:
        """Return the settings dialog class of the view."""
        return GuiPlotBoardSettings

    def refresh(self, rootHandle: Optional[str], force: bool = False) -> None:
        """Refresh the plot board content."""
        self._refreshBoard()

    def saveViewState(self) -> None:
        """Save the view state to the settings object."""
        # Could save column widths, etc.

    def _refreshBoard(self) -> None:
        """Refresh the plot board from settings."""
        # Clear existing columns
        for column in self._columns:
            column.widget.setParent(None)
        self._columns.clear()

        # Recreate columns from settings
        for colData in self._settings.columns:
            column = _PlotBoardColumn(self._container, colData, self._settings)
            self._containerLayout.addWidget(column.widget)
            self._columns.append(column)

        # Add stretch at the end
        self._containerLayout.addStretch(1)

    def _addColumn(self) -> None:
        """Add a new column to the board."""
        newCol = {
            "key": f"custom_{len(self._settings.columns)}",
            "title": self.tr("New Column"),
            "items": [],
        }
        self._settings.columns.append(newCol)
        self._settings.markChanged()
        self._refreshBoard()

    def indexHasAppeared(self) -> None:
        """Handle index availability."""

    def indexWasCleared(self) -> None:
        """Handle index clearing."""

    def updateChangedTags(self, tagKeys: set[str]) -> None:
        """Handle tag changes."""

    def onProjectItemChanged(self, tHandle: str, change: nwChange) -> None:
        """Handle project item changes."""

    def openProjectTasks(self) -> None:
        """Run open project tasks."""

    def closeProjectTasks(self) -> None:
        """Run close project tasks."""


class GuiTimelineView(GuiStoryViewBase):
    """GUI: Timeline View.

    Grid-based timeline with parallel tracks for events, characters, and plot threads.
    Supports drag-drop events between tracks.
    """

    def __init__(self, parent: QWidget, settings: TimelineViewSettings) -> None:
        super().__init__(parent, settings)

        self._settings = settings

        # Main layout with scroll area for horizontal scrolling
        self._scrollArea = QScrollArea(self)
        self._scrollArea.setWidgetResizable(True)
        self._scrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self._scrollArea.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self._scrollArea.setFrameStyle(QFrame.Shape.NoFrame)

        self._container = QWidget()
        self._containerLayout = QVBoxLayout(self._container)
        self._containerLayout.setContentsMargins(8, 8, 8, 8)
        self._containerLayout.setSpacing(8)
        self._containerLayout.setAlignment(Qt.AlignmentFlag.AlignTop)

        self._scrollArea.setWidget(self._container)

        # Toolbar
        self._toolbar = QHBoxLayout()
        self._btnRefresh = NPushButton(self, self.tr("Refresh"), SHARED.theme.toolButtonIconSize, "refresh:change")
        self._btnRefresh.clicked.connect(self._refreshTimeline)
        self._btnAddTrack = NPushButton(self, self.tr("Add Track"), SHARED.theme.toolButtonIconSize, "add:add")
        self._btnAddTrack.clicked.connect(self._addTrack)
        self._btnAddEvent = NPushButton(self, self.tr("Add Event"), SHARED.theme.toolButtonIconSize, "add:add")
        self._btnAddEvent.clicked.connect(self._addEvent)
        self._timeScaleCombo = QComboBox(self)
        self._timeScaleCombo.addItems(["Days", "Chapters", "Scenes"])
        self._timeScaleCombo.setCurrentText(self._settings.timeScale.capitalize())
        self._timeScaleCombo.currentTextChanged.connect(self._onTimeScaleChanged)
        self._toolbar.addWidget(self._btnRefresh)
        self._toolbar.addWidget(self._btnAddTrack)
        self._toolbar.addWidget(self._btnAddEvent)
        self._toolbar.addWidget(QLabel(self.tr("Time Scale:")))
        self._toolbar.addWidget(self._timeScaleCombo)
        self._toolbar.addStretch(1)

        # Assemble
        self.outerBox.addLayout(self._toolbar)
        self.outerBox.addWidget(self._scrollArea, 1)

        self._refreshTimeline()

    def settingsDialog(self) -> type[GuiStorySettingsBase]:
        """Return the settings dialog class of the view."""
        return GuiTimelineSettings

    def refresh(self, rootHandle: Optional[str], force: bool = False) -> None:
        """Refresh the timeline content."""
        self._refreshTimeline()

    def saveViewState(self) -> None:
        """Save the view state to the settings object."""
        # Could save scroll position, etc.

    def _refreshTimeline(self) -> None:
        """Refresh the timeline from settings."""
        # Clear existing tracks
        while self._containerLayout.count():
            child = self._containerLayout.takeAt(0)
            if child is None:
                continue
            if widget := child.widget():
                widget.setParent(None)

        # Recreate tracks from settings
        for trackData in self._settings.tracks:
            if not trackData.get("visible", True):
                continue
            track = _TimelineTrack(self._container, trackData, self._settings, self._refreshTimeline)
            self._containerLayout.addWidget(track.widget)

        # Add stretch at the end
        self._containerLayout.addStretch(1)

    def _addTrack(self) -> None:
        """Add a new track to the timeline."""
        newTrack = {
            "key": f"custom_{len(self._settings.tracks)}",
            "title": self.tr("New Track"),
            "type": "custom",
            "color": "#f39c12",
            "visible": True,
            "collapsed": False,
        }
        self._settings.addTrack(newTrack)
        self._refreshTimeline()

    def _addEvent(self) -> None:
        """Add a new event to the first track of the timeline."""
        tracks = self._settings.tracks
        if not tracks:
            return

        from umbraedit.dialogs.editlabel import GuiEditLabel

        label, ok = GuiEditLabel.getLabel(self, self.tr("New Event"), self.tr("Event Name:"))
        if ok and label:
            event = {
                "label": label,
                "time": "0",
                "duration": "1",
                "color": tracks[0].get("color", "#3498db"),
            }
            tracks[0].setdefault("events", []).append(event)
            self._settings.markChanged()
            self._refreshTimeline()

    def _onTimeScaleChanged(self, text: str) -> None:
        """Handle a change of the time scale."""
        self._settings.setTimeScale(text.lower())
        self._refreshTimeline()

    def indexHasAppeared(self) -> None:
        """Handle index availability."""

    def indexWasCleared(self) -> None:
        """Handle index clearing."""

    def updateChangedTags(self, tagKeys: set[str]) -> None:
        """Handle tag changes."""

    def onProjectItemChanged(self, tHandle: str, change: nwChange) -> None:
        """Handle project item changes."""

    def openProjectTasks(self) -> None:
        """Run open project tasks."""

    def closeProjectTasks(self) -> None:
        """Run close project tasks."""


class _TimelineTrack(QWidget):
    """A single timeline track widget."""

    def __init__(
        self,
        parent: QWidget,
        trackData: dict,
        settings: TimelineViewSettings,
        refreshCallback: Callable[[], None],
    ) -> None:
        super().__init__(parent)

        self._trackData = trackData
        self._settings = settings
        self._refreshCallback = refreshCallback

        self.setMinimumHeight(120)
        self.setMinimumWidth(800)

        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(4, 4, 4, 4)
        self._layout.setSpacing(4)

        # Track header
        headerLayout = QHBoxLayout()
        self._header = QLabel(trackData.get("title", ""))
        self._header.setFont(SHARED.theme.guiFontB)
        self._header.setStyleSheet(f"""
            QLabel {{
                background-color: {trackData.get("color", "#3498db")};
                color: white;
                border-radius: 4px;
                padding: 4px 8px;
            }}
        """)
        headerLayout.addWidget(self._header)

        # Collapse button
        self._btnCollapse = NPushButton(self, "▼", SHARED.theme.toolButtonIconSize, "collapse:change")
        self._btnCollapse.setCheckable(True)
        self._btnCollapse.setChecked(trackData.get("collapsed", False))
        self._btnCollapse.clicked.connect(self._toggleCollapse)
        headerLayout.addWidget(self._btnCollapse)

        # Delete button
        self._btnDelete = NPushButton(self, "", SHARED.theme.toolButtonIconSize, "remove:remove")
        self._btnDelete.clicked.connect(self._deleteTrack)
        headerLayout.addWidget(self._btnDelete)

        headerLayout.addStretch(1)
        self._layout.addLayout(headerLayout)

        # Events area
        self._eventsArea = QScrollArea()
        self._eventsArea.setWidgetResizable(True)
        self._eventsArea.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self._eventsArea.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._eventsArea.setFrameStyle(QFrame.Shape.NoFrame)
        self._eventsArea.setMinimumHeight(100)
        self._eventsArea.setMaximumHeight(300)

        self._eventsContainer = QWidget()
        self._eventsLayout = QHBoxLayout(self._eventsContainer)
        self._eventsLayout.setContentsMargins(4, 4, 4, 4)
        self._eventsLayout.setSpacing(4)
        self._eventsLayout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)

        self._eventsArea.setWidget(self._eventsContainer)

        self._layout.addWidget(self._eventsArea)

        # Add event button
        self._btnAddEvent = NPushButton(self, self.tr("+ Add Event"), SHARED.theme.toolButtonIconSize, "add:add")
        self._btnAddEvent.clicked.connect(self._addEvent)
        self._layout.addWidget(self._btnAddEvent)

        # Populate events
        for eventData in self._trackData.get("events", []):
            self._addEventToLayout(eventData)

    @property
    def widget(self) -> QWidget:
        return self

    def _toggleCollapse(self, checked: bool) -> None:
        """Toggle track collapse state."""
        self._trackData["collapsed"] = checked
        self._btnCollapse.setText("▲" if checked else "▼")
        self._eventsArea.setVisible(not checked)
        self._btnAddEvent.setVisible(not checked)
        self._settings.markChanged()

    def _deleteTrack(self) -> None:
        """Delete this track."""
        tracks = self._settings.tracks
        if self._trackData in tracks:
            self._settings.removeTrack(tracks.index(self._trackData))
        self._settings.markChanged()
        self._refreshCallback()

    def _addEvent(self) -> None:
        """Add a new event to this track."""
        from umbraedit.dialogs.editlabel import GuiEditLabel

        label, ok = GuiEditLabel.getLabel(self, self.tr("New Event"), self.tr("Event Name:"))
        if ok and label:
            event = {
                "label": label,
                "time": "0",
                "duration": "1",
                "color": self._trackData.get("color", "#3498db"),
            }
            self._trackData.setdefault("events", []).append(event)
            self._settings.markChanged()
            self._addEventToLayout(event)

    def _addEventToLayout(self, eventData: dict) -> None:
        eventWidget = QLabel(eventData.get("label", ""))
        eventWidget.setAlignment(Qt.AlignmentFlag.AlignCenter)
        eventWidget.setStyleSheet(f"""
            QLabel {{
                background-color: {eventData.get("color", "#3498db")};
                color: white;
                border-radius: 4px;
                padding: 4px 8px;
                font-weight: bold;
            }}
        """)
        eventWidget.setMinimumWidth(100)
        eventWidget.setToolTip(f"Time: {eventData.get('time', '0')}\nDuration: {eventData.get('duration', '1')}")
        self._eventsLayout.addWidget(eventWidget)


class GuiCharacterArcView(GuiStoryViewBase):
    """GUI: Character Arc View.

    Visual character arc tracking with emotional beats and conflict highlights.
    """

    def __init__(self, parent: QWidget, settings: CharacterArcViewSettings) -> None:
        super().__init__(parent, settings)

        self._settings = settings

        # Tree widget for character arcs
        self._tree = QTreeWidget(self)
        self._tree.setHeaderLabels([
            self.tr("Character"),
            self.tr("Arc Stage"),
            self.tr("Emotional State"),
            self.tr("Emotional Beats"),
            self.tr("Conflicts"),
        ])
        self._tree.setColumnWidth(0, 180)
        self._tree.setColumnWidth(1, 120)
        self._tree.setColumnWidth(2, 120)
        self._tree.setColumnWidth(3, 250)
        self._tree.setIndentation(0)
        self._tree.setRootIsDecorated(False)
        self._tree.setAlternatingRowColors(True)
        self._tree.setSelectionBehavior(QTreeWidget.SelectionBehavior.SelectRows)
        self._tree.setSelectionMode(QTreeWidget.SelectionMode.SingleSelection)
        self._tree.itemDoubleClicked.connect(self._onArcDoubleClicked)
        self._tree.itemChanged.connect(self._onArcChanged)

        # Toolbar
        self._toolbar = QHBoxLayout()
        self._btnRefresh = NPushButton(self, self.tr("Refresh"), SHARED.theme.toolButtonIconSize, "refresh:change")
        self._btnRefresh.clicked.connect(self._refreshArcs)
        self._btnAddArc = NPushButton(self, self.tr("Add Character Arc"), SHARED.theme.toolButtonIconSize, "add:add")
        self._btnAddArc.clicked.connect(self._addArc)
        self._btnRemoveArc = NPushButton(self, self.tr("Remove Arc"), SHARED.theme.toolButtonIconSize, "remove:remove")
        self._btnRemoveArc.clicked.connect(self._removeArc)
        self._toolbar.addWidget(self._btnRefresh)
        self._toolbar.addWidget(self._btnAddArc)
        self._toolbar.addWidget(self._btnRemoveArc)
        self._toolbar.addStretch(1)

        # Assemble
        self.outerBox.addLayout(self._toolbar)
        self.outerBox.addWidget(self._tree, 1)

        self._refreshArcs()

    def settingsDialog(self) -> type[GuiStorySettingsBase]:
        """Return the settings dialog class of the view."""
        return GuiCharacterArcSettings

    def refresh(self, rootHandle: Optional[str], force: bool = False) -> None:
        """Refresh the character arc content."""
        self._refreshArcs()

    def saveViewState(self) -> None:
        """Save the view state to the settings object."""

    def _refreshArcs(self) -> None:
        """Refresh the character arc list from settings."""
        self._tree.blockSignals(True)
        self._tree.clear()

        arcs = self._settings.arcs
        for i, arc in enumerate(arcs):
            item = QTreeWidgetItem()
            item.setText(0, arc.get("character", ""))

            arcStage = arc.get("arcStage", "setup")
            item.setText(1, self._getArcStageLabel(arcStage))

            emotionalState = arc.get("emotionalState", "")
            item.setText(2, emotionalState)

            emotionalBeats = arc.get("emotionalBeats", [])
            item.setText(
                3,
                ", ".join(f"{b.get('beat', '')}: {b.get('state', '')}" for b in emotionalBeats)
                if emotionalBeats
                else "—",
            )

            conflicts = arc.get("conflicts", [])
            item.setText(4, ", ".join(conflicts) if conflicts else "—")

            item.setData(0, Qt.ItemDataRole.UserRole, i)

            self._tree.addTopLevelItem(item)

        self._tree.blockSignals(False)

    def _getArcStageLabel(self, stage: str) -> str:
        """Get localized arc stage label."""
        labels = {
            "setup": self.tr("Setup"),
            "inciting": self.tr("Inciting Incident"),
            "rising": self.tr("Rising Action"),
            "midpoint": self.tr("Midpoint"),
            "climax": self.tr("Climax"),
            "falling": self.tr("Falling Action"),
            "resolution": self.tr("Resolution"),
        }
        return labels.get(stage, stage)

    def _onArcDoubleClicked(self, item: QTreeWidgetItem, column: int) -> None:
        """Handle double click on arc item."""
        if column == 1:  # Arc Stage column - cycle stage
            self._cycleArcStage(item)
        elif column == 2:  # Emotional State - edit state
            self._editEmotionalState(item)
        elif column == 3:  # Emotional Beats - edit beats
            self._editEmotionalBeats(item)
        elif column == 4:  # Conflicts - edit conflicts
            self._editConflicts(item)

    def _onArcChanged(self, item: QTreeWidgetItem, column: int) -> None:
        """Handle arc item change."""
        arcIndex = item.data(0, Qt.ItemDataRole.UserRole)
        if arcIndex is None:
            return

        arcs = self._settings.arcs
        if 0 <= arcIndex < len(arcs):
            if column == 0:  # Character name
                arcs[arcIndex]["character"] = item.text(0)
                self._settings.setArcs(arcs)
            elif column == 4:  # Conflicts (text edit)
                arcs[arcIndex]["conflicts"] = [c.strip() for c in item.text(4).split(",") if c.strip()]
                self._settings.setArcs(arcs)

    def _cycleArcStage(self, item: QTreeWidgetItem) -> None:
        """Cycle through arc stages."""
        arcIndex = item.data(0, Qt.ItemDataRole.UserRole)
        if arcIndex is None:
            return

        arcs = self._settings.arcs
        if 0 <= arcIndex < len(arcs):
            current = arcs[arcIndex].get("arcStage", "setup")
            nextStage = {
                "setup": "inciting",
                "inciting": "rising",
                "rising": "midpoint",
                "midpoint": "climax",
                "climax": "falling",
                "falling": "resolution",
                "resolution": "setup",
            }
            arcs[arcIndex]["arcStage"] = nextStage.get(current, "setup")
            self._settings.setArcs(arcs)
            self._refreshArcs()

    def _editEmotionalState(self, item: QTreeWidgetItem) -> None:
        """Edit emotional state."""

    def _editEmotionalBeats(self, item: QTreeWidgetItem) -> None:
        """Edit emotional beats."""

    def _editConflicts(self, item: QTreeWidgetItem) -> None:
        """Edit conflicts."""

    def _addArc(self) -> None:
        """Add a new character arc."""
        arcs = self._settings.arcs
        arcs.append({
            "character": self.tr("New Character"),
            "emotionalState": "neutral",
            "arcStage": "setup",
            "emotionalBeats": [],
            "conflicts": [],
        })
        self._settings.setArcs(arcs)
        self._refreshArcs()

    def _removeArc(self) -> None:
        """Remove selected character arc."""
        current = self._tree.currentItem()
        if current:
            arcIndex = current.data(0, Qt.ItemDataRole.UserRole)
            if arcIndex is not None:
                arcs = self._settings.arcs
                if 0 <= arcIndex < len(arcs):
                    arcs.pop(arcIndex)
                    self._settings.setArcs(arcs)
                    self._refreshArcs()

    def indexHasAppeared(self) -> None:
        """Handle index availability."""
        self._refreshArcs()

    def indexWasCleared(self) -> None:
        """Handle index clearing."""

    def updateChangedTags(self, tagKeys: set[str]) -> None:
        """Handle tag changes."""

    def onProjectItemChanged(self, tHandle: str, change: nwChange) -> None:
        """Handle project item changes."""

    def openProjectTasks(self) -> None:
        """Run open project tasks."""
        self._refreshArcs()

    def closeProjectTasks(self) -> None:
        """Run close project tasks."""


class GuiConflictDetectorView(GuiStoryViewBase):
    """GUI: Conflict Detector View.

    Timeline conflict detection for overlaps and location conflicts.
    """

    def __init__(self, parent: QWidget, settings: ConflictDetectorViewSettings) -> None:
        super().__init__(parent, settings)

        self._settings = settings

        # Tree widget for conflicts
        self._tree = QTreeWidget(self)
        self._tree.setHeaderLabels([
            self.tr("Type"),
            self.tr("Description"),
            self.tr("Location/Time"),
            self.tr("Characters Involved"),
            self.tr("Severity"),
        ])
        self._tree.setColumnWidth(0, 120)
        self._tree.setColumnWidth(1, 300)
        self._tree.setColumnWidth(2, 150)
        self._tree.setColumnWidth(3, 150)
        self._tree.setColumnWidth(4, 80)
        self._tree.setIndentation(0)
        self._tree.setRootIsDecorated(False)
        self._tree.setAlternatingRowColors(True)
        self._tree.setSelectionBehavior(QTreeWidget.SelectionBehavior.SelectRows)
        self._tree.setSelectionMode(QTreeWidget.SelectionMode.SingleSelection)

        # Toolbar
        self._toolbar = QHBoxLayout()
        self._btnRefresh = NPushButton(self, self.tr("Refresh"), SHARED.theme.toolButtonIconSize, "refresh:change")
        self._btnRefresh.clicked.connect(self._refreshConflicts)
        self._btnRunDetection = NPushButton(
            self, self.tr("Run Detection"), SHARED.theme.toolButtonIconSize, "search:find"
        )
        self._btnRunDetection.clicked.connect(self._runDetection)
        self._btnClear = NPushButton(self, self.tr("Clear"), SHARED.theme.toolButtonIconSize, "remove:remove")
        self._btnClear.clicked.connect(self._clearConflicts)
        self._chkEnabled = QCheckBox(self.tr("Enabled"), self)
        self._chkEnabled.setChecked(self._settings.enabled)
        self._chkEnabled.stateChanged.connect(self._onEnabledChanged)
        self._toolbar.addWidget(self._btnRefresh)
        self._toolbar.addWidget(self._btnRunDetection)
        self._toolbar.addWidget(self._btnClear)
        self._toolbar.addWidget(self._chkEnabled)
        self._toolbar.addStretch(1)

        # Assemble
        self.outerBox.addLayout(self._toolbar)
        self.outerBox.addWidget(self._tree, 1)

        self._refreshConflicts()

    def settingsDialog(self) -> type[GuiStorySettingsBase]:
        """Return the settings dialog class of the view."""
        return GuiConflictDetectorSettings

    def refresh(self, rootHandle: Optional[str], force: bool = False) -> None:
        """Refresh the conflict detector content."""
        self._refreshConflicts()

    def saveViewState(self) -> None:
        """Save the view state to the settings object."""

    def _refreshConflicts(self) -> None:
        """Refresh the conflict list from settings."""
        self._tree.blockSignals(True)
        self._tree.clear()

        if not self._settings.enabled:
            self._tree.setVisible(False)
            self._tree.blockSignals(False)
            return

        self._tree.setVisible(True)

        conflicts = self._settings.conflicts
        for i, conflict in enumerate(conflicts):
            item = QTreeWidgetItem()
            item.setText(0, conflict.get("type", ""))

            desc = conflict.get("description", "")
            item.setText(1, desc[:100] + "..." if len(desc) > 100 else desc)

            location = conflict.get("location", "")
            time = conflict.get("time", "")
            locTime = f"{location} @ {time}" if location or time else "—"
            item.setText(2, locTime)

            characters = conflict.get("characters", [])
            item.setText(3, ", ".join(characters) if characters else "—")

            severity = conflict.get("severity", "medium")
            item.setText(4, severity.capitalize())

            # Color code by severity
            if severity == "high":
                item.setBackground(4, QColor(255, 102, 102))  # Light red
            elif severity == "medium":
                item.setBackground(4, QColor(255, 255, 153))  # Light yellow
            else:
                item.setBackground(4, QColor(144, 238, 144))  # Light green

            item.setData(0, Qt.ItemDataRole.UserRole, i)

            self._tree.addTopLevelItem(item)

        self._tree.blockSignals(False)

    def _runDetection(self) -> None:
        """Run conflict detection on the timeline."""
        # This would analyze the timeline view settings for conflicts
        # For now, just refresh
        self._refreshConflicts()

    def _clearConflicts(self) -> None:
        """Clear all conflicts."""
        self._settings.clearConflicts()
        self._refreshConflicts()

    def _onEnabledChanged(self, state: int) -> None:
        """Handle enabled checkbox change."""
        self._settings.setEnabled(state == Qt.CheckState.Checked.value)
        self._refreshConflicts()

    def indexHasAppeared(self) -> None:
        """Handle index availability."""
        self._refreshConflicts()

    def indexWasCleared(self) -> None:
        """Handle index clearing."""

    def updateChangedTags(self, tagKeys: set[str]) -> None:
        """Handle tag changes."""

    def onProjectItemChanged(self, tHandle: str, change: nwChange) -> None:
        """Handle project item changes."""

    def openProjectTasks(self) -> None:
        """Run open project tasks."""
        self._refreshConflicts()

    def closeProjectTasks(self) -> None:
        """Run close project tasks."""


class GuiRelationshipMapView(GuiStoryViewBase):
    """GUI: Relationship Map View.

    Graph view for characters, entities, locations relationships.
    """

    def __init__(self, parent: QWidget, settings: RelationshipMapViewSettings) -> None:
        super().__init__(parent, settings)

        self._settings = settings

        # Graphics view for the graph
        self._scene = QGraphicsScene(self)
        self._view = QGraphicsView(self._scene, self)
        self._view.setRenderHint(QPainter.RenderHint.Antialiasing)
        self._view.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self._view.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self._view.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)

        # Toolbar
        self._toolbar = QHBoxLayout()
        self._btnRefresh = NPushButton(self, self.tr("Refresh"), SHARED.theme.toolButtonIconSize, "refresh:change")
        self._btnRefresh.clicked.connect(self._refreshGraph)
        self._btnAutoLayout = NPushButton(self, self.tr("Auto Layout"), SHARED.theme.toolButtonIconSize, "layout:auto")
        self._btnAutoLayout.clicked.connect(self._autoLayout)
        self._btnAddNode = NPushButton(self, self.tr("Add Node"), SHARED.theme.toolButtonIconSize, "add:add")
        self._btnAddNode.clicked.connect(self._addNode)
        self._chkShowEdges = QCheckBox(self.tr("Show Edges"), self)
        self._chkShowEdges.setChecked(self._settings.getBool("relationshipmap.showEdges"))
        self._chkShowEdges.stateChanged.connect(self._onShowEdgesChanged)
        self._toolbar.addWidget(self._btnRefresh)
        self._toolbar.addWidget(self._btnAutoLayout)
        self._toolbar.addWidget(self._btnAddNode)
        self._toolbar.addWidget(self._chkShowEdges)
        self._toolbar.addStretch(1)

        # Assemble
        self.outerBox.addLayout(self._toolbar)
        self.outerBox.addWidget(self._view, 1)

        self._refreshGraph()

    def settingsDialog(self) -> type[GuiStorySettingsBase]:
        """Return the settings dialog class of the view."""
        return GuiRelationshipMapSettings

    def refresh(self, rootHandle: Optional[str], force: bool = False) -> None:
        """Refresh the relationship map content."""
        self._refreshGraph()

    def saveViewState(self) -> None:
        """Save the view state to the settings object."""

    def _refreshGraph(self) -> None:
        """Refresh the graph from settings."""
        self._scene.clear()

        nodes = self._settings.nodes
        edges = self._settings.edges
        showNodes = self._settings.getBool("relationshipmap.showNodes")
        showEdges = self._settings.getBool("relationshipmap.showEdges")

        # Create node items
        nodeItems = {}
        for i, node in enumerate(nodes):
            x = node.get("x", i * 150)
            y = node.get("y", i * 100)
            item = QGraphicsEllipseItem(-30, -15, 60, 30)
            item.setBrush(QColor(node.get("color", "#3498db")))
            item.setPen(QPen(Qt.PenStyle.NoPen))
            item.setPos(x, y)
            item.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable)
            item.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)
            item.setData(0, node.get("id", ""))
            item.setVisible(showNodes)

            label = QGraphicsTextItem(node.get("label", ""), item)
            label.setDefaultTextColor(Qt.GlobalColor.white)
            label.setFont(SHARED.theme.guiFont)
            label.setPos(-label.boundingRect().width() / 2, -8)

            self._scene.addItem(item)
            nodeItems[node.get("id", "")] = item

        # Create edge items
        if showEdges:
            for edge in edges:
                sourceItem = nodeItems.get(edge.get("source", ""))
                targetItem = nodeItems.get(edge.get("target", ""))
                if sourceItem and targetItem:
                    line = QGraphicsLineItem()
                    line.setLine(sourceItem.x() + 30, sourceItem.y() + 15, targetItem.x() + 30, targetItem.y() + 15)
                    line.setPen(QPen(QColor("#888888"), 2, Qt.PenStyle.SolidLine))
                    self._scene.addItem(line)

    def _onShowEdgesChanged(self, state: int) -> None:
        """Handle a change of the show edges setting."""
        self._settings.setValue("relationshipmap.showEdges", state == Qt.CheckState.Checked.value)
        self._refreshGraph()

    def _autoLayout(self) -> None:
        """Apply automatic layout to nodes."""
        # Simple circular layout
        centerX, centerY = 400, 300
        radius = 200
        for i, node in enumerate(self._settings.nodes):
            angle = 2 * 3.14159 * i / len(self._settings.nodes)
            node["x"] = centerX + radius * math.cos(angle)
            node["y"] = centerY + radius * math.sin(angle)
        self._settings.markChanged()
        self._refreshGraph()

    def _addNode(self) -> None:
        """Add a new node to the graph."""
        from umbraedit.dialogs.editlabel import GuiEditLabel

        label, ok = GuiEditLabel.getLabel(self, self.tr("New Node"), self.tr("Node Label:"))
        if ok and label:
            node = {
                "id": f"node_{len(self._settings.nodes)}",
                "label": label,
                "type": "custom",
                "color": "#3498db",
                "x": 400,
                "y": 300,
            }
            self._settings.addNode(node)
            self._settings.markChanged()
            self._refreshGraph()

    def indexHasAppeared(self) -> None:
        """Handle index availability."""
        self._refreshGraph()

    def indexWasCleared(self) -> None:
        """Handle index clearing."""

    def updateChangedTags(self, tagKeys: set[str]) -> None:
        """Handle tag changes."""

    def onProjectItemChanged(self, tHandle: str, change: nwChange) -> None:
        """Handle project item changes."""

    def openProjectTasks(self) -> None:
        """Run open project tasks."""
        self._refreshGraph()

    def closeProjectTasks(self) -> None:
        """Run close project tasks."""


class GuiStoryBibleView(GuiStoryViewBase):
    """GUI: Story Bible View.

    Quick access dashboard for all reference material.
    """

    def __init__(self, parent: QWidget, settings: StoryBibleViewSettings) -> None:
        super().__init__(parent, settings)

        self._settings = settings

        # Tab widget for different reference types
        self._tabs = QTabWidget(self)
        self._tabs.setTabsClosable(False)
        self._tabs.setMovable(True)

        # Characters tab
        self._charactersWidget = QWidget()
        self._charactersLayout = QVBoxLayout(self._charactersWidget)
        self._charactersList = QTreeWidget(self)
        self._charactersList.setHeaderLabels([self.tr("Name"), self.tr("Type"), self.tr("Description")])
        self._charactersList.setColumnWidth(0, 200)
        self._charactersList.setColumnWidth(1, 120)
        self._charactersList.setIndentation(0)
        self._charactersList.setRootIsDecorated(False)
        self._charactersList.setAlternatingRowColors(True)
        self._charactersLayout.addWidget(self._charactersList)

        # Locations tab
        self._locationsWidget = QWidget()
        self._locationsLayout = QVBoxLayout(self._locationsWidget)
        self._locationsList = QTreeWidget(self)
        self._locationsList.setHeaderLabels([self.tr("Name"), self.tr("Type"), self.tr("Description")])
        self._locationsList.setColumnWidth(0, 200)
        self._locationsList.setColumnWidth(1, 120)
        self._locationsList.setIndentation(0)
        self._locationsList.setRootIsDecorated(False)
        self._locationsLayout.addWidget(self._locationsList)

        # Entities tab
        self._entitiesWidget = QWidget()
        self._entitiesLayout = QVBoxLayout(self._entitiesWidget)
        self._entitiesList = QTreeWidget(self)
        self._entitiesList.setHeaderLabels([self.tr("Name"), self.tr("Type"), self.tr("Description")])
        self._entitiesList.setColumnWidth(0, 200)
        self._entitiesList.setColumnWidth(1, 120)
        self._entitiesList.setIndentation(0)
        self._entitiesList.setRootIsDecorated(False)
        self._entitiesLayout.addWidget(self._entitiesList)

        # Objects tab
        self._objectsWidget = QWidget()
        self._objectsLayout = QVBoxLayout(self._objectsWidget)
        self._objectsList = QTreeWidget(self)
        self._objectsList.setHeaderLabels([self.tr("Name"), self.tr("Type"), self.tr("Description")])
        self._objectsList.setColumnWidth(0, 200)
        self._objectsList.setColumnWidth(1, 120)
        self._objectsList.setIndentation(0)
        self._objectsList.setRootIsDecorated(False)
        self._objectsLayout.addWidget(self._objectsList)

        # Add tabs
        self._tabs.addTab(self._charactersWidget, self.tr("Characters"))
        self._tabs.addTab(self._locationsWidget, self.tr("Locations"))
        self._tabs.addTab(self._entitiesWidget, self.tr("Entities"))

        # Toolbar
        self._toolbar = QHBoxLayout()
        self._btnRefresh = NPushButton(self, self.tr("Refresh"), SHARED.theme.toolButtonIconSize, "refresh:change")
        self._btnRefresh.clicked.connect(self._refreshBible)
        self._toolbar.addWidget(self._btnRefresh)
        self._toolbar.addStretch(1)

        # Assemble
        self.outerBox.addLayout(self._toolbar)
        self.outerBox.addWidget(self._tabs, 1)

        self._refreshBible()

    def settingsDialog(self) -> type[GuiStorySettingsBase]:
        """Return the settings dialog class of the view."""
        return GuiStoryBibleSettings

    def refresh(self, rootHandle: Optional[str], force: bool = False) -> None:
        """Refresh the story bible content."""
        self._refreshBible()

    def saveViewState(self) -> None:
        """Save the view state to the settings object."""

    def _refreshBible(self) -> None:
        """Refresh the story bible from the index."""
        if not SHARED.hasProject:
            return

        index = SHARED.project.index

        # Refresh characters
        self._charactersList.clear()
        for char in index.getKeyWordTags("character"):
            item = QTreeWidgetItem()
            item.setText(0, char)
            item.setText(1, self.tr("Character"))
            item.setText(2, self.tr("Main character"))
            self._charactersList.addTopLevelItem(item)

        # Refresh locations
        self._locationsList.clear()
        for loc in index.getKeyWordTags("location"):
            item = QTreeWidgetItem()
            item.setText(0, loc)
            item.setText(1, self.tr("Location"))
            item.setText(2, self.tr("Setting"))
            self._locationsList.addTopLevelItem(item)

        # Refresh entities
        self._entitiesList.clear()
        for ent in index.getKeyWordTags("entity"):
            item = QTreeWidgetItem()
            item.setText(0, ent)
            item.setText(1, self.tr("Entity"))
            item.setText(2, self.tr("Organization/Faction"))
            self._entitiesList.addTopLevelItem(item)

    def indexHasAppeared(self) -> None:
        """Handle index availability."""
        self._refreshBible()

    def indexWasCleared(self) -> None:
        """Handle index clearing."""

    def updateChangedTags(self, tagKeys: set[str]) -> None:
        """Handle tag changes."""
        self._refreshBible()

    def onProjectItemChanged(self, tHandle: str, change: nwChange) -> None:
        """Handle project item changes."""

    def openProjectTasks(self) -> None:
        """Run open project tasks."""
        self._refreshBible()

    def closeProjectTasks(self) -> None:
        """Run close project tasks."""


class GuiPlotThreadHeatmapView(GuiStoryViewBase):
    """GUI: Plot Thread Heatmap View.

    Visualize subplot density per chapter/beat.
    """

    def __init__(self, parent: QWidget, settings: PlotThreadHeatmapViewSettings) -> None:
        super().__init__(parent, settings)

        self._settings = settings

        # Heatmap widget (using a table)
        self._table = QTableWidget(self)
        self._table.setAlternatingRowColors(True)
        self._table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        if header := self._table.horizontalHeader():
            header.setStretchLastSection(True)
        if header := self._table.verticalHeader():
            header.setVisible(False)

        # Toolbar
        self._toolbar = QHBoxLayout()
        self._btnRefresh = NPushButton(self, self.tr("Refresh"), SHARED.theme.toolButtonIconSize, "refresh:change")
        self._btnRefresh.clicked.connect(self._refreshHeatmap)
        self._colorScheme = QComboBox(self)
        self._colorScheme.addItems(["Viridis", "Plasma", "Inferno", "Magma", "Cividis", "Hot", "Cool"])
        self._colorScheme.setCurrentText(self._settings.colorScheme.capitalize())
        self._colorScheme.currentTextChanged.connect(lambda s: self._settings.setColorScheme(s.lower()))
        self._chkShowDensity = QCheckBox(self.tr("Show Density"), self)
        self._chkShowDensity.setChecked(self._settings.showDensity)
        self._chkShowDensity.stateChanged.connect(
            lambda s: self._settings.setShowDensity(s == Qt.CheckState.Checked.value)
        )
        self._toolbar.addWidget(self._btnRefresh)
        self._toolbar.addWidget(QLabel(self.tr("Color Scheme:")))
        self._toolbar.addWidget(self._colorScheme)
        self._toolbar.addWidget(self._chkShowDensity)
        self._toolbar.addStretch(1)

        # Assemble
        self.outerBox.addLayout(self._toolbar)
        self.outerBox.addWidget(self._table, 1)

        self._refreshHeatmap()

    def settingsDialog(self) -> type[GuiStorySettingsBase]:
        """Return the settings dialog class of the view."""
        return GuiPlotThreadHeatmapSettings

    def refresh(self, rootHandle: Optional[str], force: bool = False) -> None:
        """Refresh the heatmap content."""
        self._refreshHeatmap()

    def saveViewState(self) -> None:
        """Save the view state to the settings object."""

    def _refreshHeatmap(self) -> None:
        """Refresh the heatmap from the index."""
        if not SHARED.hasProject:
            return

        # Get chapters and subplots
        chapters = []
        subplots = []

        # This is a simplified version - in reality would query the index for chapters and subplots
        self._table.setRowCount(len(chapters))
        self._table.setColumnCount(len(subplots) + 1)

        # Set headers
        headers = [self.tr("Chapter")]
        headers.extend(subplot.get("name", "") for subplot in subplots)
        self._table.setHorizontalHeaderLabels(headers)

        # Fill with dummy data for now
        for i, chapter in enumerate(chapters):
            self._table.setItem(i, 0, QTableWidgetItem(chapter.get("title", f"Chapter {i + 1}")))
            for j in range(len(subplots)):
                item = QTableWidgetItem("0")
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self._table.setItem(i, j + 1, item)

    def indexHasAppeared(self) -> None:
        """Handle index availability."""
        self._refreshHeatmap()

    def indexWasCleared(self) -> None:
        """Handle index clearing."""

    def updateChangedTags(self, tagKeys: set[str]) -> None:
        """Handle tag changes."""

    def onProjectItemChanged(self, tHandle: str, change: nwChange) -> None:
        """Handle project item changes."""

    def openProjectTasks(self) -> None:
        """Run open project tasks."""
        self._refreshHeatmap()

    def closeProjectTasks(self) -> None:
        """Run close project tasks."""


VIEW_CLASSES: dict[type[StoryViewSettings], type[GuiStoryViewBase]] = {
    OutlineViewSettings: GuiStoryOutlineView,
    BeatSheetViewSettings: GuiBeatSheetView,
    PlotBoardViewSettings: GuiPlotBoardView,
    TimelineViewSettings: GuiTimelineView,
    CharacterArcViewSettings: GuiCharacterArcView,
    ConflictDetectorViewSettings: GuiConflictDetectorView,
    RelationshipMapViewSettings: GuiRelationshipMapView,
    StoryBibleViewSettings: GuiStoryBibleView,
    PlotThreadHeatmapViewSettings: GuiPlotThreadHeatmapView,
}


class GuiStoryView(QWidget):
    """GUI: Project Story View."""

    openDocumentRequest = pyqtSignal(str, Enum, str, bool)

    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent)

        logger.debug("Create: GuiStoryView")

        self._views: Optional[StoryViewCollection] = None
        self._stale: set[str] = set()
        self._highlight: set[str] = set()
        self._tagsRevision = -1

        icnSize = SHARED.theme.baseIconSize

        # Story View
        self.titleLabel = NColorLabel(
            self.tr("Story View"),
            self,
            color=SHARED.theme.helpText,
            scale=NColorLabel.HEADER_SCALE,
            bold=True,
        )

        self.novelValue = NovelSelector(self)
        self.novelValue.setIncludeAll(True)
        self.novelValue.setMinimumWidth(200)
        self.novelValue.novelSelectionChanged.connect(self._novelValueChanged)

        self.exportData = NIconButton(self, icnSize, "export:action")
        self.exportData.setToolTip(self.tr("Export the story view data"))
        self.exportData.clicked.connect(self._exportData)

        # Manage Views
        self.manageLabel = NColorLabel(
            self.tr("Manage Views"),
            self,
            color=SHARED.theme.helpText,
            scale=NColorLabel.NORMAL_SCALE,
            bold=True,
        )

        # Tabs
        self.tabMain = NTabWidget(self)
        self.tabMain.setMovable(True)
        self.tabMain.currentChanged.connect(self._currentViewChanged)

        self.addView = NIconButton(self, icnSize, "add:add")
        self.addView.setToolTip(self.tr("Add a new view"))
        self.addView.clicked.connect(self._addNewView)

        self.delView = NIconButton(self, icnSize, "remove:remove")
        self.delView.setToolTip(self.tr("Delete current view"))
        self.delView.clicked.connect(self._deleteCurrentView)

        self.copyView = NIconButton(self, icnSize, "copy:action")
        self.copyView.setToolTip(self.tr("Duplicate current view"))
        self.copyView.clicked.connect(self._copyCurrentView)

        self.editView = NIconButton(self, icnSize, "edit:change")
        self.editView.setToolTip(self.tr("Edit current view"))
        self.editView.clicked.connect(self._editCurrentView)

        self.refreshView = NPushButton(self, self.tr("Refresh"), icnSize, "refresh:change")
        self.refreshView.setToolTip(self.tr("Refresh current view"))
        self.refreshView.clicked.connect(self._refreshRequested)

        # Highlight
        self.highlightLabel = NColorLabel(
            self.tr("Highlight Reference"),
            self,
            color=SHARED.theme.helpText,
            scale=NColorLabel.NORMAL_SCALE,
            bold=True,
        )

        self.highlightValue = NComboBox(self)
        self.highlightValue.setEditable(True)
        self.highlightValue.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.highlightValue.setMinCharsWidth(22)
        self.highlightValue.setIconSize(icnSize)
        self.highlightValue.currentIndexChanged.connect(self._highlightChanged)

        if view := self.highlightValue.view():  # pragma: no branch
            view.setIconSize(icnSize)

        if completer := self.highlightValue.completer():  # pragma: no branch
            completer.setCompletionMode(QCompleter.CompletionMode.PopupCompletion)
            completer.setFilterMode(Qt.MatchFlag.MatchContains)
            if popup := completer.popup():  # pragma: no branch
                popup.setIconSize(icnSize)

        if lineEdit := self.highlightValue.lineEdit():  # pragma: no branch
            lineEdit.setClearButtonEnabled(True)
            lineEdit.textChanged.connect(self._highlightTextChanged)
            lineEdit.editingFinished.connect(self._highlightEditingFinished)

        # Assemble
        self.topBox = QHBoxLayout()
        self.topBox.addWidget(self.titleLabel)
        self.topBox.addSpacing(8)
        self.topBox.addWidget(self.novelValue)
        self.topBox.addSpacing(8)
        self.topBox.addWidget(self.exportData)
        self.topBox.addSpacing(32)
        self.topBox.addWidget(self.manageLabel)
        self.topBox.addSpacing(8)
        self.topBox.addWidget(self.addView)
        self.topBox.addWidget(self.delView)
        self.topBox.addWidget(self.copyView)
        self.topBox.addWidget(self.editView)
        self.topBox.addSpacing(8)
        self.topBox.addWidget(self.refreshView)
        self.topBox.addSpacing(32)
        self.topBox.addWidget(self.highlightLabel)
        self.topBox.addSpacing(8)
        self.topBox.addWidget(self.highlightValue)
        self.topBox.addStretch(1)
        self.topBox.setContentsMargins(4, 4, 0, 0)
        self.topBox.setSpacing(4)

        self.outerBox = QVBoxLayout()
        self.outerBox.addLayout(self.topBox)
        self.outerBox.addWidget(self.tabMain)
        self.outerBox.setContentsMargins(0, 0, 0, 0)
        self.outerBox.setSpacing(8)

        self.setLayout(self.outerBox)
        self._setProjectControls(False)

        logger.debug("Ready: GuiStoryView")

    ##
    #  Methods
    ##

    def updateTheme(self) -> None:
        """Update theme elements."""
        self.titleLabel.setTextColors(color=SHARED.theme.helpText)
        self.manageLabel.setTextColors(color=SHARED.theme.helpText)
        self.highlightLabel.setTextColors(color=SHARED.theme.helpText)
        self.novelValue.updateTheme()
        self.refreshView.refreshTheme()
        self.exportData.refreshTheme()
        self.addView.refreshTheme()
        self.delView.refreshTheme()
        self.copyView.refreshTheme()
        self.editView.refreshTheme()
        self.tabMain.refreshTheme()
        self.highlightValue.updateStyle()
        if self._views is not None:
            self._refreshTagList(force=True)
        for view in self._iterViews():
            view.updateTheme()
        for dialog in self._iterSettingsDialogs():
            dialog.updateTheme()
        self._refreshCurrentView()

    def initSettings(self) -> None:
        """Apply changes to the preferences."""
        for view in self._iterViews():
            view.initSettings()

    def openProjectTasks(self) -> None:
        """Run open project tasks. The views are loaded in viewStory."""
        self.novelValue.refreshNovelList()
        self.novelValue.setHandle(SHARED.project.data.getLastHandle("story"))
        self._setProjectControls(True)

    def closeProjectTasks(self) -> None:
        """Run closing project tasks."""
        if self._views is not None:
            for widget in self._iterViews():
                widget.saveViewState()
            current = self.tabMain.currentWidget()
            lastView = current.settings.viewID if isinstance(current, GuiStoryViewBase) else ""
            highlight = next(iter(self._highlight), "")
            self._views.setStoryViewsState(lastView, highlight, [v.settings.viewID for v in self._iterViews()])
        while self.tabMain.count() > 0:
            self._removeTab(0)

        # Tabs are removed first so that saving from a dialog rebuilds nothing
        self._closeSettingsDialogs()
        self._views = None
        self._stale.clear()
        self._highlight = set()
        self._tagsRevision = -1

        self.highlightValue.blockSignals(True)
        self.highlightValue.clear()
        self.highlightValue.blockSignals(False)

        # Clearing must not emit a change, as it would reset the last handle
        self.novelValue.blockSignals(True)
        self.novelValue.clear()
        self.novelValue.blockSignals(False)
        self._setProjectControls(False)

    def viewStory(self) -> None:
        """Load the views if needed, and refresh the current view."""
        if self._views is None and SHARED.hasProject:
            self._loadViews()
        self._refreshCurrentView()

    def cycleTabs(self) -> None:
        """Switch to the next view tab, wrapping around."""
        if (count := self.tabMain.count()) > 1:
            self.tabMain.setCurrentIndex((self.tabMain.currentIndex() + 1) % count)

    ##
    #  Public Slots
    ##

    @pyqtSlot()
    def indexHasAppeared(self) -> None:
        """Refresh the current view when the index is loaded or rebuilt."""
        self._refreshCurrentView()

    @pyqtSlot(str, Enum)
    def updateRootItem(self, tHandle: str, change: nwChange) -> None:
        """Refresh the novel selector when a root folder changes."""
        self.novelValue.refreshNovelList()

    ##
    #  Private Slots
    ##

    @pyqtSlot(str)
    def _novelValueChanged(self, tHandle: str) -> None:
        """Rebuild the current view for the newly selected novel folder."""
        SHARED.project.data.setLastHandle(tHandle or None, "story")
        self._refreshCurrentView()

    @pyqtSlot()
    def _refreshRequested(self) -> None:
        """Force a rebuild of the current view."""
        self._refreshCurrentView(force=True)

    @pyqtSlot(int)
    def _currentViewChanged(self, index: int) -> None:
        """Refresh the view that was switched to."""
        self._refreshCurrentView()

    @pyqtSlot(int)
    def _highlightChanged(self, index: int) -> None:
        """Highlight the selected reference in all views."""
        tag = self.highlightValue.itemData(index)
        self._highlight = {tag} if tag else set()
        for view in self._iterViews():
            view.setHighlight(self._highlight)

    @pyqtSlot(str)
    def _highlightTextChanged(self, text: str) -> None:
        """Clear the highlight when the text is cleared."""
        if not text and self.highlightValue.currentIndex() > 0:
            self.highlightValue.setCurrentIndex(0)

    @pyqtSlot()
    def _highlightEditingFinished(self) -> None:
        """Revert text that does not match a reference."""
        combo = self.highlightValue
        if combo.findText(combo.currentText()) < 0:
            combo.setEditText(combo.itemText(combo.currentIndex()))

    @pyqtSlot()
    def _addNewView(self) -> None:
        """Add a new outline view."""
        self._addView(OutlineViewSettings())

    @pyqtSlot()
    def _copyCurrentView(self) -> None:
        """Duplicate the current view."""
        if isinstance(current := self.tabMain.currentWidget(), GuiStoryViewBase):
            self._addView(StoryViewSettings.duplicate(current.settings))

    @pyqtSlot()
    def _deleteCurrentView(self) -> None:
        """Delete the current view."""
        if (
            self._views is not None
            and isinstance(current := self.tabMain.currentWidget(), GuiStoryViewBase)
            and SHARED.question(self.tr("Delete view '{0}'?").format(current.settings.name))
        ):
            self._closeSettingsDialogs(current.settings.viewID)
            self._views.removeStoryView(current.settings.viewID)
            self._stale.discard(current.settings.viewID)
            self._removeTab(self.tabMain.currentIndex())

    @pyqtSlot()
    def _editCurrentView(self) -> None:
        """Open or activate the settings dialog for the current view."""
        if isinstance(current := self.tabMain.currentWidget(), GuiStoryViewBase) and (
            dialogClass := current.settingsDialog()
        ):
            viewID = current.settings.viewID
            for dialog in self._iterSettingsDialogs():
                if dialog.viewID == viewID:
                    dialog.activateDialog()
                    return
            current.saveViewState()
            dialog = dialogClass(SHARED.mainGui, current.settings)
            dialog.newSettingsReady.connect(self._applyViewSettings)
            dialog.activateDialog()

    @pyqtSlot(StoryViewSettings)
    def _applyViewSettings(self, settings: StoryViewSettings) -> None:
        """Save new settings from a settings dialog."""
        if self._views is not None and (view := self._views.getStoryView(settings.viewID)):
            rebuild = settings.changed
            view.updateSettings(settings)
            self._views.setStoryView(view)
            for widget in self._iterViews():
                if widget.settings is view:
                    self.tabMain.setTabText(self.tabMain.indexOf(widget), view.name)
            if rebuild:
                self._stale.add(view.viewID)
                self._refreshCurrentView()

    @pyqtSlot()
    def _exportData(self) -> None:
        """Export the story outline data as a CSV file."""
        name = CONFIG.lastPath("outline") / f"{SHARED.project.data.fileSafeName}.csv"
        if path := QFileDialog.getSaveFileName(
            self, self.tr("Save Outline As"), str(name), formatFileFilter(["*.csv", "*"])
        )[0]:
            CONFIG.setLastPath("outline", path)
            logger.info("Writing CSV file: %s", path)
            with open(path, mode="w", newline="", encoding="utf-8") as csvFile:
                writer = csv.writer(csvFile, dialect="excel", quoting=csv.QUOTE_ALL)
                writer.writerows(self._dumpNovelData(self.novelValue.handle))

    ##
    #  Internal Functions
    ##

    def _loadViews(self) -> None:
        """Load the views collection and populate the tabs."""
        views = StoryViewCollection(SHARED.project)
        if len(views) == 0:
            outline = OutlineViewSettings()
            outline.setOrder(0)
            views.setStoryView(outline)
            beatsheet = BeatSheetViewSettings()
            beatsheet.setOrder(1)
            views.setStoryView(beatsheet)
        self._views = views
        self._highlight = {views.highlight} if views.highlight else set()

        # The current view is refreshed by the caller, not on tab change
        self.tabMain.blockSignals(True)
        for view in views.storyViews():
            index = self._addTab(view)
            if view.viewID == views.lastView:
                self.tabMain.setCurrentIndex(index)
        self.tabMain.blockSignals(False)

    def _addView(self, view: StoryViewSettings) -> None:
        """Add a new view to the collection, and switch to it."""
        if self._views is not None:
            view.setOrder(max((v.order for v in self._views.storyViews()), default=-1) + 1)
            self._views.setStoryView(view)
            if (index := self._addTab(view)) >= 0:  # pragma: no branch
                self.tabMain.setCurrentIndex(index)

    def _addTab(self, view: StoryViewSettings) -> int:
        """Add a tab for a view, and return its index."""
        if viewClass := VIEW_CLASSES.get(type(view)):
            widget = viewClass(self, view)
            widget.setHighlight(self._highlight)
            widget.openDocumentRequest.connect(self.openDocumentRequest)
            return self.tabMain.addTab(widget, view.name)
        return -1

    def _removeTab(self, index: int) -> None:
        """Remove a tab and release its widget."""
        if widget := self.tabMain.widget(index):  # pragma: no branch
            self.tabMain.removeTab(index)
            widget.setParent(None)

    def _setProjectControls(self, enabled: bool) -> None:
        """Enable or disable the controls that need an open project."""
        self.exportData.setEnabled(enabled)
        self.addView.setEnabled(enabled)
        self.delView.setEnabled(enabled)
        self.copyView.setEnabled(enabled)
        self.editView.setEnabled(enabled)
        self.refreshView.setEnabled(enabled)
        self.highlightValue.setEnabled(enabled)
        if not enabled:
            self.novelValue.setEnabled(False)

    def _closeSettingsDialogs(self, viewID: Optional[str] = None) -> None:
        """Close all settings dialogs, or discard the one for a view."""
        for dialog in self._iterSettingsDialogs():
            if viewID is None:
                dialog.close()
            elif dialog.viewID == viewID:
                dialog.discardAndClose()

    def _iterSettingsDialogs(self) -> Iterable[GuiStorySettingsBase]:
        """Iterate over the open view settings dialogs."""
        for obj in SHARED.mainGui.children():
            if isinstance(obj, GuiStorySettingsBase):
                yield obj

    def _iterViews(self) -> Iterable[GuiStoryViewBase]:
        """Iterate over the view widgets in tab order."""
        for i in range(self.tabMain.count()):
            if isinstance(view := self.tabMain.widget(i), GuiStoryViewBase):  # pragma: no branch
                yield view

    def _refreshCurrentView(self, force: bool = False) -> None:
        """Refresh the current view, if loaded and visible."""
        if (
            self._views is not None
            and self.isVisible()
            and isinstance(current := self.tabMain.currentWidget(), GuiStoryViewBase)
        ):
            viewID = current.settings.viewID
            current.refresh(self.novelValue.handle, force=force or viewID in self._stale)
            self._stale.discard(viewID)
            self._refreshTagList()

    def _refreshTagList(self, force: bool = False) -> None:
        """Rebuild the highlight list if the index has changed."""
        index = SHARED.project.index
        if force or index.indexRevision != self._tagsRevision:
            self._tagsRevision = index.indexRevision
            current = next(iter(self._highlight), "")
            combo = self.highlightValue
            combo.blockSignals(True)
            combo.clear()
            combo.addItem("", "")
            for tag, name, tClass, _, _ in sorted(index.getTagsData(), key=lambda x: x[1].lower()):
                iClass = nwItemClass.__members__.get(tClass, nwItemClass.NO_CLASS)
                combo.addItem(SHARED.theme.getIcon(nwLabels.CLASS_ICON[iClass]), name, tag)
            combo.setCurrentData(current, "")
            combo.blockSignals(False)
            if combo.currentData() != current:
                self._highlightChanged(combo.currentIndex())

    def _dumpNovelData(self, rootHandle: Optional[str]) -> list[list[str | int]]:
        """Dump all novel data into a table."""
        project = SHARED.project
        index = project.index
        sLabel = trLabel(nwStdLabel.STORY_STRUCTURE)
        nLabel = trLabel(nwStdLabel.NOTE)
        sKeys = sorted(index.getStoryKeys())
        nKeys = sorted(index.getNoteKeys())
        sMatch = [f"story.{k}" for k in sKeys]
        nMatch = [f"note.{k}" for k in nKeys]
        sHeaders = [f"{sLabel} ({k})" for k in sKeys]
        nHeaders = [f"{nLabel} ({k})" for k in nKeys]

        data: list[list[str | int]] = [
            [
                "H",
                self.tr("Title"),
                self.tr("Document"),
                self.tr("Line"),
                self.tr("Status"),
                trStats(nwLabels.STATS_NAME[nwStats.CHARS]),
                trStats(nwLabels.STATS_NAME[nwStats.WORDS]),
                trStats(nwLabels.STATS_NAME[nwStats.PARAGRAPHS]),
                *(trConst(nwLabels.KEY_NAME[k]) for k in nwKeyWords.CAN_LOOKUP),
                trLabel(nwStdLabel.SYNOPSIS),
                *sHeaders,
                *nHeaders,
            ]
        ]

        for tHandle, _, hItem in index.iterNovelStructure(rHandle=rootHandle, activeOnly=True):
            if hItem.level != "H0" and (nwItem := project.tree[tHandle]):
                refs = hItem.getReferences()
                comments = hItem.comments
                data.append([
                    hItem.level,
                    hItem.title,
                    nwItem.itemName,
                    hItem.line,
                    nwItem.getImportStatus()[0],
                    hItem.charCount,
                    hItem.wordCount,
                    hItem.paraCount,
                    *(", ".join(refs[k]) for k in nwKeyWords.CAN_LOOKUP),
                    hItem.synopsis,
                    *(comments.get(k, "") for k in sMatch),
                    *(comments.get(k, "") for k in nMatch),
                ])

        return data
