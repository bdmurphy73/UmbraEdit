"""
UmbraEdit - Story View Settings
=================================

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
"""  # noqa

from __future__ import annotations

import json
import logging
import random
import uuid

from pathlib import Path
from typing import TYPE_CHECKING, Any, ClassVar, NamedTuple, Optional, TypeVar, Union

from PyQt6.QtCore import QT_TRANSLATE_NOOP, QCoreApplication

from umbraedit import CONFIG
from umbraedit.common import checkUuid, jsonEncode, safeExists
from umbraedit.constants import nwFiles, nwKeyWords
from umbraedit.enum import nwComment
from umbraedit.error import logException
from umbraedit.text.formats import MODIFIERS

if TYPE_CHECKING:
    from collections.abc import Iterable

    from umbraedit.core.project import NWProject

logger = logging.getLogger(__name__)

T_ViewValue = Union[str, int, float, bool]
T_StoryViewSettings = TypeVar("T_StoryViewSettings", bound="StoryViewSettings")

# Runtime counterpart of T_ViewValue. Python 3.9 does not allow isinstance
# checks against a subscripted typing generic, so the concrete types are
# listed separately for runtime validation.
VIEW_VALUE_TYPES = (str, int, float, bool)

COMMENT_SYNOPSIS = "synopsis"
MAX_COLUMN_KEYS = 5

# The Settings Template
# =====================
# Each entry contains a tuple on the form: (type, default)

# fmt: off
SETTINGS_TEMPLATE: dict[str, tuple[type, T_ViewValue]] = {
    "outline.syntaxColors":    (bool, False),
    "outline.rowLines":        (int, 3),
    "outline.subCounts":       (bool, True),
    "outline.showStatus":      (bool, False),
    "outline.commentIcons":    (bool, False),
    "outline.referenceIcons":  (bool, False),
    "outline.joinComments":    (bool, False),

    "outline.showParts":       (bool, True),
    "outline.showScenes":      (bool, True),
    "outline.showChapters":    (bool, True),
    "outline.showSections":    (bool, False),
    "outline.inactiveParts":   (bool, False),

    "outline.showProgress":    (bool, True),
    "outline.countPerPage":    (int, 350),
    "outline.clearDoublePage": (bool, True),
    "outline.useTargetCount":  (bool, True),

    "beatsheet.showProgress":  (bool, True),
    "beatsheet.showStatus":    (bool, True),
    "beatsheet.showSceneLinks": (bool, True),
    "beatsheet.showNotes":     (bool, False),

    "plotboard.showItemCount": (bool, True),
    "plotboard.compactMode":   (bool, False),

    "timeline.timeScale":      (str, "days"),
    "timeline.showTrackLabels": (bool, True),

    "characterarc.showArcs":   (bool, True),
    "characterarc.showEmotionalBeats": (bool, True),
    "characterarc.highlightConflicts": (bool, True),

    "conflictdetector.enabled": (bool, True),
    "conflictdetector.showOverlaps": (bool, True),
    "conflictdetector.showLocationConflicts": (bool, True),

    "relationshipmap.showNodes": (bool, True),
    "relationshipmap.showEdges": (bool, True),
    "relationshipmap.autoLayout": (bool, True),

    "storybible.showCharacters": (bool, True),
    "storybible.showLocations": (bool, True),
    "storybible.showEntities": (bool, True),
    "storybible.showObjects": (bool, True),

    "plotthreadheatmap.showDensity": (bool, True),
    "plotthreadheatmap.colorScheme": (str, "viridis"),
}

