"""
UmbraEdit - Project Search Tool
=================================

This file is a part of UmbraEdit.

Copyright (C) 2022 Veronica Berglyd Olsen and novelWriter contributors.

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
Changes: The index node is iterated through its values accessor, and the date filter is typed and
simplified.
"""  # noqa

from __future__ import annotations

import logging
import re

from typing import TYPE_CHECKING

from umbraedit import SHARED
from umbraedit.constants import nwConst, nwStyles

if TYPE_CHECKING:
    from collections.abc import Iterable

    from umbraedit.core.index import Index
    from umbraedit.core.item import ProjectItem
    from umbraedit.core.project import NWProject
    from umbraedit.core.storage import ProjectStorage

logger = logging.getLogger(__name__)

T_SearchResults = list[tuple[int, int, str, int]]


class DocSearch:
    """Tool: Search Documents.

    A global document search class.
    """

    __slots__ = (
        "_characterFilter",
        "_dateFrom",
        "_dateTo",
        "_docsInactive",
        "_docsNotes",
        "_docsNovel",
        "_escape",
        "_fullText",
        "_opts",
        "_regEx",
        "_skipRoots",
        "_tagFilter",
        "_textBody",
        "_textComments",
        "_textHeadings",
        "_textMeta",
        "_words",
    )

    def __init__(self) -> None:
        self._regEx = re.compile(r"")
        self._opts = re.IGNORECASE
        self._words = False
        self._escape = True

        # Filters
        self._docsNovel = True
        self._docsNotes = True
        self._docsInactive = True
        self._skipRoots: list[str] = []
        self._textHeadings = True
        self._textMeta = True
        self._textComments = True
        self._textBody = True
        self._fullText = True
        # Additional filters for tags, characters, dates
        self._tagFilter: set[str] = set()
        self._characterFilter: set[str] = set()
        self._dateFrom: float | None = None
        self._dateTo: float | None = None

    ##
    #  Setters
    ##

    def setCaseSensitive(self, state: bool) -> None:
        """Set the case sensitive search flag."""
        self._opts = 0 if state else re.IGNORECASE

    def setWholeWords(self, state: bool) -> None:
        """Set the whole words search flag."""
        self._words = state

    def setUserRegEx(self, state: bool) -> None:
        """Set the escape flag to the opposite state."""
        self._escape = not state

    def setDocumentFilters(self, novel: bool, notes: bool, inactive: bool) -> None:
        """Set the document type filters."""
        self._docsNovel = novel
        self._docsNotes = notes
        self._docsInactive = inactive

    def setSkipRoots(self, roots: list[str]) -> None:
        """Set the list of root handles to skip during the search."""
        self._skipRoots = roots

    def setContentFilters(self, headings: bool, meta: bool, comments: bool, body: bool) -> None:
        """Set the content type filters."""
        self._textHeadings = headings
        self._textMeta = meta
        self._textComments = comments
        self._textBody = body
        self._fullText = headings and meta and comments and body

    def setTagFilter(self, tags: set[str]) -> None:
        """Set the tag filter (wiki links and @tags)."""
        self._tagFilter = tags

    def setCharacterFilter(self, characters: set[str]) -> None:
        """Set the character filter."""
        self._characterFilter = characters

    def setDateRange(self, dateFrom: float | None, dateTo: float | None) -> None:
        """Set the date range filter (timestamps)."""
        self._dateFrom = dateFrom
        self._dateTo = dateTo

    ##
    #  Methods
    ##

    def iterSearch(self, project: NWProject, search: str) -> Iterable[tuple[ProjectItem, T_SearchResults, bool]]:
        """Iterate through documents in a project and apply search."""
        self._regEx = re.compile(self._buildPattern(search), self._opts)
        logger.debug("Searching with pattern '%s'", self._regEx.pattern)
        storage = project.storage
        index = project.index
        SHARED.initMainProgress(len(project.tree))
        for item in project.tree:
            SHARED.incMainProgress()
            if (
                item.isFileType()
                and item.itemRoot not in self._skipRoots
                and ((self._docsNovel and item.isDocumentLayout()) or (self._docsNotes and item.isNoteLayout()))
                and (item.isActive or (self._docsInactive and not item.isActive))
            ):
                # Check tag filter
                if self._tagFilter and not self._itemMatchesTagFilter(item.itemHandle, index):
                    continue
                # Check character filter
                if self._characterFilter and not self._itemMatchesCharacterFilter(item.itemHandle, index):
                    continue
                # Check date range filter
                if (self._dateFrom is not None or self._dateTo is not None) and not self._itemMatchesDateFilter(
                    item.itemHandle, storage
                ):
                    continue
                results, capped = self.searchText(storage.getDocumentText(item.itemHandle))
                yield item, results, capped
        SHARED.clearMainProgress()
        return

    def _itemMatchesTagFilter(self, tHandle: str, index: Index) -> bool:
        """Check if the document has any of the filtered tags."""
        if not self._tagFilter:
            return True
        itemData = index.getItemData(tHandle)
        if not itemData:
            return False
        for heading in itemData.values():
            refs = heading.references
            for tagKey in refs:
                tagName = index._tagsIndex.tagName(tagKey)
                if tagName and tagName in self._tagFilter:
                    return True
            # Also check the heading's main tag
            if heading.tag:
                tagName = index._tagsIndex.tagName(heading.tag)
                if tagName and tagName in self._tagFilter:
                    return True
        return False

    def _itemMatchesCharacterFilter(self, tHandle: str, index: Index) -> bool:
        """Check if the document references any of the filtered characters."""
        if not self._characterFilter:
            return True
        itemData = index.getItemData(tHandle)
        if not itemData:
            return False
        for heading in itemData.values():
            refs = heading.references
            # Check character references (character keyword)
            if "character" in refs:
                for tagKey in refs["character"]:
                    tagName = index._tagsIndex.tagName(tagKey)
                    if tagName and tagName in self._characterFilter:
                        return True
        return False

    def _itemMatchesDateFilter(self, tHandle: str, storage: "ProjectStorage") -> bool:
        """Check if the document's modification time falls within the date range."""
        doc = storage.getDocument(tHandle)
        if not doc:
            return False
        # Get modification time from the document file
        try:
            contentPath = storage.contentPath
            if not contentPath:
                return True
            docPath = contentPath / f"{tHandle}.md"
            if not docPath.exists():
                return True
            mtime = docPath.stat().st_mtime
            if self._dateFrom is not None and mtime < self._dateFrom:
                return False
            return not (self._dateTo is not None and mtime > self._dateTo)
        except Exception:
            return True

    def searchText(self, text: str) -> tuple[T_SearchResults, bool]:
        """Search a piece of text for RegEx matches."""
        result = []
        prev = -1

        if not self._fullText:
            filtered = []
            for line in text.splitlines(keepends=True):
                if line.strip():
                    overwrite = 0
                    temp = line.rstrip("\n")
                    if line.startswith(nwStyles.H_MARKERS):
                        overwrite = 0 if self._textHeadings else len(temp)
                    elif line[0] == "@":
                        overwrite = 0 if self._textMeta else len(temp)
                    elif line[0] == "%":
                        overwrite = 0 if self._textComments else len(temp)
                    else:
                        overwrite = 0 if self._textBody else len(temp)
                    filtered.append((" " * overwrite) + line[overwrite:])
                else:
                    filtered.append(line)

            text = "".join(filtered)

        for res in self._regEx.finditer(text):
            pos = res.start(0)
            num = len(res.group(0))
            end = pos + num

            # Ignore zero length matches at the same position as the previous match
            if num == 0 and pos == prev:
                continue
            prev = end

            sBr = text.rfind("\n", 0, pos) + 1
            eBr = text.find("\n", end)
            eBr = eBr if eBr != -1 else len(text)

            left = max(sBr, pos - 20)
            if left > sBr and (space := text.find(" ", left, pos)) != -1:
                left = space + 1

            # Cap the context at 100 characters in total
            right = min(eBr, end + 80, left + 100)
            if right < eBr and (space := text.rfind(" ", end, right)) != -1:
                right = space

            if context := text[left:right]:
                result.append((pos, num, context, pos - left))
                if len(result) >= nwConst.MAX_SEARCH_RESULT:
                    return result, True

        return result, False

    ##
    #  Internal Functions
    ##

    def _buildPattern(self, search: str) -> str:
        """Build the search pattern string."""
        if self._escape:
            search = re.escape(search)
        if self._words:
            search = f"(?:^|\\b){search}(?:$|\\b)"
        return search
