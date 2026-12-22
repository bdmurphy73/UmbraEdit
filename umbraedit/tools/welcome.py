"""
UmbraEdit - GUI Welcome Dialog
================================

This file is a part of UmbraEdit.

Copyright (C) 2023 Veronica Berglyd Olsen and novelWriter contributors.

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
Changes: The welcome dialog can build a project from the form, import a Word document, rename a
project and report project conflicts.
"""  # noqa

from __future__ import annotations

import logging
import shutil
import tempfile

from datetime import datetime
from pathlib import Path
from typing import NamedTuple, Optional, Union

from PyQt6.QtCore import QAbstractListModel, QModelIndex, QObject, QPoint, QRect, QSize, Qt, pyqtSignal, pyqtSlot
from PyQt6.QtGui import QAction, QCloseEvent, QKeyEvent, QPainter, QPaintEvent, QPalette, QPen, QShortcut
from PyQt6.QtWidgets import (
    QApplication,
    QFileDialog,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QListView,
    QMenu,
    QMessageBox,
    QScrollArea,
    QStackedWidget,
    QStyle,
    QStyledItemDelegate,
    QStyleOptionViewItem,
    QVBoxLayout,
    QWidget,
)

from umbraedit import CONFIG, SHARED
from umbraedit.common import formatInt, makeFileNameSafe, qtAddAction, safeIsFile
from umbraedit.constants import nwFiles
from umbraedit.core.coretools import (
    ProjectBuilder,
    containsProjectLock,
    isValidProjectFolder,
    replacePath,
    scanProjectFolder,
)
from umbraedit.dialogs.projectconflict import GuiProjectConflict, ProjectConflictAction
from umbraedit.enum import nwItemClass, nwStandardButton
from umbraedit.extensions.configlayout import NColorLabel, NWrappedWidgetBox
from umbraedit.extensions.modified import NDialog, NIconButton, NSpinBox
from umbraedit.extensions.switch import NSwitch
from umbraedit.extensions.versioninfo import VersionInfoWidget
from umbraedit.types import (
    QtAccessibleTextRole,
    QtAlignLeft,
    QtAlignRightTop,
    QtDisplayRole,
    QtKeyDown,
    QtKeyEnter,
    QtKeyReturn,
    QtKeyUp,
    QtScrollAsNeeded,
    QtSelected,
    QtWidgetShortcut,
)

logger = logging.getLogger(__name__)

PANEL_ALPHA = 178
SAMPLE_KEY = "%CREATE_SAMPLE%"
SAMPLE_NAME = "UmbraEdit_Sample"


class GuiWelcome(NDialog):
    """GUI: Welcome Dialog.

    This is the main dialog shown when UmbraEdit launches or when the
    user wants to create or open another project.
    """

    openProjectRequest = pyqtSignal(Path)

    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent=parent)

        logger.debug("Create: GuiWelcome")
        self.setObjectName("GuiWelcome")

        self.setWindowTitle(self.tr("Welcome"))
        self.setMinimumWidth(650)
        self.setMinimumHeight(450)
        self.resize(*CONFIG.welcomeWinSize)

        # Elements
        # ========

        self.bgImage = SHARED.theme.getDecoration("welcome")
        self.nwImage = SHARED.theme.getDecoration("nw-text", h=36)

        self.nwLogo = QLabel(self)
        self.nwLogo.setPixmap(SHARED.theme.getPixmap("umbraedit", 128, 128))

        self.nwLabel = QLabel(self)
        self.nwLabel.setPixmap(self.nwImage)

        self.nwInfo = VersionInfoWidget(self)

        self.tabOpen = _OpenProjectPage(self)
        self.tabOpen.openProjectRequest.connect(self._openProjectPath)

        self.tabNew = _NewProjectPage(self)
        self.tabNew.openProjectRequest.connect(self._openProjectPath)

        self.mainStack = QStackedWidget(self)
        self.mainStack.addWidget(self.tabOpen)
        self.mainStack.addWidget(self.tabNew)

        # Buttons
        # =======

        self.btnList = SHARED.theme.getStandardButton(nwStandardButton.LIST, self)
        self.btnList.clicked.connect(self._showOpenProjectPage)

        self.btnNew = SHARED.theme.getStandardButton(nwStandardButton.NEW, self)
        self.btnNew.clicked.connect(self._showNewProjectPage)

        self.btnBrowse = SHARED.theme.getStandardButton(nwStandardButton.BROWSE, self)
        self.btnBrowse.clicked.connect(self._browseForProject)

        self.btnCancel = SHARED.theme.getStandardButton(nwStandardButton.CANCEL, self)
        self.btnCancel.clicked.connect(self.closeDialog)

        self.btnCreate = SHARED.theme.getStandardButton(nwStandardButton.CREATE, self)
        self.btnCreate.clicked.connect(self.tabNew.createNewProject)

        self.btnOpen = SHARED.theme.getStandardButton(nwStandardButton.OPEN, self)
        self.btnOpen.clicked.connect(self._openSelectedItem)

        self.btnBox = QHBoxLayout()
        self.btnBox.addStretch(1)
        self.btnBox.addWidget(self.btnList)
        self.btnBox.addWidget(self.btnNew)
        self.btnBox.addWidget(self.btnBrowse)
        self.btnBox.addWidget(self.btnCancel)
        self.btnBox.addWidget(self.btnCreate)
        self.btnBox.addWidget(self.btnOpen)
        self._setButtonVisibility()

        # Assemble
        # ========

        self.innerBox = QVBoxLayout()
        self.innerBox.addSpacing(16)
        self.innerBox.addWidget(self.nwLabel)
        self.innerBox.addWidget(self.nwInfo)
        self.innerBox.addSpacing(8)
        self.innerBox.addWidget(self.mainStack)
        self.innerBox.addSpacing(16)
        self.innerBox.addLayout(self.btnBox)

        self.outerBox = QHBoxLayout()
        self.outerBox.addWidget(self.nwLogo, 3, QtAlignRightTop)
        self.outerBox.addLayout(self.innerBox, 9)
        self.outerBox.setContentsMargins(128, 48, 24, 48)

        self.setLayout(self.outerBox)
        self.setSizeGripEnabled(True)

        logger.debug("Ready: GuiWelcome")

    def __del__(self) -> None:  # pragma: no cover
        """Class destructor."""
        logger.debug("Delete: GuiWelcome")

    ##
    #  Events
    ##

    def paintEvent(self, event: QPaintEvent) -> None:
        """Overload the paint event to draw the background image."""
        hWin = self.height()
        hPix = min(hWin, 600)
        tMode = Qt.TransformationMode.SmoothTransformation
        painter = QPainter(self)
        painter.drawPixmap(0, hWin - hPix, self.bgImage.scaledToHeight(hPix, tMode))
        painter.end()
        super().paintEvent(event)

    def closeEvent(self, event: QCloseEvent) -> None:
        """Capture the user closing the window and save settings."""
        self._saveSettings()
        event.accept()
        self.softDelete()

    ##
    #  Private Slots
    ##

    @pyqtSlot()
    def _showNewProjectPage(self) -> None:
        """Show the create new project page."""
        self.mainStack.setCurrentWidget(self.tabNew)
        self._setButtonVisibility()
        self.tabNew.enterForm()

    @pyqtSlot()
    def _showOpenProjectPage(self) -> None:
        """Show the open exiting project page."""
        self.mainStack.setCurrentWidget(self.tabOpen)
        self._setButtonVisibility()

    @pyqtSlot()
    def _browseForProject(self) -> None:
        """Browse for a project to open."""
        if path := SHARED.getProjectFolder(self, CONFIG.projectFolder()):
            self._openProjectPath(path)

    @pyqtSlot()
    def _openSelectedItem(self) -> None:
        """Open the currently selected project item."""
        if self.mainStack.currentWidget() == self.tabOpen:
            self.tabOpen.openSelectedItem()

    @pyqtSlot(Path)
    def _openProjectPath(self, path: Path) -> None:
        """Emit a project open signal."""
        if isinstance(path, Path):
            # Hide before emitting the open project signal so that any
            # close/backup dialogs don't pop up over it.
            self.hide()
            self.openProjectRequest.emit(path)
        self.close()

    ##
    #  Internal Functions
    ##

    def _saveSettings(self) -> None:
        """Save the user GUI settings."""
        logger.debug("Saving State: GuiWelcome")
        CONFIG.setWelcomeWinSize(self.geometry())

    def _setButtonVisibility(self) -> None:
        """Change the visibility of the dialog buttons."""
        listMode = self.mainStack.currentWidget() == self.tabOpen
        self.btnList.setVisible(not listMode)
        self.btnNew.setVisible(listMode)
        self.btnBrowse.setVisible(listMode)
        self.btnCreate.setVisible(not listMode)
        self.btnOpen.setVisible(listMode)
        if listMode:
            self.btnOpen.setFocus()
        else:
            self.btnCreate.setFocus()


