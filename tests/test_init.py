"""
UmbraEdit - App Init Tests
============================

This file is a part of UmbraEdit.

Copyright (C) 2020 Veronica Berglyd Olsen and novelWriter contributors.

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
Changes: The tests for the application bundle and the process title were added.
"""  # noqa

from __future__ import annotations

import ctypes
import logging
import sys

from pathlib import Path
from types import ModuleType
from unittest.mock import Mock

import pytest

from PyQt6.QtWidgets import QApplication

from umbraedit import (
    BLUE,
    CONFIG,
    END,
    FILE,
    LINE,
    LVLC,
    LVLP,
    TEXT,
    TIME,
    WHITE,
    _createApp,
    inAppBundle,
    logger,
    main,
    setProcessTitle,
)
from umbraedit.splash import NSplashScreen

from tests.helpers import clearLogHandlers


@pytest.fixture(autouse=True)
def mockSingleInstance(monkeypatch: pytest.MonkeyPatch):
    """Keep launch tests independent from the user's instance lock."""
    monkeypatch.setattr("umbraedit.singleinstance.checkSingleInstance", lambda: True)


@pytest.mark.base
def testInit_Launch(caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch, fncPath: Path):
    """Check launching the main GUI."""
    monkeypatch.setattr(NSplashScreen, "show", lambda *a: None)
    monkeypatch.setattr(NSplashScreen, "finish", lambda *a: None)
    monkeypatch.setattr("umbraedit.splash.sleep", lambda *a: None)
    monkeypatch.setattr("umbraedit._createApp", lambda *a: Mock())
    monkeypatch.setattr("umbraedit.guimain.GuiMain", Mock())
    monkeypatch.setattr(sys, "exit", Mock())

    # Default Launch
    main([f"--config={fncPath}", f"--data={fncPath}"])
    assert CONFIG._confPath == fncPath
    assert CONFIG._dataPath == fncPath

    # Darwin Launch Error Handling
    with monkeypatch.context() as mp:
        mp.setattr(sys, "platform", "darwin")
        mp.setitem(sys.modules, "Foundation", None)
        main([f"--config={fncPath}", f"--data={fncPath}"])

    # Darwin Launch, Success
    with monkeypatch.context() as mp:
        bundleInfo = {}
        mockBundle = Mock()
        mockBundle.localizedInfoDictionary = Mock(return_value=None)
        mockBundle.infoDictionary = Mock(return_value=bundleInfo)
        mockNSBundle = Mock()
        mockNSBundle.mainBundle = Mock(return_value=mockBundle)
        mockFoundation = ModuleType("Foundation")
        mockFoundation.NSBundle = mockNSBundle  # type: ignore
        mp.setattr(sys, "platform", "darwin")
        mp.setitem(sys.modules, "Foundation", mockFoundation)
        main([f"--config={fncPath}", f"--data={fncPath}"])
        assert bundleInfo["CFBundleName"] == "UmbraEdit"

    # Windows Launch Error Handling
    with monkeypatch.context() as mp:
        mp.setattr(sys, "platform", "win32")
        mp.setitem(sys.modules, "ctypes", None)
        main([f"--config={fncPath}", f"--data={fncPath}"])

    # Windows Launch, Success
    with monkeypatch.context() as mp:
        mp.setattr(sys, "platform", "win32")
        mp.setattr(ctypes, "windll", Mock(), raising=False)
        main([f"--config={fncPath}", f"--data={fncPath}"])

    # Other Platform
    with monkeypatch.context() as mp:
        mp.setattr(sys, "platform", "freebsd")
        main([f"--config={fncPath}", f"--data={fncPath}"])


@pytest.mark.base
def testInit_CreateApp(caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch, fncPath: Path):
    """Check creating the Qt app."""
    monkeypatch.setattr("PyQt6.QtWidgets.QApplication.__init__", lambda *a: None)
    monkeypatch.setattr("PyQt6.QtWidgets.QApplication.setApplicationName", lambda *a: None)
    monkeypatch.setattr("PyQt6.QtWidgets.QApplication.setApplicationVersion", lambda *a: None)
    monkeypatch.setattr("PyQt6.QtWidgets.QApplication.setWindowIcon", lambda *a: None)
    monkeypatch.setattr("PyQt6.QtWidgets.QApplication.setOrganizationDomain", lambda *a: None)
    monkeypatch.setattr("PyQt6.QtWidgets.QApplication.exec", lambda *a: 0)

    app = _createApp()
    assert isinstance(app, QApplication)


