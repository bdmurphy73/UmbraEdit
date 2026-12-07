"""
UmbraEdit - Document Snapshot Manager
======================================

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

import contextlib
import json
import logging
import os
import shutil
import time

from dataclasses import asdict, dataclass
from datetime import datetime
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from pathlib import Path

    from umbraedit.core.project import NWProject

logger = logging.getLogger(__name__)

SNAPSHOT_DIR_NAME = ".umbraedit-snapshots"
SNAPSHOT_META_FILE = "snapshots.json"
MAX_META_AGE_DAYS = 30


def _get_config() -> "Config":
    """Lazy config getter to avoid circular imports."""
    from umbraedit import CONFIG
    from umbraedit.config import Config

    # Use the global CONFIG if available, otherwise create a minimal one
    try:
        return CONFIG
    except RuntimeError:
        return Config()


@dataclass
class SnapshotInfo:
    """Information about a document snapshot."""

    timestamp: str
    hash: str
    size: int
    label: str = ""
    auto: bool = True

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "SnapshotInfo":
        return cls(**data)


class DocumentSnapshotManager:
    """Manages document snapshots/version history for a project."""

    def __init__(self, project: "NWProject") -> None:
        self._project = project
        self._snapshots_dir: Optional[Path] = None
        self._meta_cache: dict[str, dict] = {}
        self._meta_dirty: set[str] = set()

    @property
    def is_enabled(self) -> bool:
        """Check if snapshots are enabled in configuration."""
        return _get_config().snapshotEnabled

    def _get_snapshots_dir(self) -> Path:
        """Get the snapshots directory, creating it if needed."""
        if self._snapshots_dir is None:
            if not self._project.storage.runtimePath:
                raise RuntimeError("Project runtime path not available")
            self._snapshots_dir = self._project.storage.runtimePath / SNAPSHOT_DIR_NAME
            self._snapshots_dir.mkdir(parents=True, exist_ok=True)
        return self._snapshots_dir

    def _get_meta_path(self, tHandle: str) -> Path:
        """Get the path to the metadata file for a document."""
        return self._get_snapshots_dir() / f"{tHandle}.json"

    def _load_meta(self, tHandle: str) -> dict:
        """Load snapshot metadata for a document."""
        if tHandle in self._meta_cache:
            return self._meta_cache[tHandle]

        meta_path = self._get_meta_path(tHandle)
        if meta_path.exists():
            try:
                with open(meta_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self._meta_cache[tHandle] = data
                return data
            except (json.JSONDecodeError, OSError) as exc:
                logger.warning("Failed to load snapshot metadata for %s: %s", tHandle, exc)
        return {"snapshots": []}

    def _save_meta(self, tHandle: str) -> None:
        """Save snapshot metadata for a document."""
        if tHandle in self._meta_dirty:
            meta_path = self._get_meta_path(tHandle)
            try:
                with open(meta_path, "w", encoding="utf-8") as f:
                    json.dump(self._meta_cache[tHandle], f, indent=2)
                self._meta_dirty.discard(tHandle)
            except OSError as exc:
                logger.error("Failed to save snapshot metadata for %s: %s", tHandle, exc)

    def create_snapshot(self, tHandle: str, label: str = "", auto: bool = True) -> bool:
        """Create a snapshot of the current document state.

        Args:
            tHandle: The document handle.
            label: Optional label for the snapshot.
            auto: Whether this is an automatic snapshot.

        Returns:
            True if snapshot was created, False otherwise.

        """
        if not self.is_enabled:
            return False

        project = self._project
        if not project.storage.isOpen():
            return False

        doc = project.storage.getDocument(tHandle)
        if not doc:
            return False

        # Read current document content
        text = doc.readDocument()
        if text is None:
            return False

        # Compute hash to avoid duplicate snapshots
        import hashlib

        current_hash = hashlib.sha1(doc.text.encode("utf-8")).hexdigest() if doc.text else ""

        # Get existing metadata
        meta = self._load_meta(tHandle)
        snapshots = meta.get("snapshots", [])

        # Check if content has changed since last snapshot
        if snapshots and snapshots[-1].get("hash") == current_hash:
            return False  # No changes, skip snapshot

        # Create snapshot file
        snapshots_dir = self._get_snapshots_dir() / tHandle
        snapshots_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().isoformat()
        timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        snapshot_file = snapshots_dir / f"{timestamp_str}.md"

        try:
            # Get current document text
            text = doc.readDocument()
            if text is None:
                text = ""

            # Write snapshot file
            snapshot_file.write_text(doc.text, encoding="utf-8")

            # Get file size
            size = snapshot_file.stat().st_size

            # Create snapshot info
            snapshot_info = SnapshotInfo(
                timestamp=datetime.now().isoformat(),
                hash=current_hash,
                size=snapshot_file.stat().st_size,
                label=label,
                auto=auto,
            )

            # Add to metadata
            snapshots.append(snapshot_info.to_dict())

            # Enforce max snapshots per document
            max_snapshots = _get_config().snapshotMaxPerDoc
            if len(snapshots) > max_snapshots:
                # Remove oldest snapshots
                removed = snapshots[:-max_snapshots]
                for old_snap in removed:
                    old_file = (
                        self._get_snapshots_dir()
                        / tHandle
                        / f"{old_snap['timestamp'][:19].replace(':', '').replace('-', '')}.md"
                    )
                    if old_file.exists():
                        with contextlib.suppress(OSError):
                            old_file.unlink()
                snapshots = snapshots[-max_snapshots:]

            # Update metadata
            meta["snapshots"] = snapshots
            self._meta_cache[tHandle] = meta
            self._meta_dirty.add(doc._handle)

            # Save metadata
            self._save_meta(tHandle)

            logger.debug("Created snapshot for document %s", tHandle)
            return True

        except Exception as exc:
            logger.error("Failed to create snapshot for %s: %s", tHandle, exc)
            return False

    def get_snapshots(self, tHandle: str) -> list[dict]:
        """Get list of snapshots for a document.

        Returns:
            List of snapshot info dicts, newest first.

        """
        meta = self._load_meta(doc._handle if hasattr(doc, "_handle") else tHandle)
        snapshots = meta.get("snapshots", [])
        # Return newest first
        return sorted(snapshots, key=lambda s: s.get("timestamp", ""), reverse=True)

    def get_snapshot_content(self, tHandle: str, timestamp: str) -> Optional[str]:
        """Get the content of a specific snapshot.

        Args:
            tHandle: Document handle.
            timestamp: Snapshot timestamp (ISO format).

        Returns:
            Snapshot content as string, or None if not found.

        """
        snapshots_dir = self._get_snapshots_dir() / tHandle
        # Find the snapshot file
        for snap_file in snapshots_dir.glob("*.md"):
            # Match timestamp in filename
            if timestamp.replace(":", "").replace("-", "")[:19] in snap_file.name:
                try:
                    return snap_file.read_text(encoding="utf-8")
                except OSError:
                    pass
        return None

    def restore_snapshot(self, tHandle: str, timestamp: str) -> bool:
        """Restore a document to a specific snapshot.

        Args:
            tHandle: Document handle.
            timestamp: Snapshot timestamp (ISO format).

        Returns:
            True if restored successfully, False otherwise.

        """
        project = self._project
        if not project.storage.isOpen():
            return False

        doc = project.storage.getDocument(tHandle)
        if not doc:
            return False

        content = self.get_snapshot_content(tHandle, timestamp)
        if content is None:
            return False

        # Write the snapshot content to the document
        try:
            doc.writeDocument(content)
            logger.info("Restored document %s to snapshot %s", tHandle, timestamp)
            return True
        except Exception as exc:
            logger.error("Failed to restore snapshot for %s: %s", tHandle, exc)
            return False

    def cleanup_old_snapshots(self) -> int:
        """Remove snapshots older than retention period.

        Returns:
            Number of snapshots removed.

        """
        if not self.is_enabled:
            return 0

        retention_days = _get_config().snapshotRetentionDays
        cutoff = time.time() - (retention_days * 86400)
        removed = 0

        snapshots_dir = self._get_snapshots_dir()
        for doc_dir in snapshots_dir.iterdir():
            if not doc_dir.is_dir():
                continue

            meta = self._load_meta(doc_dir.name)
            snapshots = meta.get("snapshots", [])
            new_snapshots = []
            removed_snapshots = []

            for snap in meta.get("snapshots", []):
                try:
                    snap_time = datetime.fromisoformat(snap["timestamp"]).timestamp()
                except (ValueError, KeyError):
                    new_snapshots.append(snap)
                    continue

                if snap_time < cutoff:
                    # Remove snapshot file
                    ts_str = snap["timestamp"][:19].replace(":", "").replace("-", "")
                    snap_file = doc_dir / f"{ts_str}.md"
                    if snap_file.exists():
                        snap_file.unlink()
                    removed_snapshots.append(snap)
                    removed += 1
                else:
                    new_snapshots.append(snap)

            if removed_snapshots:
                meta["snapshots"] = new_snapshots
                self._meta_cache[doc_dir.name] = meta
                self._meta_dirty.add(doc_dir.name)
                self._save_meta(doc_dir.name)

        return removed

    def flush(self) -> None:
        """Save all dirty metadata."""
        for tHandle in list(self._meta_dirty):
            self._save_meta(tHandle)

    def get_snapshot_count(self, tHandle: str) -> int:
        """Get the number of snapshots for a document."""
        meta = self._load_meta(tHandle)
        return len(meta.get("snapshots", []))


def create_snapshot_manager(project: "NWProject") -> DocumentSnapshotManager:
    """Create a snapshot manager for a project."""
    return DocumentSnapshotManager(project)