SETTINGS_LABELS = {
    "outline.defaultName":     QT_TRANSLATE_NOOP("StoryViews", "Outline"),

    "outline.grpAppearance":   QT_TRANSLATE_NOOP("StoryViews", "Appearance"),
    "outline.syntaxColors":    QT_TRANSLATE_NOOP("StoryViews", "Use syntax colours"),
    "outline.rowLines":        QT_TRANSLATE_NOOP("StoryViews", "Row height"),
    "outline.subCounts":       QT_TRANSLATE_NOOP("StoryViews", "Include sub-heading counts"),
    "outline.showStatus":      QT_TRANSLATE_NOOP("StoryViews", "Show document status"),
    "outline.commentIcons":    QT_TRANSLATE_NOOP("StoryViews", "Show icons for comment types"),
    "outline.referenceIcons":  QT_TRANSLATE_NOOP("StoryViews", "Show icons for reference types"),
    "outline.joinComments":    QT_TRANSLATE_NOOP("StoryViews", "Join comments of the same type"),

    "outline.grpDocuments":    QT_TRANSLATE_NOOP("StoryViews", "Documents"),
    "outline.showParts":       QT_TRANSLATE_NOOP("StoryViews", "Show partitions"),
    "outline.showChapters":    QT_TRANSLATE_NOOP("StoryViews", "Show chapters"),
    "outline.showScenes":      QT_TRANSLATE_NOOP("StoryViews", "Show scenes"),
    "outline.showSections":    QT_TRANSLATE_NOOP("StoryViews", "Show sections"),
    "outline.inactiveParts":   QT_TRANSLATE_NOOP("StoryViews", "Show inactive partitions"),

    "outline.grpProgress":     QT_TRANSLATE_NOOP("StoryViews", "Progression"),
    "outline.showProgress":    QT_TRANSLATE_NOOP("StoryViews", "Show story progression"),
    "outline.countPerPage":    QT_TRANSLATE_NOOP("StoryViews", "Count per page"),
    "outline.clearDoublePage": QT_TRANSLATE_NOOP("StoryViews", "Clear double page"),
    "outline.useTargetCount":  QT_TRANSLATE_NOOP("StoryViews", "Relative to project target"),

    "outline.pgColumns":       QT_TRANSLATE_NOOP("StoryViews", "Columns"),

    "outline.defCharacters":   QT_TRANSLATE_NOOP("StoryViews", "Characters"),
    "outline.defPlot":         QT_TRANSLATE_NOOP("StoryViews", "Plot"),
    "outline.defWorld":        QT_TRANSLATE_NOOP("StoryViews", "World"),
    "outline.defComments":     QT_TRANSLATE_NOOP("StoryViews", "Comments"),

    "beatsheet.defaultName":   QT_TRANSLATE_NOOP("StoryViews", "Beat Sheet"),

    "beatsheet.grpAppearance": QT_TRANSLATE_NOOP("StoryViews", "Appearance"),
    "beatsheet.showProgress":  QT_TRANSLATE_NOOP("StoryViews", "Show beat progress"),
    "beatsheet.showStatus":    QT_TRANSLATE_NOOP("StoryViews", "Show beat status"),
    "beatsheet.showSceneLinks": QT_TRANSLATE_NOOP("StoryViews", "Show scene links"),
    "beatsheet.showNotes":     QT_TRANSLATE_NOOP("StoryViews", "Show beat notes"),

    "plotboard.defaultName":   QT_TRANSLATE_NOOP("StoryViews", "Plot Board"),

    "plotboard.grpAppearance": QT_TRANSLATE_NOOP("StoryViews", "Appearance"),
    "plotboard.showItemCount": QT_TRANSLATE_NOOP("StoryViews", "Show item count"),
    "plotboard.compactMode":   QT_TRANSLATE_NOOP("StoryViews", "Compact mode"),

    "timeline.defaultName":    QT_TRANSLATE_NOOP("StoryViews", "Timeline"),

    "timeline.grpAppearance":  QT_TRANSLATE_NOOP("StoryViews", "Appearance"),
    "timeline.timeScale":      QT_TRANSLATE_NOOP("StoryViews", "Time scale"),
    "timeline.showTrackLabels": QT_TRANSLATE_NOOP("StoryViews", "Show track labels"),

    "characterarc.defaultName": QT_TRANSLATE_NOOP("StoryViews", "Character Arc"),

    "characterarc.grpAppearance": QT_TRANSLATE_NOOP("StoryViews", "Appearance"),
    "characterarc.showArcs":   QT_TRANSLATE_NOOP("StoryViews", "Show character arcs"),
    "characterarc.showEmotionalBeats": QT_TRANSLATE_NOOP("StoryViews", "Show emotional beats"),
    "characterarc.highlightConflicts": QT_TRANSLATE_NOOP("StoryViews", "Highlight conflicts"),

    "conflictdetector.defaultName": QT_TRANSLATE_NOOP("StoryViews", "Conflict Detector"),

    "conflictdetector.grpAppearance": QT_TRANSLATE_NOOP("StoryViews", "Appearance"),
    "conflictdetector.enabled": QT_TRANSLATE_NOOP("StoryViews", "Enable conflict detection"),
    "conflictdetector.showOverlaps": QT_TRANSLATE_NOOP("StoryViews", "Show timeline overlaps"),
    "conflictdetector.showLocationConflicts": QT_TRANSLATE_NOOP("StoryViews", "Show location conflicts"),

    "relationshipmap.defaultName": QT_TRANSLATE_NOOP("StoryViews", "Relationship Map"),

    "relationshipmap.grpAppearance": QT_TRANSLATE_NOOP("StoryViews", "Appearance"),
    "relationshipmap.showNodes": QT_TRANSLATE_NOOP("StoryViews", "Show nodes"),
    "relationshipmap.showEdges": QT_TRANSLATE_NOOP("StoryViews", "Show edges"),
    "relationshipmap.autoLayout": QT_TRANSLATE_NOOP("StoryViews", "Auto layout"),

    "storybible.defaultName": QT_TRANSLATE_NOOP("StoryViews", "Story Bible"),

    "storybible.grpAppearance": QT_TRANSLATE_NOOP("StoryViews", "Appearance"),
    "storybible.showCharacters": QT_TRANSLATE_NOOP("StoryViews", "Show characters"),
    "storybible.showLocations": QT_TRANSLATE_NOOP("StoryViews", "Show locations"),
    "storybible.showEntities": QT_TRANSLATE_NOOP("StoryViews", "Show entities"),
    "storybible.showObjects": QT_TRANSLATE_NOOP("StoryViews", "Show objects"),

    "plotthreadheatmap.defaultName": QT_TRANSLATE_NOOP("StoryViews", "Plot Thread Heatmap"),

    "plotthreadheatmap.grpAppearance": QT_TRANSLATE_NOOP("StoryViews", "Appearance"),
    "plotthreadheatmap.showDensity": QT_TRANSLATE_NOOP("StoryViews", "Show density"),
    "plotthreadheatmap.colorScheme": QT_TRANSLATE_NOOP("StoryViews", "Color scheme"),
}
# fmt: on


def newColumnID() -> str:
    """Generate a new outline column ID."""
    # We assume collisions won't happen since there will be very few
    # columns, but if it happens the user will get a weird overwritten
    # column bug, and should probably play the lottery
    return f"{random.getrandbits(32):08x}"


def isColumnKey(key: str) -> bool:
    """Check if a key is a valid outline column key."""
    if key in nwKeyWords.CAN_LOOKUP:
        return True
    modifier, _, name = key.partition(".")
    _mod = MODIFIERS.get(modifier)
    if _mod == nwComment.SYNOPSIS:
        return not name
    if _mod in (nwComment.STORY, nwComment.NOTE):
        return bool(name)
    return False