@pytest.mark.base
def testInit_ProcessTitle(monkeypatch: pytest.MonkeyPatch):
    """Check that the process title is only set outside of macOS bundles.

    On macOS, calling setproctitle from within an application bundle makes
    the operating system lose track of the bundle the process belongs to.
    The app then shows up as an unnamed application, which means a menu bar
    without an application name and no icon in the Dock.
    """
    mockTitle = Mock()
    mockModule = ModuleType("setproctitle")
    mockModule.setproctitle = mockTitle  # type: ignore

    # Outside of a bundle, the process title is set
    with monkeypatch.context() as mp:
        mp.setitem(sys.modules, "setproctitle", mockModule)
        mp.setattr(sys, "platform", "linux")
        setProcessTitle()
    mockTitle.assert_called_once_with(CONFIG.appName)

    # Inside a macOS app bundle, the process title is left alone
    mockTitle.reset_mock()
    with monkeypatch.context() as mp:
        mp.setitem(sys.modules, "setproctitle", mockModule)
        mp.setattr(sys, "platform", "darwin")
        mp.setattr(sys, "executable", "/Applications/UmbraEdit.app/Contents/Resources/python/bin/python3.12")
        setProcessTitle()
    mockTitle.assert_not_called()

    # On macOS outside of a bundle, the process title is set
    mockTitle.reset_mock()
    with monkeypatch.context() as mp:
        mp.setitem(sys.modules, "setproctitle", mockModule)
        mp.setattr(sys, "platform", "darwin")
        mp.setattr(sys, "executable", "/usr/local/bin/python3")
        setProcessTitle()
    mockTitle.assert_called_once_with(CONFIG.appName)

    # If setproctitle is not installed, it is silently ignored
    with monkeypatch.context() as mp:
        mp.setitem(sys.modules, "setproctitle", None)
        mp.setattr(sys, "platform", "linux")
        setProcessTitle()


@pytest.mark.base
def testInit_InAppBundle(monkeypatch: pytest.MonkeyPatch):
    """Check that macOS application bundles are detected."""
    with monkeypatch.context() as mp:
        mp.setattr(sys, "executable", "/Applications/UmbraEdit.app/Contents/Resources/python/bin/python3.12")
        assert inAppBundle() is True

    with monkeypatch.context() as mp:
        mp.setattr(sys, "executable", "/usr/local/bin/python3")
        assert inAppBundle() is False

    with monkeypatch.context() as mp:
        mp.setattr(sys, "executable", "/Users/user/venv/bin/python")
        assert inAppBundle() is False