class _OpenProjectPage(QWidget):
    openProjectRequest = pyqtSignal(Path)

    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent=parent)

        # Panel Background
        baseCol = self.palette().base().color()
        baseCol.setAlpha(PANEL_ALPHA)
        basePalette = self.palette()
        basePalette.setColor(QPalette.ColorRole.Base, baseCol)

        # List View
        self.listModel = _ProjectListModel(self)
        self.itemDelegate = _ProjectListItem(self)

        self.listWidget = QListView(self)
        self.listWidget.setItemDelegate(self.itemDelegate)
        self.listWidget.setModel(self.listModel)
        self.listWidget.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.listWidget.setFrameStyle(QFrame.Shape.NoFrame)
        self.listWidget.setPalette(basePalette)
        self.listWidget.clicked.connect(self._projectSelected)
        self.listWidget.doubleClicked.connect(self._projectDoubleClicked)
        self.listWidget.customContextMenuRequested.connect(self._openContextMenu)

        if selectionModel := self.listWidget.selectionModel():  # pragma: no branch
            selectionModel.currentChanged.connect(self._selectionChange)

        # Info / Tool
        self.aMissing = QAction(self)
        self.aMissing.setIcon(SHARED.theme.getIcon("alert_warn:warning"))
        self.aMissing.setToolTip(self.tr("The project path is not reachable."))

        self.selectedPath = QLineEdit(self)
        self.selectedPath.setReadOnly(True)
        self.selectedPath.setFrame(False)
        self.selectedPath.setPalette(basePalette)
        self.selectedPath.setTextMargins(4, 4, 4, 4)
        self.selectedPath.addAction(self.aMissing, QLineEdit.ActionPosition.TrailingPosition)
        self._trPath = self.tr("Path")

        self.keyEnter = QShortcut(self.listWidget)
        self.keyEnter.setKeys([QtKeyEnter, QtKeyReturn])
        self.keyEnter.setContext(QtWidgetShortcut)
        self.keyEnter.activated.connect(self.openSelectedItem)

        self.keyDelete = QShortcut(self)
        self.keyDelete.setKey("Del")
        self.keyDelete.activated.connect(self._deleteSelectedItem)

        # Assemble
        self.outerBox = QVBoxLayout()
        self.outerBox.addWidget(self.listWidget)
        self.outerBox.addWidget(self.selectedPath)
        self.outerBox.setContentsMargins(0, 0, 0, 0)

        self.setLayout(self.outerBox)

        self._selectFirstItem()

    ##
    #  Events
    ##

    def keyPressEvent(self, event: Optional[QKeyEvent]) -> None:
        """Capture key press events."""
        if event and event.key() in (QtKeyUp, QtKeyDown):
            self.listWidget.setFocus()
            self.listWidget.keyPressEvent(event)
        else:
            super().keyPressEvent(event)

    ##
    #  Public Slots
    ##

    @pyqtSlot()
    def openSelectedItem(self) -> None:
        """Open the currently selected project item."""
        if (sel := self.listWidget.selectedIndexes()) and (entry := self.listModel.entry(sel[0])):
            self._processOpenProjectRequest(entry.path)

    ##
    #  Private Slots
    ##

    @pyqtSlot(QModelIndex, QModelIndex)
    def _selectionChange(self, current: QModelIndex, previous: QModelIndex) -> None:
        """Process user changing which item is selected."""
        self._projectSelected(current)

    @pyqtSlot(QModelIndex)
    def _projectSelected(self, index: QModelIndex) -> None:
        """Process single click on project item."""
        value = entry.path if (entry := self.listModel.entry(index)) else ""
        value = "" if value == SAMPLE_KEY else value
        text = f"{self._trPath}: {value}"
        self.selectedPath.setText(text)
        self.selectedPath.setToolTip(text)
        self.selectedPath.setCursorPosition(0)
        self.aMissing.setVisible(value != "" and not safeIsFile(Path(value) / nwFiles.PROJ_FILE))

    @pyqtSlot(QModelIndex)
    def _projectDoubleClicked(self, index: QModelIndex) -> None:
        """Process double click on project item."""
        if entry := self.listModel.entry(index):
            self._processOpenProjectRequest(entry.path)

    @pyqtSlot()
    def _deleteSelectedItem(self) -> None:
        """Delete the currently selected project item."""
        if (sel := self.listWidget.selectedIndexes()) and (entry := self.listModel.entry(sel[0])):
            if not entry.recent:
                # The project is listed because it is in the project folder,
                # so there is nothing to remove from the recent list.
                # We can offer to delete the project files.
                text = self.tr("Delete '{0}' and its files permanently? This cannot be undone.").format(entry.title)
                if SHARED.question(text, warn=True):
                    try:
                        shutil.rmtree(entry.path)
                        self.listModel.removeEntry(sel[0])
                    except OSError as exc:
                        SHARED.error(self.tr("Could not delete the project."), exc=exc)
                self._selectFirstItem()
                return

            # Project is in recent list - offer choices
            if entry.scanned:
                # Project is in project folder and recent list - offer three choices
                text = self.tr(
                    "How would you like to remove '{0}'?\n\n"
                    "'Remove from list' - removes from recent list but keeps in project folder\n"
                    "'Remove completely' - removes from list entirely\n"
                    "'Remove and delete' - removes from list and deletes project files"
                ).format(entry.title)

                msgBox = QMessageBox(self)
                msgBox.setWindowTitle(self.tr("Remove Project"))
                msgBox.setText(text)
                msgBox.setIcon(QMessageBox.Icon.Question)
                btnRemoveFromList = msgBox.addButton(self.tr("Remove from list"), QMessageBox.ButtonRole.AcceptRole)
                btnRemoveCompletely = msgBox.addButton(
                    self.tr("Remove completely"), QMessageBox.ButtonRole.DestructiveRole
                )
                btnRemoveAndDelete = msgBox.addButton(
                    self.tr("Remove and delete"), QMessageBox.ButtonRole.DestructiveRole
                )
                msgBox.addButton(self.tr("Cancel"), QMessageBox.ButtonRole.RejectRole)
                msgBox.exec()

                if msgBox.clickedButton() == btnRemoveFromList:
                    # Remove from recent cache only, keep in list (recent=False)
                    self.listModel.removeEntry(sel[0], force=False)
                elif msgBox.clickedButton() == btnRemoveCompletely:
                    # Remove completely from list and recent cache
                    self.listModel.removeEntry(sel[0], force=True)
                elif msgBox.clickedButton() == btnRemoveAndDelete:
                    try:
                        shutil.rmtree(entry.path)
                        self.listModel.removeEntry(sel[0], force=True)
                    except OSError as exc:
                        SHARED.error(self.tr("Could not delete the project."), exc=exc)
            else:
                # Only in recent list, not in project folder
                text = self.tr(
                    "Remove '{0}' from the recent projects list? The project files will not be deleted."
                ).format(entry.title)
                if SHARED.question(text):
                    self.listModel.removeEntry(sel[0], force=True)

            self._selectFirstItem()

    @pyqtSlot("QPoint")
    def _openContextMenu(self, pos: QPoint) -> None:
        """Open the custom context menu."""
        ctxMenu = QMenu(self)
        ctxMenu.setObjectName("ContextMenu")  # Used for testing
        action = qtAddAction(ctxMenu, self.tr("Open Project"))
        action.triggered.connect(self.openSelectedItem)
        if sel := self.listWidget.selectedIndexes():
            entry = self.listModel.entry(sel[0])
            if entry and entry.recent:
                action = qtAddAction(ctxMenu, self.tr("Remove Project"))
                action.triggered.connect(self._deleteSelectedItem)
        ctxMenu.exec(self.mapToGlobal(pos))
        ctxMenu.setParent(None)

    ##
    #  Internal Functions
    ##

    def _processOpenProjectRequest(self, path: str) -> None:
        """Process an open project request which may involve create."""
        if path == SAMPLE_KEY:
            if location := SHARED.getProjectFolder(self, CONFIG.homePath()):
                sample = location / SAMPLE_NAME
                data = {
                    "name": SAMPLE_NAME,
                    "path": sample,
                    "sample": True,
                }
                builder = ProjectBuilder()
                if builder.buildProject(data):
                    self.openProjectRequest.emit(sample)
            else:
                SHARED.error(self.tr("You must select a location for the example project."))
                return
        else:
            self.openProjectRequest.emit(Path(path))

    def _selectFirstItem(self) -> None:
        """Select the first item, if any are available."""
        index = self.listModel.index(0)
        self.listWidget.setCurrentIndex(index)
        self._projectSelected(index)