class StoryViewSettings:
    """Story: Story View Settings Class.

    The settings of a single story view, packed to and from JSON.
    """

    __slots__ = ("_changed", "_name", "_order", "_prefix", "_settings", "_state", "_stateChanged", "_uuid")

    KIND = "none"

    def __init__(self) -> None:
        self._prefix = f"{self.KIND}."
        self._changed = False
        self._stateChanged = False

        self._name = self.defaultName
        self._uuid = str(uuid.uuid4())
        self._order = 0
        self._settings = {k: v[1] for k, v in SETTINGS_TEMPLATE.items() if k.startswith(self._prefix)}
        self._state: dict[str, Any] = {}

    @classmethod
    def fromDict(cls, data: dict) -> Optional[StoryViewSettings]:
        """Create a story view settings object from a dict."""
        _kind = data.get("kind")
        if _kind == "outline":
            new = OutlineViewSettings()
        elif _kind == "beatsheet":
            new = BeatSheetViewSettings()
        elif _kind == "plotboard":
            new = PlotBoardViewSettings()
        elif _kind == "timeline":
            new = TimelineViewSettings()
        elif _kind == "characterarc":
            new = CharacterArcViewSettings()
        elif _kind == "conflictdetector":
            new = ConflictDetectorViewSettings()
        elif _kind == "relationshipmap":
            new = RelationshipMapViewSettings()
        elif _kind == "storybible":
            new = StoryBibleViewSettings()
        elif _kind == "plotthreadheatmap":
            new = PlotThreadHeatmapViewSettings()
        else:
            return None
        new.unpack(data)
        return new

    ##
    #  Properties
    ##

    @property
    def name(self) -> str:
        """Return the story view name."""
        return self._name

    @property
    def defaultName(self) -> str:
        """Return the story view default name."""
        return QCoreApplication.translate("StoryViews", SETTINGS_LABELS.get(f"{self.KIND}.defaultName", "None"))

    @property
    def viewID(self) -> str:
        """Return the view ID as a UUID."""
        return self._uuid

    @property
    def order(self) -> int:
        """Return the story view order."""
        return self._order

    @property
    def changed(self) -> bool:
        """The changed status of the story view."""
        return self._changed

    @property
    def stateChanged(self) -> bool:
        """The changed status of the story view state."""
        return self._stateChanged

    ##
    #  Setters
    ##

    def setName(self, name: str) -> None:
        """Set the story view display name."""
        self._name = str(name)

    def setViewID(self, value: Union[str, uuid.UUID]) -> None:
        """Set a UUID view ID, or generate one if invalid."""
        self._uuid = checkUuid(value, "") or str(uuid.uuid4())

    def setOrder(self, value: int) -> None:
        """Set the story view order."""
        if isinstance(value, int):
            self._order = value

    def setState(self, key: str, value: Any) -> None:
        """Set a JSON compatible view state value, validated by the view."""
        old = self._state.get(key)
        if isinstance(value, dict) and isinstance(old, dict):
            # Dict equality ignores order, which is part of the state
            changed = list(value.items()) != list(old.items())
        else:
            changed = value != old
        if changed:
            self._state[key] = value
            self._stateChanged = True

    def setValue(self, key: str, value: T_ViewValue) -> None:
        """Set a specific value for a story view setting."""
        if (d := SETTINGS_TEMPLATE.get(key)) and isinstance(value, d[0]):
            self._changed |= value != self._settings[key]
            self._settings[key] = value

    ##
    #  Getters
    ##

    @staticmethod
    def getLabel(key: str) -> str:
        """Extract the GUI label for a specific setting."""
        return QCoreApplication.translate("StoryViews", SETTINGS_LABELS.get(key, "ERROR"))

    def getState(self, key: str) -> Any:
        """Return a view state value, or None if not set."""
        return self._state.get(key)

    def getBool(self, key: str) -> bool:
        """Type safe value access for bools."""
        value = self._settings.get(key, SETTINGS_TEMPLATE.get(key, (None, None))[1])
        return bool(value)

    def getInt(self, key: str) -> int:
        """Type safe value access for integers."""
        value = self._settings.get(key, SETTINGS_TEMPLATE.get(key, (None, None))[1])
        return int(value) if isinstance(value, (int, float)) else 0

    def getValue(self, key: str, default: str = "") -> str:
        """Type safe value access for strings."""
        value = self._settings.get(key, default)
        return value if isinstance(value, str) else default

    ##
    #  Methods
    ##

    def resetChangedState(self) -> None:
        """Reset the changed status of the settings object."""
        self._changed = False
        self._stateChanged = False

    def markChanged(self) -> None:
        """Flag the settings as changed."""
        self._changed = True

    def updateSettings(self, source: StoryViewSettings) -> None:
        """Update the name and settings values from another object."""
        self._name = source.name
        self._settings = source._settings.copy()

    def copy(self: T_StoryViewSettings) -> T_StoryViewSettings:
        """Return an identical copy of the settings."""
        new = type(self)()
        new.unpack(self.pack())
        return new

    def pack(self) -> dict:
        """Pack all content into a JSON compatible dictionary."""
        logger.debug("Collecting story view setting for '%s'", self._name)
        return {
            "kind": self.KIND,
            "name": self._name,
            "uuid": self._uuid,
            "order": self._order,
            "settings": self._settings.copy(),
            "state": self._state.copy(),
        }

    def unpack(self, data: dict) -> None:
        """Unpack a dictionary and populate the class."""
        settings = data.get("settings", {})
        state = data.get("state", {})

        self.setName(data.get("name", ""))
        self.setViewID(data.get("uuid", ""))
        self.setOrder(data.get("order", 0))

        self._settings = {k: v[1] for k, v in SETTINGS_TEMPLATE.items() if k.startswith(self._prefix)}
        if isinstance(settings, dict):
            for key, value in settings.items():
                if isinstance(key, str) and key.startswith(self._prefix) and isinstance(value, VIEW_VALUE_TYPES):
                    self.setValue(key, value)

        self._state = state.copy() if isinstance(state, dict) else {}
        self._changed = False
        self._stateChanged = False

    @classmethod
    def duplicate(cls, source: StoryViewSettings) -> StoryViewSettings:
        """Make a copy of another story view."""
        new = source.copy()
        new.setViewID("")
        new.setName(f"{source.name} 2")
        return new


class OutlineColumn(NamedTuple):
    """Story: Outline Column."""

    cid: str
    name: str
    keys: tuple[str, ...]


