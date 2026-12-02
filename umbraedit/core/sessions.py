"""
UmbraEdit - Project Session Log
=================================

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
Changes: The session log is written atomically, with file identity checks.
"""  # noqa

from __future__ import annotations

import json
import logging
import os

from pathlib import Path
from time import time
from typing import TYPE_CHECKING

from umbraedit import CONFIG, SHARED
from umbraedit.common import formatTimeStamp
from umbraedit.constants import nwFiles
from umbraedit.core.safeio import captureRegularFileIdentity, openRegularFile, writeFileAtomic
from umbraedit.error import logException

if TYPE_CHECKING:
    from collections.abc import Iterable

    from umbraedit.core.project import NWProject

logger = logging.getLogger(__name__)


class SessionLog:
    """Core: Session JSON Lines Log File.

    The class that wraps the session log file, which is in JSON Lines
    format. That is, one JSON object per line.
    """

    def __init__(self, project: NWProject) -> None:
        self._project = project
        self._start = 0.0

    ##
    #  Properties
    ##

    @property
    def start(self) -> float:
        """The session start time."""
        return self._start

    ##
    #  Methods
    ##

    def startSession(self) -> None:
        """Start the writing session."""
        self._start = time()

    def appendSession(self, idleTime: float) -> bool:
        """Append session statistics to the sessions log file.

        The log is rewritten atomically from its validated contents. This
        avoids following a link or appending to a file that was replaced
        concurrently after it was inspected.
        """
        storage = self._project.storage
        sessFile = storage.getMetaFile(nwFiles.SESS_FILE)
        parentIdentity = storage.metaIdentity
        if not isinstance(sessFile, Path) or parentIdentity is None:
            return False

        now = time()
        iWNovel, iWNotes, iCNovel, iCNotes = self._project.data.initCounts
        cWNovel, cWNotes, cCNovel, cCNotes = self._project.data.currCounts
        iWTotal = iWNovel + iWNotes
        iCTotal = iCNovel + iCNotes
        wDiff = cWNovel + cWNotes - iWTotal
        cDiff = cCNovel + cCNotes - iCTotal
        sTime = now - self._start

        logger.info("The session lasted %d seconds and added %d words and %d characters", int(sTime), wDiff, cDiff)
        if sTime < 300 and (wDiff == 0 or cDiff == 0):
            logger.info("Session too short, skipping log entry")
            return False

        record = self.createRecord(
            start=formatTimeStamp(self._start),
            end=formatTimeStamp(now),
            novel=cWNovel,
            notes=cWNotes,
            idle=round(idleTime),
            cnovel=cCNovel,
            cnotes=cCNotes,
        )
        lineEnding = CONFIG.lineEnding if isinstance(CONFIG.lineEnding, str) else os.linesep

        def encodeRecord(text: str) -> bytes:
            """Encode a record with the configured line ending."""
            return text.replace("\r\n", "\n").replace("\r", "\n").replace("\n", lineEnding).encode("utf-8")

        try:
            targetIdentity = captureRegularFileIdentity(sessFile)
            if targetIdentity is None:
                payload = encodeRecord(self.createInitial(iWTotal)) + encodeRecord(record)
            else:
                with openRegularFile(
                    sessFile,
                    expectedParent=parentIdentity,
                    expectedIdentity=targetIdentity,
                ) as inFile:
                    payload = inFile.read() + encodeRecord(record)

            writeFileAtomic(
                sessFile,
                payload,
                expectedParent=parentIdentity,
                expectedTarget=targetIdentity,
                replaceExisting=targetIdentity is not None,
                quarantineParent=storage.runtimePath,
                expectedQuarantineParent=storage.rootIdentity,
            )
        except Exception as exc:
            SHARED.appendErrorMessage(exc)
            logger.error("Failed to write to session stats file")
            logException()
            return False

        return True

    def iterRecords(self) -> Iterable[dict]:
        """Iterate through all records in the log."""
        storage = self._project.storage
        sessFile = storage.getMetaFile(nwFiles.SESS_FILE)
        parentIdentity = storage.metaIdentity
        try:
            if isinstance(sessFile, Path) and parentIdentity is not None:
                targetIdentity = captureRegularFileIdentity(sessFile)
                if targetIdentity is not None:
                    with openRegularFile(
                        sessFile,
                        expectedParent=parentIdentity,
                        expectedIdentity=targetIdentity,
                    ) as inFile:
                        for line in inFile:
                            yield json.loads(line)
        except Exception:
            logger.error("Failed to process session stats file")
            logException()

    def createInitial(self, total: int) -> str:
        """Low level function to create the initial log file record."""
        data = json.dumps({"type": "initial", "offset": total})
        return f"{data}\n"

    def createRecord(
        self,
        start: str,
        end: str,
        novel: int,
        notes: int,
        idle: int,
        cnovel: int = 0,
        cnotes: int = 0,
    ) -> str:
        """Low level function to create a log record."""
        data = json.dumps({
            "type": "record",
            "start": start,
            "end": end,
            "novel": novel,
            "notes": notes,
            "cnovel": cnovel,
            "cnotes": cnotes,
            "idle": idle,
        })
        return f"{data}\n"