class _ProjectListItem(QStyledItemDelegate):
    __slots__ = ("_dFont", "_dPen", "_hPx", "_icon", "_pPx", "_tFont")

    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent=parent)

        fPx = SHARED.theme.fontPixelSize
        tPx = SHARED.theme.fontPixelSizeLarge
        iPx = tPx + fPx

        self._pPx = (iPx + 4, tPx + 4)  # Painter coordinates
        self._hPx = 8 + tPx + fPx  # Fixed height

        self._tFont = SHARED.theme.guiFontLargeB
        self._dFont = SHARED.theme.guiFont
        self._dPen = QPen(SHARED.theme.helpText)

        self._icon = SHARED.theme.getPixmap("proj_nwx", iPx, iPx)

    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index: QModelIndex) -> None:
        """Paint a project entry on the canvas."""
        if isinstance(entry := index.data(QtDisplayRole), _ProjectListEntry):  # pragma: no branch
            rect = option.rect
            tFlag = Qt.TextFlag.TextSingleLine
            x, y = self._pPx

            painter.save()
            if bool(option.state & QtSelected):
                painter.setOpacity(0.25)
                painter.fillRect(rect, QApplication.palette().text())
                painter.setOpacity(1.0)

            direction = option.direction
            iconRect = QStyle.visualRect(direction, rect, QRect(QPoint(2, rect.top() + 6), self._icon.size()))
            painter.drawPixmap(iconRect.topLeft(), self._icon)
            painter.setFont(self._tFont)
            painter.drawText(QStyle.visualRect(direction, rect, rect.adjusted(x, 4, 0, 0)), tFlag, entry.title)
            painter.setFont(self._dFont)
            painter.setPen(self._dPen)
            painter.drawText(QStyle.visualRect(direction, rect, rect.adjusted(x, y, 0, 0)), tFlag, entry.details)
            painter.restore()

    def sizeHint(self, opt: QStyleOptionViewItem, index: QModelIndex) -> QSize:
        """Set the size hint to fixed height."""
        return QSize(opt.rect.width(), self._hPx)


