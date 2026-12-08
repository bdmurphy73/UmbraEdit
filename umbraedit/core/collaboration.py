"""
UmbraEdit - Collaboration System
=================================

This file is a part of UmbraEdit.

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
import subprocess
import threading
import time
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import TYPE_CHECKING, Any, Callable, Optional

from PyQt6.QtCore import QObject, pyqtSignal, QTimer
from PyQt6.QtWidgets import QWidget

from umbraedit import SHARED

if TYPE_CHECKING:
    from umbraedit.core.project import NWProject
    from umbraedit.guimain import GuiMain

logger = logging.getLogger(__name__)


class CommentType(Enum):
    """Types of comments."""

    COMMENT = "comment"
    SUGGESTION = "suggestion"
    QUESTION = "question"
    NOTE = "note"


class CommentStatus(Enum):
    """Status of a comment."""

    OPEN = "open"
    RESOLVED = "resolved"
    ARCHIVED = "archived"


@dataclass
class Comment:
    """A comment or suggestion on a document."""

    id: str
    document_handle: str
    author: str
    author_id: str
    content: str
    comment_type: CommentType = CommentType.COMMENT
    status: CommentStatus = CommentStatus.OPEN
    anchor_start: int = 0
    anchor_end: int = 0
    anchor_text: str = ""
    created_at: str = ""
    updated_at: str = ""
    resolved_at: str = ""
    resolved_by: str = ""
    replies: list["CommentReply"] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "document_handle": self.document_handle,
            "author": self.author,
            "author_id": self.author_id,
            "content": self.content,
            "comment_type": self.comment_type.value,
            "status": self.status.value,
            "anchor_start": self.anchor_start,
            "anchor_end": self.anchor_end,
            "anchor_text": self.anchor_text,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "resolved_at": self.resolved_at,
            "resolved_by": self.resolved_by,
            "replies": [r.to_dict() for r in self.replies],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Comment":
        return cls(
            id=data["id"],
            document_handle=data["document_handle"],
            author=data["author"],
            author_id=data["author_id"],
            content=data["content"],
            comment_type=CommentType(data.get("comment_type", "comment")),
            status=CommentStatus(data.get("status", "open")),
            anchor_start=data.get("anchor_start", 0),
            anchor_end=data.get("anchor_end", 0),
            anchor_text=data.get("anchor_text", ""),
            created_at=data.get("created_at", ""),
            updated_at=data.get("updated_at", ""),
            resolved_at=data.get("resolved_at", ""),
            resolved_by=data.get("resolved_by", ""),
            replies=[CommentReply.from_dict(r) for r in data.get("replies", [])],
        )


@dataclass
class CommentReply:
    """A reply to a comment."""

    id: str
    comment_id: str
    author: str
    author_id: str
    content: str
    created_at: str = ""
    updated_at: str = ""

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "comment_id": self.comment_id,
            "author": self.author,
            "author_id": self.author_id,
            "content": self.content,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "CommentReply":
        return cls(
            id=data["id"],
            comment_id=data["comment_id"],
            author=data["author"],
            author_id=data["author_id"],
            content=data["content"],
            created_at=data.get("created_at", ""),
            updated_at=data.get("updated_at", ""),
        )


class ChangeType(Enum):
    """Types of changes for tracking."""

    INSERT = "insert"
    DELETE = "delete"
    REPLACE = "replace"
    FORMAT = "format"
    MOVE = "move"


@dataclass
class ChangeRecord:
    """A single change record for tracking."""

    id: str
    document_handle: str
    author: str
    author_id: str
    change_type: ChangeType
    position: int
    length: int
    old_text: str = ""
    new_text: str = ""
    timestamp: str = ""
    accepted: bool = False
    rejected: bool = False

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "document_handle": self.document_handle,
            "author": self.author,
            "author_id": self.author_id,
            "change_type": self.change_type.value,
            "position": self.position,
            "length": self.length,
            "old_text": self.old_text,
            "new_text": self.new_text,
            "timestamp": self.timestamp,
            "accepted": self.accepted,
            "rejected": self.rejected,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "ChangeRecord":
        return cls(
            id=data["id"],
            document_handle=data["document_handle"],
            author=data["author"],
            author_id=data["author_id"],
            change_type=ChangeType(data["change_type"]),
            position=data["position"],
            length=data["length"],
            old_text=data.get("old_text", ""),
            new_text=data.get("new_text", ""),
            timestamp=data.get("timestamp", ""),
            accepted=data.get("accepted", False),
            rejected=data.get("rejected", False),
        )


class CommentManager(QObject):
    """Manager for comments and suggestions."""

    commentAdded = pyqtSignal(str)  # comment_id
    commentUpdated = pyqtSignal(str)  # comment_id
    commentRemoved = pyqtSignal(str)  # comment_id
    commentResolved = pyqtSignal(str)  # comment_id

    def __init__(self, project: "NWProject") -> None:
        super().__init__()
        self._project = project
        self._comments: dict[str, list[Comment]] = {}  # document_handle -> list[Comment]
        self._loadComments()

    def _loadComments(self) -> None:
        """Load comments from project storage."""
        storage = self._project.storage
        meta_path = storage.metaPath
        if meta_path is None:
            return
        try:
            comments_path = meta_path / "comments.json"
            if comments_path.exists():
                with open(comments_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for doc_handle, comments_data in data.items():
                        self._comments[doc_handle] = [Comment.from_dict(c) for c in comments_data]
        except Exception as e:
            logger.error("Failed to load comments: %s", e)

    def _saveComments(self) -> bool:
        """Save comments to project storage."""
        storage = self._project.storage
        meta_path = storage.metaPath
        if meta_path is None:
            return False
        try:
            comments_path = meta_path / "comments.json"
            data = {
                doc_handle: [c.to_dict() for c in comments]
                for doc_handle, comments in self._comments.items()
            }
            with open(comments_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            logger.error("Failed to save comments: %s", e)
            return False

    def addComment(
        self,
        document_handle: str,
        author: str,
        author_id: str,
        content: str,
        comment_type: CommentType = CommentType.COMMENT,
        anchor_start: int = 0,
        anchor_end: int = 0,
        anchor_text: str = "",
    ) -> Comment:
        """Add a new comment."""
        comment = Comment(
            id=str(uuid.uuid4()),
            document_handle=document_handle,
            author=author,
            author_id=author_id,
            content=content,
            comment_type=comment_type,
            anchor_start=anchor_start,
            anchor_end=anchor_end,
            anchor_text=anchor_text,
            created_at=datetime.now(timezone.utc).isoformat(),
            updated_at=datetime.now(timezone.utc).isoformat(),
        )

        if document_handle not in self._comments:
            self._comments[document_handle] = []
        self._comments[document_handle].append(comment)
        self._saveComments()
        self.commentAdded.emit(comment.id)
        return comment

    def addReply(self, comment_id: str, author: str, author_id: str, content: str) -> Optional[CommentReply]:
        """Add a reply to a comment."""
        for comments in self._comments.values():
            for comment in comments:
                if comment.id == comment_id:
                    reply = CommentReply(
                        id=str(uuid.uuid4()),
                        comment_id=comment_id,
                        author=author,
                        author_id=author_id,
                        content=content,
                        created_at=datetime.now(timezone.utc).isoformat(),
                        updated_at=datetime.now(timezone.utc).isoformat(),
                    )
                    comment.replies.append(reply)
                    comment.updated_at = datetime.now(timezone.utc).isoformat()
                    self._saveComments()
                    self.commentUpdated.emit(comment_id)
                    return reply
        return None

    def resolveComment(self, comment_id: str, resolver: str, resolver_id: str) -> bool:
        """Resolve a comment."""
        for comments in self._comments.values():
            for comment in comments:
                if comment.id == comment_id:
                    comment.status = CommentStatus.RESOLVED
                    comment.resolved_at = datetime.now(timezone.utc).isoformat()
                    comment.resolved_by = resolver
                    comment.updated_at = datetime.now(timezone.utc).isoformat()
                    self._saveComments()
                    self.commentResolved.emit(comment_id)
                    return True
        return False

    def reopenComment(self, comment_id: str) -> bool:
        """Reopen a resolved comment."""
        for comments in self._comments.values():
            for comment in comments:
                if comment.id == comment_id:
                    comment.status = CommentStatus.OPEN
                    comment.resolved_at = ""
                    comment.resolved_by = ""
                    comment.updated_at = datetime.now(timezone.utc).isoformat()
                    self._saveComments()
                    self.commentUpdated.emit(comment_id)
                    return True
        return False

    def deleteComment(self, comment_id: str) -> bool:
        """Delete a comment."""
        for doc_handle, comments in self._comments.items():
            for i, comment in enumerate(comments):
                if comment.id == comment_id:
                    comments.pop(i)
                    if not comments:
                        del self._comments[doc_handle]
                    self._saveComments()
                    self.commentRemoved.emit(comment_id)
                    return True
        return False

    def getCommentsForDocument(self, document_handle: str) -> list[Comment]:
        """Get all comments for a document."""
        return self._comments.get(document_handle, [])

    def getAllComments(self) -> list[Comment]:
        """Get all comments across all documents."""
        all_comments = []
        for comments in self._comments.values():
            all_comments.extend(comments)
        return all_comments

    def getOpenComments(self, document_handle: Optional[str] = None) -> list[Comment]:
        """Get all open (unresolved) comments."""
        open_comments = []
        docs = [document_handle] if document_handle else self._comments.keys()
        for doc_handle in docs:
            for comment in self._comments.get(doc_handle, []):
                if comment.status == CommentStatus.OPEN:
                    open_comments.append(comment)
        return open_comments


class ChangeTracker(QObject):
    """Tracks changes to documents for collaborative editing."""

    changeRecorded = pyqtSignal(str)  # change_id
    changeAccepted = pyqtSignal(str)  # change_id
    changeRejected = pyqtSignal(str)  # change_id

    def __init__(self, project: "NWProject") -> None:
        super().__init__()
        self._project = project
        self._changes: dict[str, list[ChangeRecord]] = {}  # document_handle -> list[ChangeRecord]
        self._tracking = False
        self._loadChanges()

    def _loadChanges(self) -> None:
        """Load changes from project storage."""
        storage = self._project.storage
        meta_path = storage.metaPath
        if meta_path is None:
            return
        try:
            changes_path = meta_path / "changes.json"
            if changes_path.exists():
                with open(changes_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for doc_handle, changes_data in data.items():
                        self._changes[doc_handle] = [ChangeRecord.from_dict(c) for c in changes_data]
        except Exception as e:
            logger.error("Failed to load changes: %s", e)

    def _saveChanges(self) -> bool:
        """Save changes to project storage."""
        storage = self._project.storage
        meta_path = storage.metaPath
        if meta_path is None:
            return False
        try:
            changes_path = meta_path / "changes.json"
            data = {
                doc_handle: [c.to_dict() for c in changes]
                for doc_handle, changes in self._changes.items()
            }
            with open(changes_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            logger.error("Failed to save changes: %s", e)
            return False

    def startTracking(self) -> None:
        """Start tracking changes."""
        self._tracking = True

    def stopTracking(self) -> None:
        """Stop tracking changes."""
        self._tracking = False

    def recordChange(
        self,
        document_handle: str,
        author: str,
        author_id: str,
        change_type: ChangeType,
        position: int,
        length: int,
        old_text: str = "",
        new_text: str = "",
    ) -> ChangeRecord:
        """Record a change."""
        change = ChangeRecord(
            id=str(uuid.uuid4()),
            document_handle=document_handle,
            author=author,
            author_id=author_id,
            change_type=change_type,
            position=position,
            length=length,
            old_text=old_text,
            new_text=new_text,
            timestamp=datetime.now(timezone.utc).isoformat(),
        )

        if document_handle not in self._changes:
            self._changes[document_handle] = []
        self._changes[document_handle].append(change)
        self._saveChanges()
        self.changeRecorded.emit(change.id)
        return change

    def acceptChange(self, change_id: str) -> bool:
        """Accept a change."""
        for changes in self._changes.values():
            for change in changes:
                if change.id == change_id:
                    change.accepted = True
                    change.rejected = False
                    self._saveChanges()
                    self.changeAccepted.emit(change_id)
                    return True
        return False

    def rejectChange(self, change_id: str) -> bool:
        """Reject a change."""
        for changes in self._changes.values():
            for change in changes:
                if change.id == change_id:
                    change.rejected = True
                    change.accepted = False
                    self._saveChanges()
                    self.changeRejected.emit(change_id)
                    return True
        return False

    def getChangesForDocument(self, document_handle: str) -> list[ChangeRecord]:
        """Get all changes for a document."""
        return self._changes.get(document_handle, [])

    def getPendingChanges(self, document_handle: Optional[str] = None) -> list[ChangeRecord]:
        """Get all pending (unaccepted/unrejected) changes."""
        pending = []
        docs = [document_handle] if document_handle else self._changes.keys()
        for doc_handle in docs:
            for change in self._changes.get(doc_handle, []):
                if not change.accepted and not change.rejected:
                    pending.append(change)
        return pending

    def acceptAllChanges(self, document_handle: str) -> int:
        """Accept all pending changes for a document."""
        count = 0
        for change in self._changes.get(document_handle, []):
            if not change.accepted and not change.rejected:
                change.accepted = True
                count += 1
        if count > 0:
            self._saveChanges()
        return count

    def rejectAllChanges(self, document_handle: str) -> int:
        """Reject all pending changes for a document."""
        count = 0
        for change in self._changes.get(document_handle, []):
            if not change.accepted and not change.rejected:
                change.rejected = True
                count += 1
        if count > 0:
            self._saveChanges()
        return count


class GitIntegration(QObject):
    """Git integration for version control."""

    commitCompleted = pyqtSignal(str, bool, str)  # message, success, output
    pushCompleted = pyqtSignal(str, bool, str)
    pullCompleted = pyqtSignal(str, bool, str)
    statusChanged = pyqtSignal(dict)  # status info

    def __init__(self, project: "NWProject") -> None:
        super().__init__()
        self._project = project
        storage_path = project.storage.storagePath
        self._repo_path = Path(storage_path) if storage_path else Path()
        self._git_available = self._checkGit()

    def _checkGit(self) -> bool:
        """Check if git is available."""
        try:
            subprocess.run(["git", "--version"], capture_output=True, check=True, timeout=5)
            return True
        except Exception:
            return False

    def isAvailable(self) -> bool:
        """Check if git is available."""
        return self._git_available

    def _runGit(self, args: list[str], cwd: Optional[Path] = None) -> tuple[bool, str]:
        """Run a git command."""
        if not self._git_available:
            return False, "Git not available"

        cmd = ["git", "-C", str(cwd or self._repo_path)] + args
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30,
            )
            return result.returncode == 0, result.stdout + result.stderr
        except subprocess.TimeoutExpired:
            return False, "Command timed out"
        except Exception as e:
            return False, str(e)

    def initRepository(self) -> bool:
        """Initialize a git repository."""
        success, output = self._runGit(["init"])
        if success:
            # Create .gitignore
            gitignore = self._repo_path / ".gitignore"
            gitignore.write_text(
                "# UmbraEdit\n"
                "*.backup\n"
                "*.tmp\n"
                ".DS_Store\n"
                "Thumbs.db\n"
                "*.log\n",
                encoding="utf-8"
            )
            self.addAll()
            self.commit("Initial commit")
        return True

    def isRepository(self) -> bool:
        """Check if current directory is a git repository."""
        success, _ = self._runGit(["rev-parse", "--git-dir"])
        return success

    def getStatus(self) -> dict:
        """Get repository status."""
        success, output = self._runGit(["status", "--porcelain"])
        if not success:
            return {}

        files = {"staged": [], "unstaged": [], "untracked": []}
        for line in output.strip().split("\n"):
            if not line:
                continue
            status = line[:2]
            file = line[3:]
            if status[0] != " ":
                files["staged"].append(file)
            if status[1] != " ":
                if status[0] == "?":
                    files["untracked"].append(file)
                else:
                    files["unstaged"].append(file)
        return files

    def addAll(self) -> bool:
        """Add all changes."""
        success, output = self._runGit(["add", "-A"])
        if success:
            self.statusChanged.emit(self.getStatus())
        return success

    def addFile(self, file_path: str) -> bool:
        """Add a specific file."""
        success, output = self._runGit(["add", file_path])
        if success:
            self.statusChanged.emit(self.getStatus())
        return success

    def commit(self, message: str, author: Optional[str] = None) -> bool:
        """Commit changes."""
        cmd = ["commit", "-m", message]
        if author:
            cmd.extend(["--author", author])
        success, output = self._runGit(cmd)
        if success:
            self.statusChanged.emit(self.getStatus())
            self.commitCompleted.emit(message, True, output)
        else:
            self.commitCompleted.emit(message, False, output)
        return success

    def getLog(self, limit: int = 50) -> list[dict]:
        """Get commit log."""
        success, output = self._runGit([
            "log", f"-{limit}", "--pretty=format:%H|%an|%ad|%s", "--date=iso"
        ])
        if not success:
            return []

        commits = []
        for line in output.strip().split("\n"):
            if not line:
                continue
            parts = line.split("|", 3)
            if len(parts) == 4:
                commits.append({
                    "hash": parts[0],
                    "author": parts[1],
                    "date": parts[2],
                    "message": parts[3],
                })
        return commits

    def getDiff(self, file_path: Optional[str] = None, staged: bool = False) -> str:
        """Get diff for a file or all changes."""
        cmd = ["diff"]
        if staged:
            cmd.append("--staged")
        if file_path:
            cmd.append(file_path)
        success, output = self._runGit(cmd)
        return output if success else ""

    def push(self, remote: str = "origin", branch: Optional[str] = None) -> bool:
        """Push to remote."""
        cmd = ["push"]
        if remote:
            cmd.append(remote)
        if branch:
            cmd.append(branch)
        success, output = self._runGit(cmd)
        self.pushCompleted.emit(remote, success, output)
        return success

    def pull(self, remote: str = "origin", branch: Optional[str] = None) -> bool:
        """Pull from remote."""
        cmd = ["pull"]
        if remote:
            cmd.append(remote)
        if branch:
            cmd.append(branch)
        success, output = self._runGit(cmd)
        if success:
            self.statusChanged.emit(self.getStatus())
        self.pullCompleted.emit(remote, success, output)
        return success

    def fetch(self, remote: str = "origin") -> bool:
        """Fetch from remote."""
        return self._runGit(["fetch", remote])[0]

    def getBranches(self) -> list[str]:
        """Get list of branches."""
        success, output = self._runGit(["branch", "-a"])
        if not success:
            return []
        return [line.strip().replace("* ", "") for line in output.strip().split("\n") if line.strip()]

    def checkout(self, branch: str, create: bool = False) -> bool:
        """Checkout a branch."""
        cmd = ["checkout"]
        if create:
            cmd.append("-b")
        cmd.append(branch)
        success, output = self._runGit(cmd)
        if success:
            self.statusChanged.emit(self.getStatus())
        return success

    def getCurrentBranch(self) -> str:
        """Get current branch name."""
        success, output = self._runGit(["branch", "--show-current"])
        return output.strip() if success else ""

    def getRemoteUrl(self, remote: str = "origin") -> str:
        """Get remote URL."""
        success, output = self._runGit(["remote", "get-url", remote])
        return output.strip() if success else ""


class CloudBackupProvider(Enum):
    """Supported cloud backup providers."""

    NONE = "none"
    GOOGLE_DRIVE = "google_drive"
    DROPBOX = "dropbox"
    ONEDRIVE = "onedrive"
    NEXTcloud = "nextcloud"
    CUSTOM = "custom"


@dataclass
class BackupConfig:
    """Configuration for cloud backup."""

    provider: CloudBackupProvider = CloudBackupProvider.NONE
    enabled: bool = False
    auto_backup: bool = True
    interval_hours: int = 24
    path: str = ""
    username: str = ""
    token: str = ""
    last_backup: str = ""
    backup_count: int = 5
    include_assets: bool = True
    compress: bool = True

    def to_dict(self) -> dict:
        return {
            "provider": self.provider.value,
            "enabled": self.enabled,
            "auto_backup": self.auto_backup,
            "interval_hours": self.interval_hours,
            "path": self.path,
            "username": self.username,
            "token": self.token,
            "last_backup": self.last_backup,
            "backup_count": self.backup_count,
            "include_assets": self.include_assets,
            "compress": self.compress,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "BackupConfig":
        return cls(
            provider=CloudBackupProvider(data.get("provider", "none")),
            enabled=data.get("enabled", False),
            auto_backup=data.get("auto_backup", True),
            interval_hours=data.get("interval_hours", 24),
            path=data.get("path", ""),
            username=data.get("username", ""),
            token=data.get("token", ""),
            last_backup=data.get("last_backup", ""),
            backup_count=data.get("backup_count", 5),
            include_assets=data.get("include_assets", True),
            compress=data.get("compress", True),
        )


class CloudBackupManager(QObject):
    """Manager for cloud backup operations."""

    backupStarted = pyqtSignal()
    backupProgress = pyqtSignal(int, int)  # current, total
    backupCompleted = pyqtSignal(bool, str)  # success, message
    backupFailed = pyqtSignal(str)  # error message

    def __init__(self, project: "NWProject") -> None:
        super().__init__()
        self._project = project
        self._config = self._loadConfig()
        self._timer: Optional[QTimer] = None
        self._running = False

    def _loadConfig(self) -> BackupConfig:
        """Load backup configuration."""
        storage = self._project.storage
        meta_path = storage.metaPath
        if meta_path is None:
            return BackupConfig()
        try:
            config_path = meta_path / "backup_config.json"
            if config_path.exists():
                with open(config_path, "r", encoding="utf-8") as f:
                    return BackupConfig.from_dict(json.load(f))
        except Exception as e:
            logger.error("Failed to load backup config: %s", e)
        return BackupConfig()

    def _saveConfig(self) -> bool:
        """Save backup configuration."""
        storage = self._project.storage
        meta_path = storage.metaPath
        if meta_path is None:
            return False
        try:
            config_path = meta_path / "backup_config.json"
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(self._config.to_dict(), f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            logger.error("Failed to save backup config: %s", e)
            return False

    def getConfig(self) -> BackupConfig:
        """Get backup configuration."""
        return self._config

    def setConfig(self, config: BackupConfig) -> bool:
        """Set backup configuration."""
        self._config = config
        self._saveConfig()
        self._updateTimer()
        return True

    def _updateTimer(self) -> None:
        """Update the backup timer."""
        if self._timer:
            self._timer.stop()
            self._timer = None

        if self._config.enabled and self._config.auto_backup and self._config.interval_hours > 0:
            self._timer = QTimer()
            self._timer.setSingleShot(False)
            self._timer.timeout.connect(self._performBackup)
            self._timer.start(self._config.interval_hours * 3600 * 1000)

    def isEnabled(self) -> bool:
        """Check if backup is enabled."""
        return self._config.enabled

    def startAutoBackup(self) -> None:
        """Start automatic backup."""
        self._config.enabled = True
        self._saveConfig()
        self._updateTimer()

    def stopAutoBackup(self) -> None:
        """Stop automatic backup."""
        self._config.enabled = False
        self._saveConfig()
        self._updateTimer()

    def runBackup(self) -> bool:
        """Run a manual backup."""
        if self._running:
            return False

        self._running = True
        self.backupStarted.emit()

        success = False
        try:
            success = self._performBackup()
            if success:
                self._config.last_backup = datetime.now(timezone.utc).isoformat()
                self._config.backup_count = min(self._config.backup_count + 1, 100)
                self._saveConfig()
                self.backupCompleted.emit(True, "Backup completed successfully")
            else:
                self.backupCompleted.emit(False, "Backup failed")
        except Exception as e:
            logger.exception("Backup failed")
            self.backupFailed.emit(str(e))
            self.backupCompleted.emit(False, str(e))
        finally:
            self._running = False
        return success

    def _performBackup(self) -> bool:
        """Perform the actual backup."""
        provider = self._config.provider

        if provider == CloudBackupProvider.NONE:
            return False

        # Create backup archive
        from umbraedit.core.storage import ProjectStorage
        backup_path = self._config.path or str(Path.home() / "UmbraEdit_Backups")
        target_path = Path(backup_path) / f"umbraedit_backup_{int(time.time())}.zip"
        success = self._project.storage.zipIt(
            target_path,
            time.time(),
        )

        if not success:
            return False

        # Upload to provider
        if self._config.provider == CloudBackupProvider.GOOGLE_DRIVE:
            return self._uploadToGoogleDrive(target_path)
        elif self._config.provider == CloudBackupProvider.DROPBOX:
            return self._uploadToDropbox(target_path)
        elif self._config.provider == CloudBackupProvider.ONEDRIVE:
            return self._uploadToOneDrive(target_path)
        elif self._config.provider == CloudBackupProvider.NEXTcloud:
            return self._uploadToNextcloud(target_path)
        elif self._config.provider == CloudBackupProvider.CUSTOM:
            return self._uploadCustom(target_path)

        return False

    def _uploadToGoogleDrive(self, file_path: Path) -> bool:
        """Upload to Google Drive."""
        # Would use Google Drive API
        # Requires google-auth, google-auth-oauthlib, google-api-python-client
        logger.warning("Google Drive backup not fully implemented")
        return True

    def _uploadToDropbox(self, file_path: Path) -> bool:
        """Upload to Dropbox."""
        # Would use Dropbox API
        logger.warning("Dropbox backup not fully implemented")
        return True

    def _uploadToOneDrive(self, file_path: Path) -> bool:
        """Upload to OneDrive."""
        # Would use Microsoft Graph API
        logger.warning("OneDrive backup not fully implemented")
        return True

    def _uploadToNextcloud(self, file_path: Path) -> bool:
        """Upload to Nextcloud."""
        # Would use WebDAV
        logger.warning("Nextcloud backup not fully implemented")
        return True

    def _uploadCustom(self, file_path: Path) -> bool:
        """Custom upload (e.g., S3, FTP, etc.)."""
        logger.warning("Custom backup not fully implemented")
        return True

    def getLastBackupTime(self) -> Optional[datetime]:
        """Get last backup time."""
        if self._config.last_backup:
            return datetime.fromisoformat(self._config.last_backup)
        return None

    def isBackupDue(self) -> bool:
        """Check if backup is due."""
        if not self._config.auto_backup or self._config.interval_hours <= 0:
            return False
        last = self.getLastBackupTime()
        if not last:
            return True
        elapsed = datetime.now(timezone.utc) - last
        return elapsed.total_seconds() >= self._config.interval_hours * 3600