class OutlineViewSettings(StoryViewSettings):
    """Story: Outline View Settings Class."""

    __slots__ = ("_columns",)

    KIND = "outline"

    def __init__(self) -> None:
        super().__init__()
        self._columns = self._defaultColumns()

    ##
    #  Properties
    ##

    @property
    def columns(self) -> list[OutlineColumn]:
        """Return the outline columns."""
        return self._columns.copy()

    ##
    #  Setters
    ##

    def setColumns(self, columns: list[OutlineColumn]) -> None:
        """Set the outline columns. A new order alone is not a change."""
        columns = self._checkColumns([{"id": c.cid, "name": c.name, "keys": c.keys} for c in columns])
        self._changed |= set(columns) != set(self._columns)
        self._columns = columns

    ##
    #  Methods
    ##

    def updateSettings(self, source: StoryViewSettings) -> None:
        """Update the name, settings values and outline columns."""
        super().updateSettings(source)
        if isinstance(source, OutlineViewSettings):  # pragma: no branch
            self._columns = source.columns

    def pack(self) -> dict:
        """Pack all content into a JSON compatible dictionary."""
        data = super().pack()
        data["columns"] = [{"id": c.cid, "name": c.name, "keys": list(c.keys)} for c in self._columns]
        return data

    def unpack(self, data: dict) -> None:
        """Unpack a dictionary and populate the class."""
        super().unpack(data)
        columns = data.get("columns")
        if isinstance(columns, list):
            self._columns = self._checkColumns([c for c in columns if isinstance(c, dict)])
        else:
            self._columns = self._defaultColumns()

    ##
    #  Internal Functions
    ##

    def _defaultColumns(self) -> list[OutlineColumn]:
        """Return the default outline columns."""
        return [
            OutlineColumn(
                newColumnID(),
                self.getLabel("outline.defCharacters"),
                (nwKeyWords.POV_KEY, nwKeyWords.FOCUS_KEY, nwKeyWords.CHAR_KEY),
            ),
            OutlineColumn(
                newColumnID(),
                self.getLabel("outline.defPlot"),
                (nwKeyWords.PLOT_KEY, nwKeyWords.TIME_KEY),
            ),
            OutlineColumn(
                newColumnID(),
                self.getLabel("outline.defWorld"),
                (nwKeyWords.WORLD_KEY,),
            ),
            OutlineColumn(
                newColumnID(),
                self.getLabel("outline.defComments"),
                (COMMENT_SYNOPSIS,),
            ),
        ]

    @staticmethod
    def _checkColumns(entries: list[dict]) -> list[OutlineColumn]:
        """Return valid outline columns, with unique IDs and keys."""
        columns = []
        ids = set()
        used = set()
        for entry in entries:
            cid = entry.get("id")
            name = entry.get("name")
            keys = entry.get("keys")
            if not isinstance(name, str) or not isinstance(keys, (list, tuple)):
                continue
            if not isinstance(cid, str) or not cid or cid in ids:
                cid = newColumnID()
            valid = []
            for key in keys:
                if isinstance(key, str) and isColumnKey(key := key.lower()) and key not in used:
                    valid.append(key)
                    used.add(key)
            ids.add(cid)
            columns.append(OutlineColumn(cid, name, tuple(valid[:MAX_COLUMN_KEYS])))
        return columns


class BeatSheetViewSettings(StoryViewSettings):
    """Story: Beat Sheet View Settings Class."""

    __slots__ = ("_beats", "_subplots")

    KIND = "beatsheet"

    # Save the Cat 15 Beats
    BEATS: ClassVar[list[tuple[str, str]]] = [
        ("01", "Opening Image"),
        ("02", "Theme Stated"),
        ("03", "Set-Up"),
        ("04", "Catalyst"),
        ("05", "Debate"),
        ("06", "Break into Two"),
        ("07", "B Story"),
        ("08", "Fun and Games"),
        ("09", "Midpoint"),
        ("10", "Bad Guys Close In"),
        ("11", "All Is Lost"),
        ("12", "Dark Night of the Soul"),
        ("13", "Break into Three"),
        ("14", "Finale"),
        ("15", "Final Image"),
    ]

    def __init__(self) -> None:
        super().__init__()
        self._beats = self._defaultBeats()
        self._subplots = self._defaultSubplots()

    ##
    #  Properties
    ##

    @property
    def beats(self) -> list[dict]:
        """Return the beat data."""
        return self._beats.copy()

    @property
    def subplots(self) -> list[dict]:
        """Return the subplot data."""
        return self._subplots.copy()

    ##
    #  Setters
    ##

    def setBeats(self, beats: list[dict]) -> None:
        """Set the beat data."""
        self._beats = beats
        self._changed = True

    def setSubplots(self, subplots: list[dict]) -> None:
        """Set the subplot data."""
        self._subplots = subplots
        self._changed = True

    def updateSubplot(self, subplotIndex: int, data: dict) -> None:
        """Update a specific subplot."""
        if 0 <= subplotIndex < len(self._subplots):
            self._subplots[subplotIndex].update(data)
            self._changed = True

    def addSubplot(self, subplot: dict) -> None:
        """Add a new subplot."""
        self._subplots.append(subplot)
        self._changed = True

    def removeSubplot(self, subplotIndex: int) -> None:
        """Remove a subplot."""
        if 0 <= subplotIndex < len(self._subplots):
            self._subplots.pop(subplotIndex)
            self._changed = True

    ##
    #  Methods
    ##

    def updateSettings(self, source: StoryViewSettings) -> None:
        """Update the name, settings values, beat data and subplot data."""
        super().updateSettings(source)
        if isinstance(source, BeatSheetViewSettings):  # pragma: no branch
            self._beats = source.beats
            self._subplots = source.subplots

    def pack(self) -> dict:
        """Pack all content into a JSON compatible dictionary."""
        data = super().pack()
        data["beats"] = self._beats
        data["subplots"] = self._subplots
        return data

    def unpack(self, data: dict) -> None:
        """Unpack a dictionary and populate the class."""
        super().unpack(data)
        beats = data.get("beats")
        if isinstance(beats, list):
            self._beats = beats
        else:
            self._beats = self._defaultBeats()
        subplots = data.get("subplots")
        if isinstance(subplots, list):
            self._subplots = subplots
        else:
            self._subplots = self._defaultSubplots()

    ##
    #  Internal Functions
    ##

    def _defaultBeats(self) -> list[dict]:
        """Return the default beat structure."""
        beats = []
        for num, title in self.BEATS:
            beats.append({
                "number": num,
                "title": title,
                "targetPage": 0,
                "actualLocation": "",
                "description": "",
                "whyItMatters": "",
                "sceneLinks": [],
                "status": "planned",  # planned, in-progress, done
                "notes": "",
            })
        return beats

    def _defaultSubplots(self) -> list[dict]:
        """Return the default subplot structure."""
        return [
            {
                "name": "Main Plot",
                "description": "The primary storyline of the novel.",
                "color": "#3498db",
                "characters": [],
                "beats": [],  # Beat numbers this subplot appears in
                "status": "active",  # active, completed, dropped
            },
            {
                "name": "Romance Subplot",
                "description": "The romantic relationship arc.",
                "color": "#e74c3c",
                "characters": [],
                "beats": [],
                "status": "active",
            },
            {
                "name": "Mystery Subplot",
                "description": "The central mystery or puzzle.",
                "color": "#9b59b6",
                "characters": [],
                "beats": [],
                "status": "active",
            },
        ]