class _ProjectListEntry(NamedTuple):
    title: str
    path: str
    details: str
    accessible: str
    recent: bool = True
    scanned: bool = False
    projectName: str = ""


def _projectPathKey(path: str | Path) -> str:
    """Return a canonical key for comparing project paths."""
    try:
        return str(Path(path).expanduser().resolve())
    except Exception:  # pragma: no cover
        return str(path)


class _ProjectListModel(QAbstractListModel):
    __slots__ = ("_data",)

    def __init__(self, parent: QObject) -> None:
        super().__init__(parent=parent)

        self._data: list[_ProjectListEntry] = []

        words = self.tr("Word Count")
        opened = self.tr("Last Opened")
        modified = self.tr("Last Modified")

        recent = {
            _projectPathKey(path): (path, title, count, time)
            for path, title, count, time in CONFIG.recentProjects.listEntries()
        }

        # Collect the projects, and the time stamp to sort them by
        records: list[tuple[float, _ProjectListEntry]] = []
        scanned: set[str] = set()

        # Projects in the project folder
        for project in scanProjectFolder(CONFIG.projectFolder()):
            path = str(project.path)
            key = _projectPathKey(path)
            if key in scanned:
                continue
            scanned.add(key)
            name = project.name or project.path.name
            if info := recent.get(key):
                _, title, count, time = info
                when = CONFIG.localDate(datetime.fromtimestamp(time))
                details = f"{opened}: {when}, {words}: {formatInt(count)}"
                accessible = f"{title}, {opened} {when}, {words} {formatInt(count)}"
                stamp = time
            else:
                when = CONFIG.localDate(datetime.fromtimestamp(project.time))
                details = f"{modified}: {when}"
                accessible = f"{name}, {modified} {when}"
                title = name
                stamp = project.time
            records.append((
                stamp,
                _ProjectListEntry(
                    title=title,
                    path=path,
                    details=details,
                    accessible=accessible,
                    recent=key in recent,
                    scanned=True,
                    projectName=name,
                ),
            ))

        # Recent projects that are not in the project folder
        for key, (path, title, count, time) in recent.items():
            if key in scanned:
                continue
            when = CONFIG.localDate(datetime.fromtimestamp(time))
            records.append((
                time,
                _ProjectListEntry(
                    title=title,
                    path=path,
                    details=f"{opened}: {when}, {words}: {formatInt(count)}",
                    accessible=f"{title}, {opened} {when}, {words} {formatInt(count)}",
                    recent=True,
                ),
            ))

        for _, entry in sorted(records, key=lambda x: x[0], reverse=True):
            self._data.append(entry)

        if not self._data:
            details = self.tr("Select to create an example project")
            self._data.append(
                _ProjectListEntry(
                    title=SAMPLE_NAME,
                    path=SAMPLE_KEY,
                    details=details,
                    accessible=details,
                    recent=False,
                )
            )

    def rowCount(self, parent: Optional[QModelIndex] = None) -> int:
        """Return the size of the model."""
        return len(self._data)

    def entry(self, index: QModelIndex) -> Optional[_ProjectListEntry]:
        """Return an entry in the model."""
        if index.isValid() and 0 <= (idx := index.row()) < len(self._data):
            return self._data[idx]
        return None

    def data(self, index: QModelIndex, role: Qt.ItemDataRole) -> Union[_ProjectListEntry, Optional[str]]:
        """Return data for an individual item."""
        if entry := self.entry(index):
            if role == QtDisplayRole:
                return entry
            elif role == QtAccessibleTextRole:
                return entry.accessible
        return None

    def removeEntry(self, index: QModelIndex, force: bool = False) -> bool:
        """Remove an entry from the recent projects list.

        Args:
            index: The model index of the entry to remove.
            force: If True, completely remove the entry from the model even if
                   the project is still in the project folder. If False (default),
                   only remove from recent cache and keep in list with recent=False
                   when the project is still in the project folder.
        """
        if entry := self.entry(index):
            if not entry.recent:
                return False

            pathKey = _projectPathKey(entry.path)
            for path, _, _, _ in CONFIG.recentProjects.listEntries():
                if _projectPathKey(path) == pathKey:
                    CONFIG.recentProjects.remove(path)

            if entry.scanned and not force:
                # The project is still in the project folder, so keep it in
                # the list and show its folder details instead
                try:
                    stamp = (Path(entry.path) / nwFiles.PROJ_FILE).stat().st_mtime
                except OSError:  # pragma: no cover
                    stamp = 0.0
                when = CONFIG.localDate(datetime.fromtimestamp(stamp))
                modified = self.tr("Last Modified")
                title = entry.projectName or Path(entry.path).name
                self._data[index.row()] = entry._replace(
                    recent=False,
                    details=f"{modified}: {when}",
                    accessible=f"{title}, {modified} {when}",
                )
                self.dataChanged.emit(index, index)
            else:
                self.beginRemoveRows(index.parent(), index.row(), index.row())
                self._data.pop(index.row())
                self.endRemoveRows()
            return True
        return False


