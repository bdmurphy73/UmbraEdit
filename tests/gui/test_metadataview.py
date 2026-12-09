"""
UmbraEdit - GUI MetaData View Tests
====================================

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

from pathlib import Path
from typing import Any

import pytest

from PyQt6.QtWidgets import QTreeWidgetItem
from pytestqt.qtbot import QtBot

from umbraedit.core.project import NWProject
from umbraedit.enum import nwView
from umbraedit.guimain import GuiMain
from umbraedit.types import QtUserRole
from umbraedit.umbra.metadata import loadMetadata
from umbraedit.umbra.pages import PageManager

from tests.helpers import buildTestProject


def _findItem(view: Any, node: str, value: str) -> QTreeWidgetItem | None:
    """Find a tree item by its node type and value."""
    stack = [view.mdTree.topLevelItem(i) for i in range(view.mdTree.topLevelItemCount())]
    while stack:
        item = stack.pop(0)
        if item is None:
            continue
        data = item.data(0, QtUserRole)
        if isinstance(data, tuple) and len(data) == 2 and data[0] == node and data[1] == value:
            return item
        stack.extend(item.child(i) for i in range(item.childCount()))
    return None


@pytest.mark.gui
def testGuiMetaDataView_NoProject(qtbot: QtBot, nwGUI: GuiMain):
    """Test the MetaData View when no project is open."""
    view = nwGUI.metaDataView
    assert view.mdTree.topLevelItemCount() == 0
    assert view.tbAdd.isEnabled() is False
    assert view.tbRemove.isEnabled() is False
    assert view.mdStack.currentWidget() is view.infoLabel


@pytest.mark.gui
def testGuiMetaDataView_OpenProject(qtbot: QtBot, projPath: Path, nwGUI: GuiMain):
    """Test that the MetaData View is populated when a project opens."""
    buildTestProject(NWProject(), projPath)
    assert nwGUI.openProject(projPath) is True

    view = nwGUI.metaDataView
    assert view.mdTree.topLevelItemCount() == 3

    labels = []
    for i in range(3):
        item = view.mdTree.topLevelItem(i)
        assert item is not None
        labels.append(item.text(0))
    assert labels == ["Front Matter", "Metadata", "Back Matter"]

    # A project always has a front and back matter set
    manager = PageManager(projPath)
    pages = manager.getAllPages()
    assert len(pages) == 10
    assert len(manager.getPagesByMatter("front")) == 7
    assert len(manager.getPagesByMatter("back")) == 3

    # The pages file is written to the project sidecar folder
    assert (projPath / "umbra" / "pages.json").is_file()

    # The metadata group has an entry for the book, each format, and the
    # custom fields
    metaGroup = view.mdTree.topLevelItem(1)
    assert metaGroup is not None
    assert metaGroup.childCount() == 6
    child = metaGroup.child(0)
    assert child is not None
    assert child.text(0) == "Book"
    child = metaGroup.child(1)
    assert child is not None
    assert child.text(0) == "Paperback"
    child = metaGroup.child(2)
    assert child is not None
    assert child.text(0) == "Hardback"
    child = metaGroup.child(3)
    assert child is not None
    assert child.text(0) == "EPUB"
    child = metaGroup.child(4)
    assert child is not None
    assert child.text(0) == "Audiobook"
    child = metaGroup.child(5)
    assert child is not None
    assert child.text(0) == "Custom Fields"

    # Closing the project clears the view
    assert nwGUI.closeProject() is True
    assert view.mdTree.topLevelItemCount() == 0


@pytest.mark.gui
def testGuiMetaDataView_EditPage(qtbot: QtBot, projPath: Path, nwGUI: GuiMain):
    """Test editing the fields and content of a page."""
    buildTestProject(NWProject(), projPath)
    assert nwGUI.openProject(projPath) is True

    view = nwGUI.metaDataView
    item = _findItem(view, "page", "page-titlePage")
    assert item is not None

    view.mdTree.setCurrentItem(item)
    assert view.mdStack.currentWidget() is view.pageEditor
    assert view._currentPage == "page-titlePage"

    # Set the title field of the page
    view.pageEditor.form._editors["title"].setText("The Book Title")  # pyright: ignore[reportAttributeAccessIssue]
    view.pageEditor.contentEdit.setPlainText("Some front matter text.")
    view._saveChanges()

    manager = PageManager(projPath)
    page = manager.getPage("page-titlePage")
    assert page is not None
    assert page["fields"]["title"] == "The Book Title"
    assert page["content"] == "Some front matter text."

    # The data is stored in the project's sidecar folder
    data = json.loads((projPath / "umbra" / "pages.json").read_text(encoding="utf-8"))
    assert data["pages"]["page-titlePage"]["fields"]["title"] == "The Book Title"


@pytest.mark.gui
def testGuiMetaDataView_EditBook(qtbot: QtBot, projPath: Path, nwGUI: GuiMain):
    """Test editing the book metadata."""
    buildTestProject(NWProject(), projPath)
    assert nwGUI.openProject(projPath) is True

    view = nwGUI.metaDataView
    item = _findItem(view, "book", "book")
    assert item is not None

    view.mdTree.setCurrentItem(item)
    assert view.mdStack.currentWidget() is view.metaEditor
    assert view._currentMeta == "book"

    view.metaEditor.form._editors["title"].setText("A Novel")  # pyright: ignore[reportAttributeAccessIssue]
    view.metaEditor.form._editors["author"].setText("Jane Doe")  # pyright: ignore[reportAttributeAccessIssue]
    view.metaEditor.form._editors["keywords"].setText("one, two")  # pyright: ignore[reportAttributeAccessIssue]
    view._saveChanges()

    metadata = loadMetadata(projPath)
    assert metadata.book["title"] == "A Novel"
    assert metadata.book["author"] == "Jane Doe"
    assert metadata.book["keywords"] == ["one", "two"]

    data = json.loads((projPath / "umbra" / "metadata.json").read_text(encoding="utf-8"))
    assert data["book"]["title"] == "A Novel"


@pytest.mark.gui
def testGuiMetaDataView_EditFormat(qtbot: QtBot, projPath: Path, nwGUI: GuiMain):
    """Test editing the metadata of a publication format."""
    buildTestProject(NWProject(), projPath)
    assert nwGUI.openProject(projPath) is True

    view = nwGUI.metaDataView
    item = _findItem(view, "format", "paperback")
    assert item is not None

    view.mdTree.setCurrentItem(item)
    assert view._currentMeta == "format:paperback"

    view.metaEditor.form._editors["isbn"].setText("9781234567897")  # pyright: ignore[reportAttributeAccessIssue]
    view.metaEditor.form._editors["enabled"].setChecked(True)  # pyright: ignore[reportAttributeAccessIssue]
    view._saveChanges()

    metadata = loadMetadata(projPath)
    assert metadata.formats["paperback"]["isbn"] == "9781234567897"
    assert metadata.formats["paperback"]["enabled"] is True


@pytest.mark.gui
def testGuiMetaDataView_CustomFields(qtbot: QtBot, projPath: Path, nwGUI: GuiMain):
    """Test editing the custom metadata fields."""
    buildTestProject(NWProject(), projPath)
    assert nwGUI.openProject(projPath) is True

    view = nwGUI.metaDataView
    item = _findItem(view, "custom", "custom")
    assert item is not None

    view.mdTree.setCurrentItem(item)
    assert view._currentMeta == "custom"

    view.metaEditor._addCustomRow()
    table = view.metaEditor.customTable
    item0 = table.item(0, 0)
    item1 = table.item(0, 1)
    assert item0 is not None
    assert item1 is not None
    item0.setText("dedicationName")
    item1.setText("Jane Doe")
    view._saveChanges()

    metadata = loadMetadata(projPath)
    assert metadata.custom["dedicationName"] == "Jane Doe"


@pytest.mark.gui
def testGuiMetaDataView_AddRemovePage(qtbot: QtBot, projPath: Path, nwGUI: GuiMain):
    """Test adding and removing a page from the project."""
    buildTestProject(NWProject(), projPath)
    assert nwGUI.openProject(projPath) is True

    view = nwGUI.metaDataView
    assert view._manager is not None
    view._manager.createPage("appendix", "page-appendix", "back", 40)
    view._buildTree()

    item = _findItem(view, "page", "page-appendix")
    assert item is not None

    view.mdTree.setCurrentItem(item)
    assert view._currentPage == "page-appendix"
    assert view.tbRemove.isEnabled() is True

    view._removePage()
    assert view._manager.getPage("page-appendix") is None
    assert view._currentPage == ""


@pytest.mark.gui
def testGuiMetaDataView_SideBarButton(qtbot: QtBot, nwGUI: GuiMain):
    """Test the side bar button of the MetaData View."""
    sidebar = nwGUI.sideBar
    button = sidebar.tbMetaData

    assert button.text() == "[md]"
    assert button.toolTip() == "MetaData View"

    with qtbot.waitSignal(sidebar.requestViewChange, timeout=1000) as signal:
        button.click()
    assert signal.args == [nwView.METADATA, True]

    nwGUI.changeView(nwView.METADATA)
    assert nwGUI.projStack.currentWidget() is nwGUI.metaDataView