class PlotBoardViewSettings(StoryViewSettings):
    """Story: Plot Board View Settings Class.

    Kanban-style board for tracking story elements through stages.
    """

    __slots__ = ("_columns",)

    KIND = "plotboard"

    # Default Kanban columns
    DEFAULT_COLUMNS: ClassVar[list[tuple[str, str]]] = [
        ("idea", "Idea"),
        ("outline", "Outline"),
        ("draft", "Draft"),
        ("revise", "Revise"),
        ("done", "Done"),
    ]

    def __init__(self) -> None:
        super().__init__()
        self._columns = self._defaultColumns()

    ##
    #  Properties
    ##

    @property
    def columns(self) -> list[dict]:
        """Return the column data."""
        return self._columns.copy()

    ##
    #  Setters
    ##

    def setColumns(self, columns: list[dict]) -> None:
        """Set the column data."""
        self._columns = columns
        self._changed = True

    def updateColumn(self, colIndex: int, data: dict) -> None:
        """Update a specific column."""
        if 0 <= colIndex < len(self._columns):
            self._columns[colIndex].update(data)
            self._changed = True

    ##
    #  Methods
    ##

    def updateSettings(self, source: StoryViewSettings) -> None:
        """Update the name, settings values and column data."""
        super().updateSettings(source)
        if isinstance(source, PlotBoardViewSettings):  # pragma: no branch
            self._columns = source.columns

    def pack(self) -> dict:
        """Pack all content into a JSON compatible dictionary."""
        data = super().pack()
        data["columns"] = self._columns
        return data

    def unpack(self, data: dict) -> None:
        """Unpack a dictionary and populate the class."""
        super().unpack(data)
        columns = data.get("columns")
        if isinstance(columns, list):
            self._columns = columns
        else:
            self._columns = self._defaultColumns()

    ##
    #  Internal Functions
    ##

    def _defaultColumns(self) -> list[dict]:
        """Return the default column structure."""
        columns = []
        for key, title in self.DEFAULT_COLUMNS:
            columns.append({
                "key": key,
                "title": title,
                "items": [],
            })
        return columns


class TimelineViewSettings(StoryViewSettings):
    """Story: Timeline View Settings Class.

    Grid-based timeline with parallel tracks for events, characters, and plot threads.
    """

    __slots__ = ("_events", "_showTrackLabels", "_timeScale", "_tracks")

    KIND = "timeline"

    DEFAULT_TRACKS: ClassVar[list[dict]] = [
        {"key": "main", "title": "Main Plot", "type": "plot", "color": "#3498db"},
        {"key": "characters", "title": "Characters", "type": "character", "color": "#e74c3c"},
        {"key": "locations", "title": "Locations", "type": "location", "color": "#2ecc71"},
        {"key": "subplots", "title": "Subplots", "type": "subplot", "color": "#9b59b6"},
        {"key": "custom", "title": "Custom", "type": "custom", "color": "#f39c12"},
    ]

    def __init__(self) -> None:
        super().__init__()
        self._tracks = self._defaultTracks()
        self._events = self._defaultEvents()
        self._timeScale = "days"  # days, chapters, scenes
        self._showTrackLabels = True

    ##
    #  Properties
    ##

    @property
    def tracks(self) -> list[dict]:
        """Return the track data."""
        return self._tracks.copy()

    @property
    def events(self) -> list[dict]:
        """Return the event data."""
        return self._events.copy()

    @property
    def timeScale(self) -> str:
        """Return the time scale."""
        return self._timeScale

    @property
    def showTrackLabels(self) -> bool:
        """Return whether track labels are shown."""
        return self._showTrackLabels

    ##
    #  Setters
    ##

    def setTracks(self, tracks: list[dict]) -> None:
        """Set the track data."""
        self._tracks = tracks
        self._changed = True

    def setEvents(self, events: list[dict]) -> None:
        """Set the event data."""
        self._events = events
        self._changed = True

    def setTimeScale(self, scale: str) -> None:
        """Set the time scale."""
        self._timeScale = scale
        self._changed = True

    def setShowTrackLabels(self, show: bool) -> None:
        """Set whether to show track labels."""
        self._showTrackLabels = show
        self._changed = True

    def addTrack(self, track: dict) -> None:
        """Add a new track."""
        self._tracks.append(track)
        self._changed = True

    def removeTrack(self, trackIndex: int) -> None:
        """Remove a track."""
        if 0 <= trackIndex < len(self._tracks):
            self._tracks.pop(trackIndex)
            self._changed = True

    def addEvent(self, event: dict) -> None:
        """Add a new event."""
        self._events.append(event)
        self._changed = True

    def removeEvent(self, eventIndex: int) -> None:
        """Remove an event."""
        if 0 <= eventIndex < len(self._events):
            self._events.pop(eventIndex)
            self._changed = True

    def updateEvent(self, eventIndex: int, data: dict) -> None:
        """Update an event."""
        if 0 <= eventIndex < len(self._events):
            self._events[eventIndex].update(data)
            self._changed = True

    def updateTrack(self, trackIndex: int, data: dict) -> None:
        """Update a track."""
        if 0 <= trackIndex < len(self._tracks):
            self._tracks[trackIndex].update(data)
            self._changed = True

    ##
    #  Methods
    ##

    def updateSettings(self, source: StoryViewSettings) -> None:
        """Update the name, settings values and timeline data."""
        super().updateSettings(source)
        if isinstance(source, TimelineViewSettings):  # pragma: no branch
            self._tracks = source.tracks
            self._events = source.events
            self._timeScale = source.timeScale
            self._showTrackLabels = source.showTrackLabels

    def pack(self) -> dict:
        """Pack all content into a JSON compatible dictionary."""
        data = super().pack()
        data["tracks"] = self._tracks
        data["events"] = self._events
        data["timeScale"] = self._timeScale
        data["showTrackLabels"] = self._showTrackLabels
        return data

    def unpack(self, data: dict) -> None:
        """Unpack a dictionary and populate the class."""
        super().unpack(data)
        tracks = data.get("tracks")
        if isinstance(tracks, list):
            self._tracks = tracks
        else:
            self._tracks = self._defaultTracks()
        events = data.get("events")
        if isinstance(events, list):
            self._events = events
        else:
            self._events = self._defaultEvents()
        self._timeScale = data.get("timeScale", "days")
        self._showTrackLabels = data.get("showTrackLabels", True)

    ##
    #  Internal Functions
    ##

    def _defaultTracks(self) -> list[dict]:
        """Return the default track structure."""
        return [
            {
                "key": "main",
                "title": "Main Plot",
                "type": "plot",
                "color": "#3498db",
                "visible": True,
                "collapsed": False,
            },
            {
                "key": "characters",
                "title": "Characters",
                "type": "character",
                "color": "#e74c3c",
                "visible": True,
                "collapsed": False,
            },
            {
                "key": "locations",
                "title": "Locations",
                "type": "location",
                "color": "#2ecc71",
                "visible": True,
                "collapsed": False,
            },
            {
                "key": "subplots",
                "title": "Subplots",
                "type": "subplot",
                "color": "#9b59b6",
                "visible": True,
                "collapsed": False,
            },
            {
                "key": "custom",
                "title": "Custom",
                "type": "custom",
                "color": "#f39c12",
                "visible": True,
                "collapsed": False,
            },
        ]

    def _defaultEvents(self) -> list[dict]:
        """Return the default event structure."""
        return []


