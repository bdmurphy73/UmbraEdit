"""
UmbraEdit - YAML Config Parser
===============================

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

from enum import Enum
from pathlib import Path
from typing import Optional, TypeVar, Union

import yaml

from PyQt6.QtGui import QFont

from umbraedit.common import checkBool, checkFloat, checkInt, checkPath, checkString

logger = logging.getLogger(__name__)

_T_Enum = TypeVar("_T_Enum", bound=Enum)

T_YamlValue = Union[str, int, float, bool, Path, list[str], list[int], Enum, QFont]
T_YamlObject = dict[str, T_YamlValue]
T_YamlConfig = dict[str, T_YamlObject]
T_ConfigMap = dict[tuple[str, str], tuple[str, str]]


class NYamlParser:
    """Core: YAML Config Parser.

    This is a wrapper around the standard yaml module. By default it
    assumes a two level section and key/value structure. If flat is set,
    it instead assumes a single flat level of key/value pairs with no
    sections at all. Either way, values may not be nested any deeper
    than this. The get* methods and _value take an optional section,
    which should always be None when flat is set.
    """

    __slots__ = ("_data", "_flat", "_map", "_root")

    def __init__(self, flat: bool = False, confMap: Optional[T_ConfigMap] = None) -> None:
        self._flat = flat
        self._data: T_YamlConfig = {}
        self._root: T_YamlObject = {}
        self._map: Optional[T_ConfigMap] = confMap

    def read(self, path: Path) -> None:
        """Read and parse YAML data from a file."""
        with open(path, mode="r", encoding="utf-8") as fileObj:
            self.readString(fileObj.read())

    def readString(self, text: str) -> None:
        """Read and parse YAML data from a string."""
        data = yaml.safe_load(text)
        if data is None:
            data = {}
        if self._flat:
            self._root = self._filterRoot(data)
        else:
            self._data = {}
            for section, values in data.items():
                if not isinstance(values, dict):
                    logger.error("Invalid config section '%s', expected key/value pairs", section)
                    continue
                self._data[section] = self._filterSection(section, values)

    def write(self, path: Path, data: T_YamlConfig | T_YamlObject) -> None:
        """Write a dict of sections, or a flat dict, to a file."""
        with open(path, mode="w", encoding="utf-8") as fileObj:
            fileObj.write(self.writeString(data))

    def writeString(self, data: T_YamlConfig | T_YamlObject) -> str:
        """Format a dict of sections, or a flat dict, as YAML."""
        return yaml.dump(data, default_flow_style=False, sort_keys=False, allow_unicode=True)

    def getStr(self, section: Optional[str], option: str, default: str) -> str:
        """Read string value."""
        return checkString(self._value(section, option), default)

    def getInt(self, section: Optional[str], option: str, default: int) -> int:
        """Read integer value."""
        return checkInt(self._value(section, option), default)

    def getFloat(self, section: Optional[str], option: str, default: float) -> float:
        """Read float value."""
        return checkFloat(self._value(section, option), default)

    def getBool(self, section: Optional[str], option: str, default: bool) -> bool:
        """Read boolean value."""
        return checkBool(self._value(section, option), default)

    def getPath(self, section: Optional[str], option: str, default: Path) -> Path:
        """Read a Path value."""
        return checkPath(self._value(section, option), default)

    def getStrList(self, section: Optional[str], option: str, default: list[str]) -> list[str]:
        """Read string list, keeping the length of the default."""
        result = default.copy() if isinstance(default, list) else []
        data = self._value(section, option)
        if isinstance(data, list):
            for i in range(min(len(data), len(result))):
                result[i] = str(data[i])
        return result

    def getIntList(self, section: Optional[str], option: str, default: list[int]) -> list[int]:
        """Read integer list, keeping the length of the default."""
        result = default.copy() if isinstance(default, list) else []
        data = self._value(section, option)
        if isinstance(data, list):
            for i in range(min(len(data), len(result))):
                result[i] = int(data[i])
        return result

    def getEnum(self, section: Optional[str], option: str, default: _T_Enum) -> _T_Enum:
        """Read enum value."""
        data = self._value(section, option)
        if isinstance(data, str):
            try:
                return default.__class__[data]
            except KeyError:
                return default
        return default

    def _value(self, section: Optional[str], option: str) -> T_YamlValue | T_YamlObject | None:
        """Get a value from the parsed data."""
        if self._flat:
            return self._root.get(option)
        if section is None:
            return self._data.get(option)
        return self._data.get(section, {}).get(option)

    def _filterRoot(self, data: dict) -> dict:
        """Filter the root level of a flat config."""
        result = {}
        for key, value in data.items():
            if not isinstance(key, str):
                continue
            if isinstance(value, (str, int, float, bool, Path)):
                result[key] = value
            elif isinstance(value, list):
                if all(isinstance(v, (str, int, float)) for v in value):
                    result[key] = value
        return result

    def _filterSection(self, section: str, values: dict) -> dict:
        """Filter a section of a nested config."""
        result = {}
        for key, value in values.items():
            if not isinstance(key, str):
                continue
            if isinstance(value, (str, int, float, bool, Path)):
                result[key] = value
            elif isinstance(value, list):
                if all(isinstance(v, (str, int, float)) for v in value):
                    result[key] = value
        return result