class _NewProjectPage(QWidget):
    openProjectRequest = pyqtSignal(Path)

    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent=parent)

        # Main Form
        # =========

        self.projectForm = _NewProjectForm(self)

        self.scrollArea = QScrollArea(self)
        self.scrollArea.setWidget(self.projectForm)
        self.scrollArea.setWidgetResizable(True)
        self.scrollArea.setHorizontalScrollBarPolicy(QtScrollAsNeeded)
        self.scrollArea.setVerticalScrollBarPolicy(QtScrollAsNeeded)

        self.enterForm = self.projectForm.enterForm

        # Assemble
        # ========

        self.outerBox = QVBoxLayout()
        self.outerBox.addWidget(self.scrollArea)
        self.outerBox.setContentsMargins(0, 0, 0, 0)

        self.setLayout(self.outerBox)

        # Styles
        # ======

        base = self.palette().base().color()
        base.setAlpha(PANEL_ALPHA)

        panelPalette = self.palette()
        panelPalette.setColor(QPalette.ColorRole.Base, base)
        panelPalette.setColor(QPalette.ColorRole.Window, base)

        self.scrollArea.setFrameStyle(QFrame.Shape.NoFrame)
        self.scrollArea.setPalette(panelPalette)
        self.projectForm.setPalette(panelPalette)

    ##
    #  Public Slots
    ##

    @pyqtSlot()
    def createNewProject(self) -> None:
        """Create a new project from the data in the form."""
        data = self.projectForm.getProjectData()
        if not data.get("name"):
            SHARED.error(self.tr("A project name is required."))
            return

        # Check if the target location is already in use, and if so, let the
        # user decide what to do about it
        overwrite = False
        while True:
            rawPath = str(data.get("path") or "")
            if not rawPath:
                break
            path = Path(rawPath)
            if not self.projectForm.isSafeProjectPath(path):
                SHARED.error(self.tr("The project path must be a direct sub-folder of the selected location."))
                return
            if not self.projectForm.isPathBlocked(path):
                break
            action = GuiProjectConflict.ask(self, path)
            if action is ProjectConflictAction.CANCEL:
                return
            elif action is ProjectConflictAction.RENAME:
                if not self.projectForm.renameProject(path):
                    return
                data = self.projectForm.getProjectData()
                continue
            # Erase and replace
            if self.projectForm.isOpenProject(path):
                SHARED.error(self.tr("The open project must be closed before it can be replaced."))
                return
            if self.projectForm.isLockedProject(path):
                SHARED.error(self.tr("The project is open and cannot be replaced."))
                return
            if data.get("import"):
                # The importer replaces the existing project only after the
                # new project has been built successfully
                overwrite = True
            else:
                if self.projectForm.isCopySource(path, data):
                    SHARED.error(self.tr("The source project cannot be replaced by a copy of self."))
                    return
                overwrite = True
            break

        # Create the project. A replacement is built in a temporary sibling
        # folder first, so the existing project remains intact if the build
        # fails.
        newPath: Optional[Path] = None
        try:
            if importPath := data.get("import"):
                # Create the project from the Word document
                newPath = self.projectForm.importDocument(
                    importPath,
                    data,
                    overwrite=overwrite,
                )
            else:
                newPath = self.projectForm.buildProject(data, replace=overwrite)
        except Exception as exc:
            SHARED.error(self.tr("Could not create the project."), exc=exc)

        if newPath:
            self.openProjectRequest.emit(newPath)
        return