class CharacterArcViewSettings(StoryViewSettings):
    """Story: Character Arc View Settings Class.

    Visual character arc tracking with emotional beats and conflict highlights.
    """

    __slots__ = ("_arcs",)

    KIND = "characterarc"

    def __init__(self) -> None:
        super().__init__()
        self._arcs = self._defaultArcs()

    ##
    #  Properties
    ##

    @property
    def arcs(self) -> list[dict]:
        """Return the character arc data."""
        return self._arcs.copy()

    ##
    #  Setters
    ##

    def setArcs(self, arcs: list[dict]) -> None:
        """Set the character arc data."""
        self._arcs = arcs
        self._changed = True

    def updateArc(self, arcIndex: int, data: dict) -> None:
        """Update a specific character arc."""
        if 0 <= arcIndex < len(self._arcs):
            self._arcs[arcIndex].update(data)
            self._changed = True

    def addArc(self, arc: dict) -> None:
        """Add a new character arc."""
        self._arcs.append(arc)
        self._changed = True

    def removeArc(self, arcIndex: int) -> None:
        """Remove a character arc."""
        if 0 <= arcIndex < len(self._arcs):
            self._arcs.pop(arcIndex)
            self._changed = True

    ##
    #  Methods
    ##

    def updateSettings(self, source: StoryViewSettings) -> None:
        """Update the name, settings values and arc data."""
        super().updateSettings(source)
        if isinstance(source, CharacterArcViewSettings):  # pragma: no branch
            self._arcs = source.arcs

    def pack(self) -> dict:
        """Pack all content into a JSON compatible dictionary."""
        data = super().pack()
        data["arcs"] = self._arcs
        return data

    def unpack(self, data: dict) -> None:
        """Unpack a dictionary and populate the class."""
        super().unpack(data)
        arcs = data.get("arcs")
        if isinstance(arcs, list):
            self._arcs = arcs
        else:
            self._arcs = self._defaultArcs()

    ##
    #  Internal Functions
    ##

    def _defaultArcs(self) -> list[dict]:
        """Return the default character arc structure."""
        return [
            {
                "character": "Protagonist",
                "emotionalState": "fearful",
                "arcStage": "setup",
                "emotionalBeats": [
                    {"beat": "01", "state": "fearful", "description": "Opening Image - fear of change"},
                    {"beat": "04", "state": "resistant", "description": "Catalyst - resists call to adventure"},
                    {"beat": "06", "state": "determined", "description": "Break into Two - accepts journey"},
                    {"beat": "09", "state": "confident", "description": "Midpoint - gains confidence"},
                    {"beat": "11", "state": "despair", "description": "All Is Lost - hits rock bottom"},
                    {"beat": "13", "state": "resolute", "description": "Break into Three - final push"},
                    {"beat": "15", "state": "transformed", "description": "Final Image - changed person"},
                ],
                "conflicts": [],
            }
        ]


class ConflictDetectorViewSettings(StoryViewSettings):
    """Story: Conflict Detector View Settings Class.

    Timeline conflict detection for overlaps and location conflicts.
    """

    __slots__ = ("_conflicts", "_enabled", "_showLocationConflicts", "_showOverlaps")

    KIND = "conflictdetector"

    def __init__(self) -> None:
        super().__init__()
        self._conflicts = []
        self._enabled = True
        self._showOverlaps = True
        self._showLocationConflicts = True

    ##
    #  Properties
    ##

    @property
    def conflicts(self) -> list[dict]:
        """Return the detected conflicts."""
        return self._conflicts.copy()

    @property
    def enabled(self) -> bool:
        """Return whether conflict detection is enabled."""
        return self._enabled

    @property
    def showOverlaps(self) -> bool:
        """Return whether to show timeline overlaps."""
        return self._showOverlaps

    @property
    def showLocationConflicts(self) -> bool:
        """Return whether to show location conflicts."""
        return self._showLocationConflicts

    ##
    #  Setters
    ##

    def setEnabled(self, enabled: bool) -> None:
        """Set whether conflict detection is enabled."""
        self._enabled = enabled
        self._changed = True

    def setShowOverlaps(self, show: bool) -> None:
        """Set whether to show timeline overlaps."""
        self._showOverlaps = show
        self._changed = True

    def setShowLocationConflicts(self, show: bool) -> None:
        """Set whether to show location conflicts."""
        self._showLocationConflicts = show
        self._changed = True

    def setConflicts(self, conflicts: list[dict]) -> None:
        """Set the detected conflicts."""
        self._conflicts = conflicts
        self._changed = True

    def addConflict(self, conflict: dict) -> None:
        """Add a detected conflict."""
        self._conflicts.append(conflict)
        self._changed = True

    def clearConflicts(self) -> None:
        """Clear all detected conflicts."""
        self._conflicts.clear()
        self._changed = True

    ##
    #  Methods
    ##

    def updateSettings(self, source: StoryViewSettings) -> None:
        """Update the name, settings values and conflict data."""
        super().updateSettings(source)
        if isinstance(source, ConflictDetectorViewSettings):  # pragma: no branch
            self._conflicts = source.conflicts
            self._enabled = source.enabled
            self._showOverlaps = source.showOverlaps
            self._showLocationConflicts = source.showLocationConflicts

    def pack(self) -> dict:
        """Pack all content into a JSON compatible dictionary."""
        data = super().pack()
        data["conflicts"] = self._conflicts
        data["enabled"] = self._enabled
        data["showOverlaps"] = self._showOverlaps
        data["showLocationConflicts"] = self._showLocationConflicts
        return data

    def unpack(self, data: dict) -> None:
        """Unpack a dictionary and populate the class."""
        super().unpack(data)
        self._conflicts = data.get("conflicts", [])
        self._enabled = data.get("enabled", True)
        self._showOverlaps = data.get("showOverlaps", True)
        self._showLocationConflicts = data.get("showLocationConflicts", True)


