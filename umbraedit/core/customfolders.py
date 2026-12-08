"""
UmbraEdit - Custom Folder Types
================================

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
import uuid

from dataclasses import dataclass, field
from enum import Enum
from typing import TYPE_CHECKING, Any, Optional

from PyQt6.QtCore import QObject, pyqtSignal

from umbraedit.core.item import ProjectItem
from umbraedit.enum import nwItemClass, nwItemLayout, nwItemType

if TYPE_CHECKING:
    from umbraedit.core.project import NWProject

logger = logging.getLogger(__name__)


class FieldType(Enum):
    """Custom field types for folder schemas."""

    TEXT = "text"
    TEXTAREA = "textarea"
    INTEGER = "integer"
    FLOAT = "float"
    BOOLEAN = "boolean"
    SELECT = "select"
    MULTISELECT = "multiselect"
    DATE = "date"
    DATETIME = "datetime"
    TAG = "tag"
    REFERENCE = "reference"
    COLOR = "color"
    URL = "url"
    EMAIL = "email"


class ViewType(Enum):
    """View types for custom folder display."""

    LIST = "list"
    TABLE = "table"
    GRID = "grid"
    KANBAN = "kanban"
    CALENDAR = "calendar"
    GALLERY = "gallery"


@dataclass
class FieldDefinition:
    """Definition of a custom field."""

    key: str
    label: str
    field_type: FieldType
    required: bool = False
    default: Any = None
    options: list[str] = field(default_factory=list)  # For select/multiselect
    placeholder: str = ""
    help_text: str = ""
    validation: str = ""  # Regex pattern
    show_in_list: bool = True
    show_in_detail: bool = True
    sortable: bool = True
    filterable: bool = True
    width: int = 150  # For table view
    order: int = 0

    def to_dict(self) -> dict:
        return {
            "key": self.key,
            "label": self.label,
            "field_type": self.field_type.value,
            "required": self.required,
            "default": self.default,
            "options": self.options,
            "placeholder": self.placeholder,
            "help_text": self.help_text,
            "validation": self.validation,
            "show_in_list": self.show_in_list,
            "show_in_detail": self.show_in_detail,
            "sortable": self.sortable,
            "filterable": self.filterable,
            "width": self.width,
            "order": self.order,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "FieldDefinition":
        return cls(
            key=data["key"],
            label=data["label"],
            field_type=FieldType(data["field_type"]),
            required=data.get("required", False),
            default=data.get("default"),
            options=data.get("options", []),
            placeholder=data.get("placeholder", ""),
            help_text=data.get("help_text", ""),
            validation=data.get("validation", ""),
            show_in_list=data.get("show_in_list", True),
            show_in_detail=data.get("show_in_detail", True),
            sortable=data.get("sortable", True),
            filterable=data.get("filterable", True),
            width=data.get("width", 150),
            order=data.get("order", 0),
        )


@dataclass
class ViewDefinition:
    """Definition of a custom view for the folder."""

    key: str
    label: str
    view_type: ViewType
    fields: list[str] = field(default_factory=list)  # Field keys to show
    filters: dict[str, Any] = field(default_factory=dict)  # Filter criteria
    sort_field: str = ""
    sort_ascending: bool = True
    group_by: str = ""  # Field to group by
    group_order: list[str] = field(default_factory=list)
    page_size: int = 50
    default: bool = False

    def to_dict(self) -> dict:
        return {
            "key": self.key,
            "label": self.label,
            "view_type": self.view_type.value,
            "fields": self.fields,
            "filters": self.filters,
            "sort_field": self.sort_field,
            "sort_ascending": self.sort_ascending,
            "group_by": self.group_by,
            "group_order": self.group_order,
            "page_size": self.page_size,
            "default": self.default,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "ViewDefinition":
        return cls(
            key=data["key"],
            label=data["label"],
            view_type=ViewType(data["view_type"]),
            fields=data.get("fields", []),
            filters=data.get("filters", {}),
            sort_field=data.get("sort_field", ""),
            sort_ascending=data.get("sort_ascending", True),
            group_by=data.get("group_by", ""),
            group_order=data.get("group_order", []),
            page_size=data.get("page_size", 50),
            default=data.get("default", False),
        )


@dataclass
class CustomFolderSchema:
    """Schema definition for a custom folder type."""

    id: str
    name: str
    description: str = ""
    icon: str = "folder"
    color: str = "#3498db"
    parent_class: nwItemClass = nwItemClass.CUSTOM
    fields: list[FieldDefinition] = field(default_factory=list)
    views: list[ViewDefinition] = field(default_factory=list)
    default_view: str = ""
    sortable: bool = True
    filterable: bool = True
    searchable: bool = True
    allow_tags: bool = True
    allow_attachments: bool = True
    version: int = 1
    created_at: str = ""
    updated_at: str = ""

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "icon": self.icon,
            "color": self.color,
            "parent_class": self.parent_class.name,
            "fields": [f.to_dict() for f in self.fields],
            "views": [v.to_dict() for v in self.views],
            "default_view": self.default_view,
            "sortable": self.sortable,
            "filterable": self.filterable,
            "searchable": self.searchable,
            "allow_tags": self.allow_tags,
            "allow_attachments": self.allow_attachments,
            "version": self.version,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "CustomFolderSchema":
        return cls(
            id=data["id"],
            name=data["name"],
            description=data.get("description", ""),
            icon=data.get("icon", "folder"),
            color=data.get("color", "#3498db"),
            parent_class=nwItemClass[data.get("parent_class", "CUSTOM")],
            fields=[FieldDefinition.from_dict(f) for f in data.get("fields", [])],
            views=[ViewDefinition.from_dict(v) for v in data.get("views", [])],
            default_view=data.get("default_view", ""),
            sortable=data.get("sortable", True),
            filterable=data.get("filterable", True),
            searchable=data.get("searchable", True),
            allow_tags=data.get("allow_tags", True),
            allow_attachments=data.get("allow_attachments", True),
            version=data.get("version", 1),
            created_at=data.get("created_at", ""),
            updated_at=data.get("updated_at", ""),
        )

    def get_field(self, key: str) -> Optional[FieldDefinition]:
        """Get a field definition by key."""
        for definition in self.fields:
            if definition.key == key:
                return definition
        return None

    def get_view(self, key: str) -> Optional[ViewDefinition]:
        """Get a view definition by key."""
        for view in self.views:
            if view.key == key:
                return view
        return None

    def get_default_view(self) -> Optional[ViewDefinition]:
        """Get the default view."""
        if self.default_view:
            return self.get_view(self.default_view)
        return self.views[0] if self.views else None


class CustomFolderManager(QObject):
    """Manager for custom folder types."""

    schemaChanged = pyqtSignal(str)  # schema_id
    schemaAdded = pyqtSignal(str)  # schema_id
    schemaRemoved = pyqtSignal(str)  # schema_id

    def __init__(self, project: "NWProject") -> None:
        super().__init__()
        self._project = project
        self._schemas: dict[str, CustomFolderSchema] = {}
        self._loadSchemas()

    def _loadSchemas(self) -> None:
        """Load schemas from project storage."""
        storage = self._project.storage
        meta_path = storage.metaPath
        if meta_path is None:
            return
        try:
            schemas_path = meta_path / "custom_folders.json"
            if schemas_path.exists():
                with open(schemas_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for schema_data in data.get("schemas", []):
                        schema = CustomFolderSchema.from_dict(schema_data)
                        self._schemas[schema.id] = schema
        except Exception as e:
            logger.error("Failed to load custom folder schemas: %s", e)

    def _saveSchemas(self) -> bool:
        """Save schemas to project storage."""
        storage = self._project.storage
        meta_path = storage.metaPath
        if meta_path is None:
            return False
        try:
            schemas_path = meta_path / "custom_folders.json"
            data = {
                "version": 1,
                "schemas": [schema.to_dict() for schema in self._schemas.values()],
            }
            with open(schemas_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            logger.error("Failed to save custom folder schemas: %s", e)
            return False

    def getSchema(self, schema_id: str) -> Optional[CustomFolderSchema]:
        """Get a schema by ID."""
        return self._schemas.get(schema_id)

    def getAllSchemas(self) -> list[CustomFolderSchema]:
        """Get all schemas."""
        return list(self._schemas.values())

    def getSchemasForClass(self, item_class: nwItemClass) -> list[CustomFolderSchema]:
        """Get all schemas for a parent class."""
        return [s for s in self._schemas.values() if s.parent_class == item_class]

    def createSchema(self, schema: CustomFolderSchema) -> bool:
        """Create a new schema."""
        if schema.id in self._schemas:
            return False
        self._schemas[schema.id] = schema
        if self._saveSchemas():
            self.schemaAdded.emit(schema.id)
            return True
        del self._schemas[schema.id]
        return False

    def updateSchema(self, schema: CustomFolderSchema) -> bool:
        """Update an existing schema."""
        if schema.id not in self._schemas:
            return False
        self._schemas[schema.id] = schema
        if self._saveSchemas():
            self.schemaChanged.emit(schema.id)
            return True
        return False

    def removeSchema(self, schema_id: str) -> bool:
        """Remove a schema."""
        if schema_id not in self._schemas:
            return False
        del self._schemas[schema_id]
        if self._saveSchemas():
            self.schemaRemoved.emit(schema_id)
            return True
        return False

    def createDefaultSchemas(self) -> None:
        """Create some default custom folder schemas."""
        # Example: Research folder
        research_schema = CustomFolderSchema(
            id=str(uuid.uuid4()),
            name="Research",
            description="Store research notes, articles, and sources",
            icon="research",
            color="#2ecc71",
            fields=[
                FieldDefinition(
                    key="topic",
                    label="Topic",
                    field_type=FieldType.TEXT,
                    required=True,
                    show_in_list=True,
                    order=0,
                ),
                FieldDefinition(
                    key="source_type",
                    label="Source Type",
                    field_type=FieldType.SELECT,
                    options=["Book", "Article", "Website", "Video", "Paper", "Interview", "Other"],
                    show_in_list=True,
                    order=1,
                ),
                FieldDefinition(
                    key="url",
                    label="URL",
                    field_type=FieldType.URL,
                    placeholder="https://example.com",
                    show_in_list=True,
                    order=2,
                ),
                FieldDefinition(
                    key="relevance",
                    label="Relevance",
                    field_type=FieldType.SELECT,
                    options=["High", "Medium", "Low"],
                    default="Medium",
                    show_in_list=True,
                    order=3,
                ),
                FieldDefinition(
                    key="date_accessed",
                    label="Date Accessed",
                    field_type=FieldType.DATE,
                    show_in_list=True,
                    order=4,
                ),
                FieldDefinition(
                    key="notes",
                    label="Notes",
                    field_type=FieldType.TEXTAREA,
                    show_in_detail=True,
                    order=5,
                ),
            ],
            views=[
                ViewDefinition(
                    key="list",
                    label="List View",
                    view_type=ViewType.LIST,
                    fields=["topic", "source_type", "relevance", "date_accessed"],
                    default=True,
                ),
                ViewDefinition(
                    key="table",
                    label="Table View",
                    view_type=ViewType.TABLE,
                    fields=["topic", "source_type", "url", "relevance", "date_accessed"],
                ),
                ViewDefinition(
                    key="kanban",
                    label="Kanban by Relevance",
                    view_type=ViewType.KANBAN,
                    fields=["topic", "source_type", "relevance"],
                    group_by="relevance",
                    group_order=["High", "Medium", "Low"],
                ),
            ],
            default_view="list",
        )
        self.createSchema(research_schema)

        # Example: World Building folder
        world_schema = CustomFolderSchema(
            id=str(uuid.uuid4()),
            name="World Building",
            description="Detailed world-building elements",
            icon="globe",
            color="#9b59b6",
            fields=[
                FieldDefinition(
                    key="category",
                    label="Category",
                    field_type=FieldType.SELECT,
                    options=[
                        "Geography",
                        "History",
                        "Culture",
                        "Magic System",
                        "Technology",
                        "Politics",
                        "Religion",
                        "Economy",
                        "Other",
                    ],
                    required=True,
                    show_in_list=True,
                    order=0,
                ),
                FieldDefinition(
                    key="name",
                    label="Name",
                    field_type=FieldType.TEXT,
                    required=True,
                    show_in_list=True,
                    order=1,
                ),
                FieldDefinition(
                    key="description",
                    label="Description",
                    field_type=FieldType.TEXTAREA,
                    show_in_detail=True,
                    order=2,
                ),
                FieldDefinition(
                    key="related_locations",
                    label="Related Locations",
                    field_type=FieldType.MULTISELECT,
                    options=[],  # Will be populated from location items
                    show_in_detail=True,
                    order=3,
                ),
                FieldDefinition(
                    key="related_characters",
                    label="Related Characters",
                    field_type=FieldType.MULTISELECT,
                    options=[],  # Will be populated from character items
                    show_in_detail=True,
                    order=4,
                ),
                FieldDefinition(
                    key="tags",
                    label="Tags",
                    field_type=FieldType.TAG,
                    show_in_list=True,
                    show_in_detail=True,
                    order=5,
                ),
            ],
            views=[
                ViewDefinition(
                    key="grid",
                    label="Grid View",
                    view_type=ViewType.GRID,
                    fields=["category", "name", "tags"],
                    default=True,
                ),
                ViewDefinition(
                    key="table",
                    label="Table View",
                    view_type=ViewType.TABLE,
                    fields=["category", "name", "tags"],
                ),
                ViewDefinition(
                    key="kanban",
                    label="By Category",
                    view_type=ViewType.KANBAN,
                    fields=["name", "tags"],
                    group_by="category",
                ),
            ],
            default_view="grid",
        )
        self.createSchema(world_schema)

        # Example: Plot Threads folder
        plot_schema = CustomFolderSchema(
            id=str(uuid.uuid4()),
            name="Plot Threads",
            description="Track plot threads across chapters and beats",
            icon="timeline",
            color="#e74c3c",
            fields=[
                FieldDefinition(
                    key="thread_name",
                    label="Thread Name",
                    field_type=FieldType.TEXT,
                    required=True,
                    show_in_list=True,
                    order=0,
                ),
                FieldDefinition(
                    key="thread_type",
                    label="Thread Type",
                    field_type=FieldType.SELECT,
                    options=["Main Plot", "Subplot", "Character Arc", "Mystery", "Romance", "Foreshadowing", "Theme"],
                    required=True,
                    show_in_list=True,
                    order=1,
                ),
                FieldDefinition(
                    key="status",
                    label="Status",
                    field_type=FieldType.SELECT,
                    options=["Planned", "In Progress", "Resolved", "Dropped", "On Hold"],
                    default="Planned",
                    show_in_list=True,
                    order=2,
                ),
                FieldDefinition(
                    key="start_beat",
                    label="Start Beat",
                    field_type=FieldType.SELECT,
                    options=[
                        f"{i:02d} {beat}"
                        for i, beat in enumerate(
                            [
                                "Opening Image",
                                "Theme Stated",
                                "Setup",
                                "Catalyst",
                                "Debate",
                                "Break into Two",
                                "B Story",
                                "Fun and Games",
                                "Midpoint",
                                "Bad Guys Close In",
                                "All Is Lost",
                                "Dark Night of the Soul",
                                "Break into Three",
                                "Finale",
                                "Final Image",
                            ],
                            1,
                        )
                    ],
                    show_in_list=True,
                    order=3,
                ),
                FieldDefinition(
                    key="end_beat",
                    label="End Beat",
                    field_type=FieldType.SELECT,
                    options=[
                        f"{i:02d} {beat}"
                        for i, beat in enumerate(
                            [
                                "Opening Image",
                                "Theme Stated",
                                "Setup",
                                "Catalyst",
                                "Debate",
                                "Break into Two",
                                "B Story",
                                "Fun and Games",
                                "Midpoint",
                                "Bad Guys Close In",
                                "All Is Lost",
                                "Dark Night of the Soul",
                                "Break into Three",
                                "Finale",
                                "Final Image",
                            ],
                            1,
                        )
                    ],
                    show_in_list=True,
                    order=4,
                ),
                FieldDefinition(
                    key="involved_characters",
                    label="Involved Characters",
                    field_type=FieldType.MULTISELECT,
                    options=[],  # Populated from characters
                    show_in_detail=True,
                    order=5,
                ),
                FieldDefinition(
                    key="description",
                    label="Description",
                    field_type=FieldType.TEXTAREA,
                    show_in_detail=True,
                    order=6,
                ),
            ],
            views=[
                ViewDefinition(
                    key="kanban",
                    label="Kanban by Status",
                    view_type=ViewType.KANBAN,
                    fields=["thread_name", "thread_type", "start_beat"],
                    group_by="status",
                    group_order=["Planned", "In Progress", "Resolved", "Dropped", "On Hold"],
                    default=True,
                ),
                ViewDefinition(
                    key="timeline",
                    label="Timeline View",
                    view_type=ViewType.CALENDAR,
                    fields=["thread_name", "thread_type", "start_beat", "end_beat"],
                ),
                ViewDefinition(
                    key="table",
                    label="Table View",
                    view_type=ViewType.TABLE,
                    fields=["thread_name", "thread_type", "status", "start_beat", "end_beat"],
                ),
            ],
            default_view="kanban",
        )
        self.createSchema(plot_schema)


class CustomFolderItem(ProjectItem):
    """Project item for a custom folder entry."""

    def __init__(self, project: "NWProject", handle: str, schema: CustomFolderSchema) -> None:
        super().__init__(project, handle)
        self._schema = schema
        self._custom_data: dict[str, Any] = {}
        self._class = nwItemClass.CUSTOM_FOLDER
        self._layout = nwItemLayout.DOCUMENT

    @property
    def schema(self) -> CustomFolderSchema:
        return self._schema

    def getCustomData(self, key: str) -> Any:
        """Get a custom field value."""
        field = self._schema.get_field(key)
        return self._custom_data.get(key, field.default if field else None)

    def setCustomData(self, key: str, value: Any) -> None:
        """Set a custom field value."""
        field = self._schema.get_field(key)
        if field and field.required and not value:
            raise ValueError(f"Required field '{key}' cannot be empty")
        self._custom_data[key] = value

    def getAllCustomData(self) -> dict[str, Any]:
        """Get all custom field values."""
        return self._custom_data.copy()

    def setAllCustomData(self, data: dict[str, Any]) -> None:
        """Set all custom field values at once."""
        for key, value in data.items():
            field = self._schema.get_field(key)
            if field and field.required and not value:
                raise ValueError(f"Required field '{key}' cannot be empty")
        self._custom_data = data.copy()

    def getDisplayFields(self, view: Optional[ViewDefinition] = None) -> list[tuple[str, str, Any]]:
        """Get fields to display for a given view."""
        if view is None:
            view = self._schema.get_default_view()
        if view is None:
            view_fields = [f.key for f in self._schema.fields if f.show_in_list]
        else:
            view_fields = view.fields
        return [(f.key, f.label, self.getCustomData(f.key)) for f in self._schema.fields if f.key in view_fields]


def createCustomFolder(
    project: "NWProject",
    schema: CustomFolderSchema,
    name: str,
    parent_handle: Optional[str] = None,
) -> str:
    """Create a new custom folder item."""
    parent = parent_handle if parent_handle is not None else schema.parent_class.name.lower()
    handle = project.tree.newHandle()
    item = CustomFolderItem(project, handle, schema)
    item.setName(name)
    item.setParent(parent)
    item.setType(nwItemType.FILE)
    if not project.tree.add(item):
        raise RuntimeError("Failed to create custom folder")
    return handle