class _NewProjectForm(QWidget):
    FILL_BLANK = 0
    FILL_SAMPLE = 1
    FILL_COPY = 2
    FILL_IMPORT = 3

    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent=parent)

        # Store reference to _NewProjectPage for signal emission (setWidget
        # reparents this widget to the scroll area, so self.parent() won't
        # return _NewProjectPage)
        self._page = parent

        self._basePath = CONFIG.projectFolder()
        self._fillMode = self.FILL_BLANK
        self._copyPath = None
        self._importPath = None

        iPx = SHARED.theme.baseIconHeight
        iSz = SHARED.theme.baseIconSize

        # Project Settings
        # ================

        # Project Name
        self.projName = QLineEdit(self)
        self.projName.setMaxLength(200)
        self.projName.setPlaceholderText(self.tr("Required"))
        self.projName.textChanged.connect(self._updateProjPath)

        self.projNameLabel = QLabel(self.tr("Project Name"), self)
        self.projNameLabel.setBuddy(self.projName)

        # Author
        self.projAuthor = QLineEdit(self)
        self.projAuthor.setMaxLength(200)
        self.projAuthor.setPlaceholderText(self.tr("Optional"))
        # Don't pre-fill from CONFIG.lastAuthor - start fresh for new projects

        self.projAuthorLabel = QLabel(self.tr("Author"), self)
        self.projAuthorLabel.setBuddy(self.projAuthor)

        # Project Path
        self.projPath = QLineEdit(self)
        self.projPath.setReadOnly(True)

        self.browsePath = NIconButton(self, iSz, "browse:system")
        self.browsePath.setToolTip(self.tr("Browse for new project path"))
        self.browsePath.clicked.connect(self._doBrowse)

        self.pathBox = QHBoxLayout()
        self.pathBox.addWidget(self.projPath)
        self.pathBox.addWidget(self.browsePath)

        self.projPathLabel = QLabel(self.tr("Project Path"), self)
        self.projPathLabel.setBuddy(self.projPath)

        # Fill Project
        self.projFill = QLineEdit(self)
        self.projFill.setReadOnly(True)

        self.browseFill = NIconButton(self, iSz, "document_add:add")
        self.browseFill.setToolTip(self.tr("Fill new project"))

        self.fillMenu = QMenu(self.browseFill)

        self.fillBlank = qtAddAction(
            self.fillMenu,
            self.tr("Create a fresh project"),
            icon=SHARED.theme.getIcon("document:file"),
        )
        self.fillBlank.triggered.connect(self._setFillBlank)

        self.fillSample = qtAddAction(
            self.fillMenu,
            self.tr("Create an example project"),
            icon=SHARED.theme.getIcon("document_add:add"),
        )
        self.fillSample.triggered.connect(self._setFillSample)

        self.fillCopy = qtAddAction(
            self.fillMenu,
            self.tr("Copy an existing project"),
            icon=SHARED.theme.getIcon("project_copy:action"),
        )
        self.fillCopy.triggered.connect(self._setFillCopy)

        self.fillImport = qtAddAction(
            self.fillMenu,
            self.tr("Import Word Document (DOCX)"),
            icon=SHARED.theme.getIcon("import:apply"),
        )
        self.fillImport.triggered.connect(self._setFillImport)

        self.browseFill.setMenu(self.fillMenu)

        self.fillBox = QHBoxLayout()
        self.fillBox.addWidget(self.projFill)
        self.fillBox.addWidget(self.browseFill)

        self.projFillLabel = QLabel(self.tr("Prefill Project"), self)
        self.projFillLabel.setBuddy(self.projFill)

        # Project Form
        self.projectForm = QFormLayout()
        self.projectForm.setAlignment(QtAlignLeft)
        self.projectForm.addRow(self.projNameLabel, self.projName)
        self.projectForm.addRow(self.projAuthorLabel, self.projAuthor)
        self.projectForm.addRow(self.projPathLabel, self.pathBox)
        self.projectForm.addRow(self.projFillLabel, self.fillBox)

        # Chapters and Scenes
        # ===================

        self.numChapters = NSpinBox(self, minVal=0, maxVal=200)
        self.numChapters.setFixedNumbersWidth(3)
        self.numChapters.setValue(0)
        self.numChapters.setToolTip(self.tr("Set to 0 to only add scenes"))

        self.chapterBox = NWrappedWidgetBox(self.tr("Add {0} chapter documents"), self.numChapters)
        self.chapterBox.addStretch(1)

        self.numScenes = NSpinBox(self, minVal=0, maxVal=200)
        self.numScenes.setFixedNumbersWidth(3)
        self.numScenes.setValue(0)

        self.sceneBox = NWrappedWidgetBox(self.tr("Add {0} scene documents (to each chapter)"), self.numScenes)
        self.sceneBox.addStretch(1)

        self.novelForm = QVBoxLayout()
        self.novelForm.addLayout(self.chapterBox)
        self.novelForm.addLayout(self.sceneBox)

        # Project Notes
        # =============

        self.addPlot = NSwitch(self, height=iPx)
        self.addPlot.setChecked(True)
        self.addPlot.clicked.connect(self._syncSwitches)

        self.addChar = NSwitch(self, height=iPx)
        self.addChar.setChecked(True)
        self.addChar.clicked.connect(self._syncSwitches)

        self.addWorld = NSwitch(self, height=iPx)
        self.addWorld.setChecked(False)
        self.addWorld.clicked.connect(self._syncSwitches)

        self.addNotes = NSwitch(self, height=iPx)
        self.addNotes.setChecked(False)

        self.notesForm = QFormLayout()
        self.notesForm.setAlignment(QtAlignLeft)
        self.notesForm.addRow(self.tr("Add a folder for plot notes"), self.addPlot)
        self.notesForm.addRow(self.tr("Add a folder for character notes"), self.addChar)
        self.notesForm.addRow(self.tr("Add a folder for location notes"), self.addWorld)
        self.notesForm.addRow(self.tr("Add example notes to the above"), self.addNotes)

        # Assemble
        # ========

        self.lblChSc = NColorLabel(self.tr("Chapters and Scenes"), self, scale=1.15, bold=True)
        self.lblNotes = NColorLabel(self.tr("Project Notes"), self, scale=1.15, bold=True)
        self.lblNew = NColorLabel(self.tr("Create New Project"), self, scale=1.15, bold=True)

        self.extraBox = QVBoxLayout()
        self.extraBox.addWidget(self.lblChSc)
        self.extraBox.addLayout(self.novelForm)
        self.extraBox.addSpacing(16)
        self.extraBox.addWidget(self.lblNotes)
        self.extraBox.addLayout(self.notesForm)
        self.extraBox.setContentsMargins(0, 0, 0, 0)

        self.extraWidget = QWidget(self)
        self.extraWidget.setLayout(self.extraBox)
        self.extraWidget.setContentsMargins(0, 0, 0, 0)

        self.formBox = QVBoxLayout()
        self.formBox.addWidget(self.lblNew)
        self.formBox.addLayout(self.projectForm)
        self.formBox.addSpacing(16)
        self.formBox.addWidget(self.extraWidget)
        self.formBox.addStretch(1)

        self.setLayout(self.formBox)

        self._updateProjPath()
        self._updateFillInfo()

    def enterForm(self) -> None:
        """Focus the project name field when entering the form."""
        self.projName.setFocus()
        self.projName.selectAll()

    def getProjectData(self) -> dict:
        """Collect form data and return it as a dictionary."""
        roots = []
        if self.addPlot.isChecked():
            roots.append(nwItemClass.PLOT)
        if self.addChar.isChecked():
            roots.append(nwItemClass.CHARACTER)
        if self.addWorld.isChecked():
            roots.append(nwItemClass.WORLD)
        return {
            "name": self.projName.text().strip(),
            "author": self.projAuthor.text().strip(),
            "path": self.projPath.text(),
            "blank": self._fillMode == self.FILL_BLANK,
            "sample": self._fillMode == self.FILL_SAMPLE,
            "template": self._copyPath if self._fillMode == self.FILL_COPY else None,
            "import": self._importPath if self._fillMode == self.FILL_IMPORT else None,
            "chapters": self.numChapters.value(),
            "scenes": self.numScenes.value(),
            "roots": roots,
            "notes": self.addNotes.isChecked(),
        }

    def buildProject(
        self,
        data: dict,
        replace: bool = False,
    ) -> Optional[Path]:
        """Create a project, optionally replacing an existing location.

        A replacement is first built in a temporary sibling folder. The
        existing location is only moved aside after the new project has
        been completed successfully, and is restored if the replacement
        cannot be installed.

        Args:
            data: The project data collected from the form.
            replace: Whether an existing target location should be
                replaced by the new project.

        Returns:
            The path of the new project, or None if it could not be built.

        """
        rawPath = str(data.get("path") or "")
        if not rawPath:
            SHARED.error(self.tr("A project path is required."))
            return None

        target = Path(rawPath).expanduser().absolute()
        if not self.isSafeProjectPath(target):
            SHARED.error(self.tr("The project path must be a direct sub-folder of the selected location."))
            return None

        try:
            target.parent.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            SHARED.error(self.tr("Could not create the project folder."), exc=exc)
            return None

        if not replace:
            buildData = dict(data)
            buildData["path"] = target
            builder = ProjectBuilder()
            if not builder.buildProject(buildData):
                return None
            if builder.projPath is None or containsProjectLock(builder.projPath):
                SHARED.error(self.tr("The new project could not be validated."))
                return None
            return builder.projPath

        tempRoot: Optional[Path] = None
        builder: Optional[ProjectBuilder] = None
        try:
            tempRoot = Path(tempfile.mkdtemp(prefix=".umbraedit-project-", dir=str(target.parent)))
            stagedPath = tempRoot / target.name
            stagedData = dict(data)
            stagedData["path"] = stagedPath

            builder = ProjectBuilder()
            if not builder.buildProject(stagedData):
                return None
            if not isValidProjectFolder(stagedPath):
                SHARED.error(self.tr("The new project could not be validated."))
                return None

            # Check again after the potentially lengthy build, in case the
            # project was opened by another process in the meantime.
            if self.isOpenProject(target):
                SHARED.error(self.tr("The open project must be closed before it can be replaced."))
                return None
            if containsProjectLock(target):
                SHARED.error(self.tr("The project became locked and cannot be replaced."))
                return None

            replacePath(stagedPath, target)
            # Move the staged project's recent-project metadata to its
            # final path. This also replaces any stale metadata for the
            # project that was overwritten.
            resolvedTarget = target.resolve()
            if str(target) != str(resolvedTarget):
                CONFIG.recentProjects.remove(target)
            if builder.projPath is None or not CONFIG.recentProjects.move(builder.projPath, resolvedTarget):
                CONFIG.recentProjects.remove(resolvedTarget)
            return target
        except Exception as exc:
            SHARED.error(self.tr("Could not replace the existing project."), exc=exc)
            return None
        finally:
            if builder is not None and builder.projPath is not None:
                # Saving a staged project adds its temporary path to the
                # recent-project cache. Remove that transient entry.
                CONFIG.recentProjects.remove(builder.projPath)
            if tempRoot is not None:
                shutil.rmtree(tempRoot, ignore_errors=True)

    def isSafeProjectPath(self, path: Path) -> bool:
        """Check that a path is a direct child of the selected location.

        This prevents a project name such as ``..`` from resolving to the
        project folder itself, or to one of its parent folders.
        """
        if not path or not path.is_absolute():
            return False
        try:
            base = self._basePath.resolve()
            parent = path.parent.resolve()
            home = Path.home().resolve()
        except Exception:  # pragma: no cover
            return False
        if path.name in ("", ".", "..") or parent != base or path.is_symlink():
            return False
        target = parent / path.name
        return target != home and target not in home.parents

    def isPathBlocked(self, path: Path) -> bool:
        """Check if a path is blocked by an existing file or folder."""
        if not path or not path.is_absolute():
            return False
        try:
            return path.exists() or path.is_symlink()
        except OSError:  # pragma: no cover
            return False

    def isCopySource(self, path: Path, data: dict) -> bool:
        """Check if a target path is also the source of a project copy."""
        source = data.get("template")
        if not isinstance(source, Path):
            return False
        try:
            sourcePath = source.parent.resolve()
            targetPath = path.resolve()
        except Exception:  # pragma: no cover
            return False
        if sourcePath == targetPath:
            return True
        try:
            if sourcePath.samefile(targetPath):
                return True
        except OSError:  # pragma: no cover
            pass
        if source.name == nwFiles.PROJ_FILE:
            # A project file identifies a project folder. Do not allow a
            # replacement target to contain the source project itself.
            return targetPath in sourcePath.parents
        return False

    def isOpenProject(self, path: Path) -> bool:
        """Check if a target path contains the currently open project."""
        if not SHARED.hasProject:
            return False
        current = SHARED.project.storage.storagePath
        if not isinstance(current, Path):
            return False
        try:
            currentPath = current.resolve()
            targetPath = path.resolve()
        except Exception:  # pragma: no cover
            return False
        if currentPath == targetPath:
            return True
        try:
            if currentPath.samefile(targetPath):
                return True
        except OSError:  # pragma: no cover
            pass
        return targetPath in currentPath.parents or currentPath in targetPath.parents

    def isLockedProject(self, path: Path) -> bool:
        """Check if a target path contains an active project lock."""
        return containsProjectLock(path)

    def renameProject(self, path: Path) -> bool:
        """Ask the user for a new project name, and update the form.

        The new project is created in the same folder as the project
        that is being replaced. Returns True if the form was updated.
        """
        name, ok = QInputDialog.getText(
            self,
            self.tr("Change Project Name"),
            self.tr("New project name:"),
            text=self.projName.text() or path.name,
        )
        if not ok:
            return False
        newName = name.strip()
        if not newName:
            SHARED.error(self.tr("A project name is required."))
            return False
        if makeFileNameSafe(newName) in ("", ".", ".."):
            SHARED.error(self.tr("The project name is not valid."))
            return False
        self.projName.setText(newName)
        self._updateProjPath()
        self.projName.setFocus()
        self.projName.selectAll()
        return True

    def importDocument(
        self,
        importPath: Path,
        data: dict,
        overwrite: bool = False,
    ) -> Optional[Path]:
        """Create a new project from a Word document.

        The project is created in the location selected in the form, and
        the path of the new project is returned. If the import fails,
        None is returned.

        """
        from umbraedit.core.coretools import DocxImporter

        rawPath = str(data.get("path") or "")
        if not rawPath:
            SHARED.error(self.tr("A project path is required."))
            return None
        path = Path(rawPath).expanduser().absolute()
        if not self.isSafeProjectPath(path):
            SHARED.error(self.tr("The project path must be a direct sub-folder of the selected location."))
            return None

        SHARED.newStatusMessage(self.tr("Importing Word document..."))
        importer = DocxImporter()
        if not importer.importFile(
            importPath,
            path,
            name=data.get("name") or None,
            author=data.get("author") or None,
            overwrite=overwrite,
        ):
            SHARED.error(
                self.tr("Failed to import the Word document."),
                info=importer.error,
            )
            return None

        SHARED.newStatusMessage(self.tr("Word document imported."))
        return importer.projectPath

    ##
    #  Private Slots
    ##

    @pyqtSlot()
    def _doBrowse(self) -> None:
        """Select a project folder."""
        if path := SHARED.getProjectFolder(self, self._basePath):
            self._basePath = path
            self._updateProjPath()
            CONFIG.setLastPath("project", path)

    @pyqtSlot()
    def _updateProjPath(self) -> None:
        """Update the path box to show the full project path."""
        projName = makeFileNameSafe(self.projName.text().strip())
        self.projPath.setText(str(self._basePath / projName))

    @pyqtSlot()
    def _syncSwitches(self) -> None:
        """Check if the add notes option should also be switched off."""
        addPlot = self.addPlot.isChecked()
        addChar = self.addChar.isChecked()
        addWorld = self.addWorld.isChecked()
        if not (addPlot or addChar or addWorld):
            self.addNotes.setChecked(False)

    @pyqtSlot()
    def _setFillBlank(self) -> None:
        """Set fill mode to blank project."""
        self._fillMode = self.FILL_BLANK
        self._updateFillInfo()

    @pyqtSlot()
    def _setFillSample(self) -> None:
        """Set fill mode to sample project."""
        self._fillMode = self.FILL_SAMPLE
        self._updateFillInfo()

    @pyqtSlot()
    def _setFillCopy(self) -> None:
        """Set fill mode to copy project."""
        if copyPath := SHARED.getProjectPath(self, allowZip=True):
            self._fillMode = self.FILL_COPY
            self._copyPath = copyPath
            self._updateFillInfo()

    @pyqtSlot()
    def _setFillImport(self) -> None:
        """Set fill mode to import a Word document."""
        filePath, _ = QFileDialog.getOpenFileName(
            self,
            self.tr("Select Word Document"),
            "",
            self.tr("Word Documents (*.docx *.docm)"),
        )
        if not filePath:
            return

        # Parse the document so the project details can be pre-filled
        from umbraedit.formats.fromdocx import FromDocxDocument

        try:
            result = FromDocxDocument(filePath).parse()
        except Exception as exc:
            SHARED.error(self.tr("Failed to read the Word document."), exc=exc)
            return

        if not result.scenes:
            SHARED.error(self.tr("No content was found in the Word document."))
            return

        self._importPath = Path(filePath)
        self._fillMode = self.FILL_IMPORT

        # Pre-fill the project details from the document properties
        if result.title and not self.projName.text().strip():
            self.projName.setText(result.title)
        if result.author and not self.projAuthor.text().strip():
            self.projAuthor.setText(result.author)

        self._updateFillInfo()

    ##
    #  Internal Functions
    ##

    def _updateFillInfo(self) -> None:
        """Update the text of the project fill box."""
        text = ""
        if self._fillMode == self.FILL_BLANK:
            text = self.tr("Fresh Project")
        elif self._fillMode == self.FILL_SAMPLE:
            text = self.tr("Example Project")
        elif self._fillMode == self.FILL_COPY:
            text = self.tr("Template: {0}").format(str(self._copyPath))
        elif self._fillMode == self.FILL_IMPORT:
            text = self.tr("Word Document: {0}").format(str(self._importPath))
        else:  # pragma: no cover
            pass

        self.projFill.setText(text)
        self.projFill.setToolTip(text)
        self.projFill.setCursorPosition(0)
        self.extraWidget.setVisible(self._fillMode == self.FILL_BLANK)