class RelationshipMapViewSettings(StoryViewSettings):
    """Story: Relationship Map View Settings Class.

    Graph view for characters, entities, locations relationships.
    """

    __slots__ = ("_edges", "_nodes")

    KIND = "relationshipmap"

    def __init__(self) -> None:
        super().__init__()
        self._nodes = self._defaultNodes()
        self._edges = self._defaultEdges()

    ##
    #  Properties
    ##

    @property
    def nodes(self) -> list[dict]:
        """Return the node data."""
        return self._nodes.copy()

    @property
    def edges(self) -> list[dict]:
        """Return the edge data."""
        return self._edges.copy()

    ##
    #  Setters
    ##

    def setNodes(self, nodes: list[dict]) -> None:
        """Set the node data."""
        self._nodes = nodes
        self._changed = True

    def setEdges(self, edges: list[dict]) -> None:
        """Set the edge data."""
        self._edges = edges
        self._changed = True

    def addNode(self, node: dict) -> None:
        """Add a new node."""
        self._nodes.append(node)
        self._changed = True

    def removeNode(self, nodeIndex: int) -> None:
        """Remove a node."""
        if 0 <= nodeIndex < len(self._nodes):
            self._nodes.pop(nodeIndex)
            self._changed = True

    def addEdge(self, edge: dict) -> None:
        """Add a new edge."""
        self._edges.append(edge)
        self._changed = True

    def removeEdge(self, edgeIndex: int) -> None:
        """Remove an edge."""
        if 0 <= edgeIndex < len(self._edges):
            self._edges.pop(edgeIndex)
            self._changed = True

    def updateNode(self, nodeIndex: int, data: dict) -> None:
        """Update a node."""
        if 0 <= nodeIndex < len(self._nodes):
            self._nodes[nodeIndex].update(data)
            self._changed = True

    def updateEdge(self, edgeIndex: int, data: dict) -> None:
        """Update an edge."""
        if 0 <= edgeIndex < len(self._edges):
            self._edges[edgeIndex].update(data)
            self._changed = True

    ##
    #  Methods
    ##

    def updateSettings(self, source: StoryViewSettings) -> None:
        """Update the name, settings values and graph data."""
        super().updateSettings(source)
        if isinstance(source, RelationshipMapViewSettings):  # pragma: no branch
            self._nodes = source.nodes
            self._edges = source.edges

    def pack(self) -> dict:
        """Pack all content into a JSON compatible dictionary."""
        data = super().pack()
        data["nodes"] = self._nodes
        data["edges"] = self._edges
        return data

    def unpack(self, data: dict) -> None:
        """Unpack a dictionary and populate the class."""
        super().unpack(data)
        nodes = data.get("nodes")
        if isinstance(nodes, list):
            self._nodes = nodes
        else:
            self._nodes = self._defaultNodes()
        edges = data.get("edges")
        if isinstance(edges, list):
            self._edges = edges
        else:
            self._edges = self._defaultEdges()

    ##
    #  Internal Functions
    ##

    def _defaultNodes(self) -> list[dict]:
        """Return the default node structure."""
        return [
            {"id": "protagonist", "label": "Protagonist", "type": "character", "color": "#3498db"},
            {"id": "antagonist", "label": "Antagonist", "type": "character", "color": "#e74c3c"},
            {"id": "mentor", "label": "Mentor", "type": "character", "color": "#2ecc71"},
            {"id": "location1", "label": "Home", "type": "location", "color": "#3498db"},
            {"id": "location2", "label": "Work", "type": "location", "color": "#3498db"},
            {"id": "entity1", "label": "Organization", "type": "entity", "color": "#9b59b6"},
        ]

    def _defaultEdges(self) -> list[dict]:
        """Return the default edge structure."""
        return [
            {"source": "protagonist", "target": "antagonist", "type": "conflict", "label": "Rivalry"},
            {"source": "protagonist", "target": "mentor", "type": "mentor", "label": "Guidance"},
            {"source": "protagonist", "target": "location1", "type": "location", "label": "Lives at"},
            {"source": "antagonist", "target": "entity1", "type": "affiliation", "label": "Works for"},
        ]


class StoryBibleViewSettings(StoryViewSettings):
    """Story: Story Bible View Settings Class.

    Quick access dashboard for all reference material.
    """

    __slots__ = ("_showCharacters", "_showEntities", "_showLocations", "_showObjects")

    KIND = "storybible"

    def __init__(self) -> None:
        super().__init__()
        self._showCharacters = True
        self._showLocations = True
        self._showEntities = True
        self._showObjects = True

    ##
    #  Properties
    ##

    @property
    def showCharacters(self) -> bool:
        """Return whether to show characters."""
        return self._showCharacters

    @property
    def showLocations(self) -> bool:
        """Return whether to show locations."""
        return self._showLocations

    @property
    def showEntities(self) -> bool:
        """Return whether to show entities."""
        return self._showEntities

    @property
    def showObjects(self) -> bool:
        """Return whether to show objects."""
        return self._showObjects

    ##
    #  Setters
    ##

    def setShowCharacters(self, show: bool) -> None:
        """Set whether to show characters."""
        self._showCharacters = show
        self._changed = True

    def setShowLocations(self, show: bool) -> None:
        """Set whether to show locations."""
        self._showLocations = show
        self._changed = True

    def setShowEntities(self, show: bool) -> None:
        """Set whether to show entities."""
        self._showEntities = show
        self._changed = True

    def setShowObjects(self, show: bool) -> None:
        """Set whether to show objects."""
        self._showObjects = show
        self._changed = True

    ##
    #  Methods
    ##

    def updateSettings(self, source: StoryViewSettings) -> None:
        """Update the name and settings values."""
        super().updateSettings(source)
        if isinstance(source, StoryBibleViewSettings):  # pragma: no branch
            self._showCharacters = source.showCharacters
            self._showLocations = source.showLocations
            self._showEntities = source.showEntities
            self._showObjects = source.showObjects

    def pack(self) -> dict:
        """Pack all content into a JSON compatible dictionary."""
        data = super().pack()
        data["showCharacters"] = self._showCharacters
        data["showLocations"] = self._showLocations
        data["showEntities"] = self._showEntities
        data["showObjects"] = self._showObjects
        return data

    def unpack(self, data: dict) -> None:
        """Unpack a dictionary and populate the class."""
        super().unpack(data)
        self._showCharacters = data.get("showCharacters", True)
        self._showLocations = data.get("showLocations", True)
        self._showEntities = data.get("showEntities", True)
        self._showObjects = data.get("showObjects", True)