@pytest.mark.base
def testInit_Options(monkeypatch: pytest.MonkeyPatch, fncPath: Path):
    """Test command line options for logging level."""
    monkeypatch.setattr(NSplashScreen, "show", lambda *a: None)
    monkeypatch.setattr(NSplashScreen, "finish", lambda *a: None)
    monkeypatch.setattr("umbraedit.splash.sleep", lambda *a: None)

    gui = Mock()
    app = Mock()
    app.exec = Mock(return_value=0)

    monkeypatch.setattr("umbraedit._createApp", lambda *a: app)
    monkeypatch.setattr("umbraedit.guimain.GuiMain", lambda *a: gui)
    monkeypatch.setattr(sys, "argv", ["UmbraEdit.py", f"--config={fncPath}", f"--data={fncPath}"])

    # Defaults wo/Args
    gui.reset_mock()
    with pytest.raises(SystemExit) as ex:
        main()
    assert ex.value.code == 0
    assert logger.getEffectiveLevel() == logging.WARNING
    gui.postLaunchTasks.assert_called_once()
    gui.postLaunchTasks.assert_called_with(None)

    # Defaults
    with pytest.raises(SystemExit) as ex:
        main([f"--config={fncPath}", f"--data={fncPath}", "--meminfo"])
    assert ex.value.code == 0
    assert CONFIG.memInfo is True

    def getFormat() -> str:
        formatter = logger.handlers[0].formatter
        assert formatter is not None
        fmt = formatter._fmt
        assert fmt is not None
        return fmt

    # Log Levels w/Color
    clearLogHandlers()
    with pytest.raises(SystemExit) as ex:
        main(["--info", "--color", f"--config={fncPath}", f"--data={fncPath}"])
    assert ex.value.code == 0
    assert logger.getEffectiveLevel() == logging.INFO
    assert getFormat() == f"{LVLC}  {TEXT}"

    clearLogHandlers()
    with pytest.raises(SystemExit) as ex:
        main(["--debug", "--color", f"--config={fncPath}", f"--data={fncPath}"])
    assert ex.value.code == 0
    assert logger.getEffectiveLevel() == logging.DEBUG
    assert getFormat() == f"{TIME}  {BLUE}{FILE}{END}:{WHITE}{LINE}{END}  {LVLC}  {TEXT}"

    # Log Levels wo/Color
    clearLogHandlers()
    with pytest.raises(SystemExit) as ex:
        main(["--info", f"--config={fncPath}", f"--data={fncPath}"])
    assert ex.value.code == 0
    assert logger.getEffectiveLevel() == logging.INFO
    assert getFormat() == f"{LVLP}  {TEXT}"

    clearLogHandlers()
    with pytest.raises(SystemExit) as ex:
        main(["--debug", f"--config={fncPath}", f"--data={fncPath}"])
    assert ex.value.code == 0
    assert logger.getEffectiveLevel() == logging.DEBUG
    assert getFormat() == f"{TIME}  {FILE}:{LINE}  {LVLP}  {TEXT}"

    # Help and Version
    with pytest.raises(SystemExit) as ex:
        main(["--help", f"--config={fncPath}", f"--data={fncPath}"])
    assert ex.value.code == 0

    with pytest.raises(SystemExit) as ex:
        main(["--version", f"--config={fncPath}", f"--data={fncPath}"])
    assert ex.value.code == 0

    # Invalid options
    with pytest.raises(SystemExit) as ex:
        main(["--invalid", f"--config={fncPath}", f"--data={fncPath}"])
    assert ex.value.code == 2

    # Project Path
    gui.reset_mock()
    with pytest.raises(SystemExit) as ex:
        main([f"--config={fncPath}", f"--data={fncPath}", "sample/"])
    assert ex.value.code == 0
    gui.postLaunchTasks.assert_called_once()
    gui.postLaunchTasks.assert_called_with("sample/")


@pytest.mark.base
def testInit_Imports(caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch, fncPath: Path):
    """Check import error handling."""
    monkeypatch.setattr("umbraedit._createApp", lambda *a: Mock())
    monkeypatch.setattr("umbraedit.guimain.GuiMain", lambda *a: Mock())

    monkeypatch.setattr("PyQt6.QtWidgets.QApplication.__init__", lambda *a: None)
    monkeypatch.setattr("PyQt6.QtWidgets.QApplication.exec", lambda *a: 0)
    monkeypatch.setattr("PyQt6.QtWidgets.QErrorMessage.__init__", lambda *a: None)
    monkeypatch.setattr("PyQt6.QtWidgets.QErrorMessage.resize", lambda *a: None)
    monkeypatch.setattr("PyQt6.QtWidgets.QErrorMessage.showMessage", lambda *a: None)
    monkeypatch.setattr("sys.hexversion", 0x0)
    monkeypatch.setattr("umbraedit.CONFIG.verQtValue", 0x050000)
    monkeypatch.setattr("umbraedit.CONFIG.verPyQtValue", 0x050000)

    with pytest.raises(SystemExit) as ex:
        main([f"--config={fncPath}", f"--data={fncPath}"])

    assert ex.value.code & 4 == 4  # Python version not satisfied  # type: ignore
    assert ex.value.code & 8 == 8  # Qt version not satisfied  # type: ignore
    assert ex.value.code & 16 == 16  # PyQt version not satisfied  # type: ignore

    assert "At least Python" in caplog.messages[0]
    assert "At least Qt6" in caplog.messages[1]
    assert "At least PyQt6" in caplog.messages[2]