class PlotThreadHeatmapViewSettings(StoryViewSettings):
    """Story: Plot Thread Heatmap View Settings Class.

    Visualize subplot density per chapter/beat.
    """

    __slots__ = ("_colorScheme", "_showDensity")

    KIND = "plotthreadheatmap"

    def __init__(self) -> None:
        super().__init__()
        self._showDensity = True
        self._colorScheme = "viridis"

    ##
    #  Properties
    ##

    @property
    def showDensity(self) -> bool:
        """Return whether to show density."""
        return self._showDensity

    @property
    def colorScheme(self) -> str:
        """Return the color scheme."""
        return self._colorScheme

    ##
    #  Setters
    ##

    def setShowDensity(self, show: bool) -> None:
        """Set whether to show density."""
        self._showDensity = show
        self._changed = True

    def setColorScheme(self, scheme: str) -> None:
        """Set the color scheme."""
        self._colorScheme = scheme
        self._changed = True

    ##
    #  Methods
    ##

    def updateSettings(self, source: StoryViewSettings) -> None:
        """Update the name and settings values."""
        super().updateSettings(source)
        if isinstance(source, PlotThreadHeatmapViewSettings):  # pragma: no branch
            self._showDensity = source.showDensity
            self._colorScheme = source.colorScheme

    def pack(self) -> dict:
        """Pack all content into a JSON compatible dictionary."""
        data = super().pack()
        data["showDensity"] = self._showDensity
        data["colorScheme"] = self._colorScheme
        return data

    def unpack(self, data: dict) -> None:
        """Unpack a dictionary and populate the class."""
        super().unpack(data)
        self._showDensity = data.get("showDensity", True)
        self._colorScheme = data.get("colorScheme", "viridis")


class StoryViewCollection:
    """Story: Story View Collection Class.

    All story views of a project, saved as a single JSON file.
    """

    def __init__(self, project: NWProject) -> None:
        self._project = project
        self._lastView = ""
        self._highlight = ""
        self._views: dict[str, StoryViewSettings] = {}
        self._unknown: dict[str, dict] = {}
        self._loadCollection()

    def __len__(self) -> int:
        """Return the number of story views."""
        return len(self._views)

    ##
    #  Properties
    ##

    @property
    def lastView(self) -> str:
        """Return the last active view ID."""
        return self._lastView

    @property
    def highlight(self) -> str:
        """Return the highlighted reference tag key."""
        return self._highlight

    ##
    #  Getters
    ##

    def getStoryView(self, viewID: str) -> Optional[StoryViewSettings]:
        """Get a specific story views settings object."""
        return self._views.get(viewID, None)

    ##
    #  Setters
    ##

    def setStoryView(self, view: StoryViewSettings) -> None:
        """Set story views settings data in the collection."""
        if isinstance(view, StoryViewSettings):
            self._views[view.viewID] = view
            self._saveCollection()

    def setStoryViewsState(self, lastView: str, highlight: str, order: list[str]) -> None:
        """Set the last view, the highlight and the view order, and save
        if anything changed.
        """
        changed = (
            lastView != self._lastView
            or highlight != self._highlight
            or any(v.stateChanged for v in self._views.values())
        )
        self._lastView = lastView
        self._highlight = highlight
        for i, key in enumerate(order):
            if (view := self._views.get(key)) and view.order != i:
                view.setOrder(i)
                changed = True
        if changed:
            self._saveCollection()
            for view in self._views.values():
                view.resetChangedState()

    ##
    #  Methods
    ##

    def removeStoryView(self, viewID: str) -> None:
        """Remove a story view from the collection."""
        self._views.pop(viewID, None)
        self._saveCollection()

    def storyViews(self) -> Iterable[StoryViewSettings]:
        """Iterate over all available story views."""
        yield from sorted(self._views.values(), key=lambda x: x.order)

    ##
    #  Internal Functions
    ##

    def _loadCollection(self) -> bool:
        """Load story view collections file."""
        viewsFile = self._project.storage.getMetaFile(nwFiles.VIEWS_FILE)
        if not isinstance(viewsFile, Path):
            return False
        if not safeExists(viewsFile):
            return True

        logger.debug("Loading story views file")
        try:
            with open(viewsFile, mode="r", encoding="utf-8") as inFile:
                data = json.load(inFile)
        except Exception:
            logger.error("Failed to load story views file")
            logException()
            return False

        if not isinstance(data, dict):
            logger.error("Story views file is not a JSON object")
            return False

        views = data.get("UmbraEdit.storyViews", None)
        if not isinstance(views, dict):
            logger.error("No UmbraEdit.storyViews in the story views file")
            return False

        for key, entry in views.items():
            if key == "lastView":
                self._lastView = str(entry)
            elif key == "highlight":
                self._highlight = str(entry)
            elif isinstance(entry, dict):
                if view := StoryViewSettings.fromDict(entry):
                    self._views[view.viewID] = view
                else:
                    # Preserve views from newer versions
                    logger.warning("Unknown story view kind '%s'", entry.get("kind"))
                    self._unknown[key] = entry

        return True

    def _saveCollection(self) -> bool:
        """Save story view collections file."""
        viewsFile = self._project.storage.getMetaFile(nwFiles.VIEWS_FILE)
        if not isinstance(viewsFile, Path):
            return False

        logger.debug("Saving story views file")
        try:
            data: dict[str, str | dict] = {
                "lastView": self._lastView,
                "highlight": self._highlight,
            }
            data.update(self._unknown)
            data.update({k: v.pack() for k, v in self._views.items()})
            with open(viewsFile, mode="w+", encoding="utf-8", newline=CONFIG.lineEnding) as outFile:
                outFile.write(jsonEncode({"UmbraEdit.storyViews": data}, nmax=4))
        except Exception:
            logger.error("Failed to save story views file")
            logException()
            return False

        return True
