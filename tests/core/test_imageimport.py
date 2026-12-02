"""
UmbraEdit - Project Image Import Tests
=======================================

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

import errno
import os
import shutil
import stat
import struct
import subprocess
import zlib

from pathlib import Path
from time import time
from typing import Optional
from zipfile import ZipFile

import PIL.Image
import pytest

from umbraedit import SHARED
from umbraedit.constants import nwFiles
from umbraedit.core import imageimport
from umbraedit.core.imageimport import (
    ImageImportError,
    ImageImportReason,
    importProjectImage,
    listProjectImages,
    readProjectImage,
    readProjectImageByPath,
    removeImportedProjectImage,
    removeProjectImage,
    replaceProjectImage,
    safeImageStem,
    verifyImportedProjectImage,
)
from umbraedit.core.project import NWProject, copyRegularFile
from umbraedit.core.safeio import renameNoReplace, renameNoReplaceBetween, renameNoReplaceIfSameFile
from umbraedit.core.storage import _addFileToZip

from tests.helpers import C, MockRnd, buildTestProject
from tests.mocked import MockGuiMain


def _writeImage(path: Path, imageFormat: str = "PNG", size: tuple[int, int] = (4, 4)) -> None:
    """Write a small valid test image."""
    path.parent.mkdir(parents=True, exist_ok=True)
    PIL.Image.new("RGB", size, (20, 40, 60)).save(path, format=imageFormat)


def _writeCorruptApng(path: Path) -> None:
    """Write an APNG whose second frame has corrupt compressed data."""
    path.parent.mkdir(parents=True, exist_ok=True)
    first = PIL.Image.new("RGBA", (8, 8), (255, 0, 0, 255))
    second = PIL.Image.new("RGBA", (8, 8), (0, 255, 0, 255))
    first.save(path, format="PNG", save_all=True, append_images=[second])

    data = path.read_bytes()
    output = bytearray(data[:8])
    position = 8
    frame = 0
    while position < len(data):
        length = struct.unpack(">I", data[position : position + 4])[0]
        chunkType = data[position + 4 : position + 8]
        payload = data[position + 8 : position + 8 + length]
        if chunkType == b"fcTL":
            frame += 1
        if chunkType == b"fdAT" and frame == 2:
            corrupted = bytearray(payload)
            corrupted[8] ^= 0xFF
            checksum = zlib.crc32(b"fdAT" + bytes(corrupted[4:])) & 0xFFFFFFFF
            output.extend(b"fdAT")
            output.extend(corrupted)
            output.extend(struct.pack(">I", checksum))
        else:
            output.extend(data[position : position + 12 + length])
        position += 12 + length
    path.write_bytes(output)


def _createProjectImageStorage(tmp_path: Path) -> tuple[NWProject, Path]:
    """Create a project with validated storage and return its image folder."""
    project = NWProject()
    projectPath = tmp_path / "project"
    project.storage.createNewProject(projectPath)
    assert project.storage.isOpen()
    return project, projectPath / "assets" / "img"


@pytest.mark.core
def testProjectImages_ListOnlyFlatJpgPngRegularFiles(tmp_path: Path):
    """Test that listing includes only flat JPG and PNG regular files."""
    project, assetDir = _createProjectImageStorage(tmp_path)
    assetDir.mkdir(parents=True)
    (assetDir / "b.jpg").write_bytes(b"jpg")
    (assetDir / "a.png").write_bytes(b"png")
    (assetDir / "ignored.txt").write_bytes(b"not an image")
    (assetDir / "invalid,name.png").write_bytes(b"not representable")
    (assetDir / "directory.jpg").mkdir()
    nestedDir = assetDir / "nested"
    nestedDir.mkdir()
    (nestedDir / "nested.jpg").write_bytes(b"nested")

    images = listProjectImages(project)

    assert [image.relativePath for image in images] == [
        "assets/img/a.png",
        "assets/img/b.jpg",
    ]
    assert [image.path for image in images] == [
        assetDir / "a.png",
        assetDir / "b.jpg",
    ]


@pytest.mark.core
def testProjectImages_MissingImageDirectory(tmp_path: Path):
    """Test that a missing image directory lists empty and cannot be read."""
    project, assetDir = _createProjectImageStorage(tmp_path)

    assert listProjectImages(project) == []
    with pytest.raises(FileNotFoundError) as exc:
        readProjectImageByPath(project, "assets/img/missing.png")
    assert exc.value.errno == errno.ENOENT

    assetDir.parent.mkdir()
    assert listProjectImages(project) == []
    with pytest.raises(FileNotFoundError) as exc:
        readProjectImageByPath(project, "assets/img/missing.png")
    assert exc.value.errno == errno.ENOENT


@pytest.mark.core
@pytest.mark.parametrize(
    "relativePath",
    [
        "../outside.png",
        "assets/img/../../outside.png",
        "assets/img/nested/cover.png",
        "assets/img/cover.gif",
        "assets/img/cover",
        "assets/img/.png",
        "assets/img/cover.png/..",
        "assets/img/cover,name.png",
        "/assets/img/cover.png",
        "assets\\img\\cover.png",
    ],
)
def testProjectImages_ReadByPathRejectsTraversalAndUnsupportedSuffix(
    tmp_path: Path,
    relativePath: str,
):
    """Test that project image paths are strict and project-relative."""
    project, assetDir = _createProjectImageStorage(tmp_path)
    assetDir.mkdir(parents=True)
    _writeImage(assetDir / "cover.png")

    with pytest.raises(ValueError):
        readProjectImageByPath(project, relativePath)


@pytest.mark.core
def testProjectImages_ReadReturnsValidatedBytes(tmp_path: Path):
    """Test that a listed image can be read and fully validated by path."""
    project, assetDir = _createProjectImageStorage(tmp_path)
    assetDir.mkdir(parents=True)
    imagePath = assetDir / "cover.png"
    _writeImage(imagePath)
    imageData = imagePath.read_bytes()
    listed = listProjectImages(project)

    assert len(listed) == 1
    fromListing = readProjectImage(project, listed[0])
    fromPath = readProjectImageByPath(project, "assets/img/cover.png")

    assert fromListing.data == imageData
    assert fromListing.imageFormat == "PNG"
    assert fromListing.path == imagePath
    assert fromListing.relativePath == "assets/img/cover.png"
    assert fromListing.identity == listed[0].identity
    assert fromPath.data == imageData
    assert fromPath.imageFormat == "PNG"


@pytest.mark.core
def testProjectImages_ReadFullyDecodesEveryFrame(tmp_path: Path):
    """Test that reading rejects corruption in a later animation frame."""
    project, assetDir = _createProjectImageStorage(tmp_path)
    assetDir.mkdir(parents=True)
    _writeCorruptApng(assetDir / "animated.png")
    listed = listProjectImages(project)

    assert len(listed) == 1
    with pytest.raises(ImageImportError) as exc:
        readProjectImage(project, listed[0])

    assert exc.value.reason == ImageImportReason.INVALID_IMAGE


@pytest.mark.core
@pytest.mark.parametrize(
    ("fileName", "contentFormat"),
    [
        ("mismatch.jpg", "PNG"),
        ("mismatch.png", "JPEG"),
    ],
)
def testProjectImages_ReadRejectsExtensionContentMismatch(
    tmp_path: Path,
    fileName: str,
    contentFormat: str,
):
    """Test that reading rejects image content that contradicts its suffix."""
    project, assetDir = _createProjectImageStorage(tmp_path)
    assetDir.mkdir(parents=True)
    _writeImage(assetDir / fileName, contentFormat)

    with pytest.raises(ImageImportError) as exc:
        readProjectImageByPath(project, f"assets/img/{fileName}")

    assert exc.value.reason == ImageImportReason.FORMAT_MISMATCH


@pytest.mark.core
def testProjectImages_ReplaceKeepsPathAndUpdatesContent(tmp_path: Path):
    """Test that replacing an image keeps its path and updates its content."""
    project, assetDir = _createProjectImageStorage(tmp_path)
    assetDir.mkdir(parents=True)
    imagePath = assetDir / "cover.png"
    _writeImage(imagePath, size=(4, 4))
    listed = listProjectImages(project)
    assert len(listed) == 1

    replacement = tmp_path / "replacement.png"
    _writeImage(replacement, size=(12, 8))

    replaced = replaceProjectImage(project, listed[0], replacement)

    assert replaced.relativePath == "assets/img/cover.png"
    assert replaced.path == imagePath
    assert imagePath.is_file()
    with PIL.Image.open(imagePath) as image:
        assert image.size == (12, 8)
    assert [image.relativePath for image in listProjectImages(project)] == [
        "assets/img/cover.png",
    ]


@pytest.mark.core
def testProjectImages_ReplaceRejectsMismatchedFormat(tmp_path: Path):
    """Test that a replacement with a different format is rejected."""
    project, assetDir = _createProjectImageStorage(tmp_path)
    assetDir.mkdir(parents=True)
    imagePath = assetDir / "cover.png"
    _writeImage(imagePath)
    original = imagePath.read_bytes()
    listed = listProjectImages(project)

    replacement = tmp_path / "replacement.jpg"
    _writeImage(replacement, "JPEG")

    with pytest.raises(ImageImportError) as exc:
        replaceProjectImage(project, listed[0], replacement)

    assert exc.value.reason == ImageImportReason.FORMAT_MISMATCH
    assert imagePath.read_bytes() == original


@pytest.mark.core
def testProjectImages_ReplacePreservesRacedReplacement(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
):
    """Test that a replacement raced into the target path is preserved."""
    project, assetDir = _createProjectImageStorage(tmp_path)
    assetDir.mkdir(parents=True)
    imagePath = assetDir / "cover.png"
    _writeImage(imagePath)
    original = imagePath.read_bytes()
    listed = listProjectImages(project)

    replacement = tmp_path / "replacement.png"
    _writeImage(replacement, size=(10, 10))

    realWriteFileAtomic = imageimport.writeFileAtomic
    raceTriggered = False

    def replaceBeforeWrite(target: Path, data: bytes, **kwargs):
        nonlocal raceTriggered
        raceTriggered = True
        target.unlink()
        target.write_bytes(b"foreign image")
        return realWriteFileAtomic(target, data, **kwargs)

    with monkeypatch.context() as mp:
        mp.setattr("umbraedit.core.imageimport.writeFileAtomic", replaceBeforeWrite)
        with pytest.raises(ImageImportError) as exc:
            replaceProjectImage(project, listed[0], replacement)

    assert raceTriggered is True
    assert exc.value.reason == ImageImportReason.WRITE_FAILED
    assert imagePath.read_bytes() == b"foreign image"


@pytest.mark.core
def testProjectImages_RemoveUsesListedIdentity(tmp_path: Path):
    """Test that deletion removes only the exact image object that was listed."""
    project, assetDir = _createProjectImageStorage(tmp_path)
    assetDir.mkdir(parents=True)
    _writeImage(assetDir / "remove.png")
    _writeImage(assetDir / "keep.jpg", "JPEG")
    images = {image.relativePath: image for image in listProjectImages(project)}

    assert removeProjectImage(project, images["assets/img/remove.png"]) is True

    assert not (assetDir / "remove.png").exists()
    assert (assetDir / "keep.jpg").is_file()
    assert [image.relativePath for image in listProjectImages(project)] == [
        "assets/img/keep.jpg",
    ]


@pytest.mark.core
def testProjectImages_RemovePreservesRacedReplacement(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
):
    """Test that a replacement raced into the deletion path is preserved."""
    project, assetDir = _createProjectImageStorage(tmp_path)
    assetDir.mkdir(parents=True)
    imagePath = assetDir / "cover.png"
    _writeImage(imagePath)
    listed = listProjectImages(project)
    assert len(listed) == 1
    replacement = b"replacement image"
    realUnlinkIfSameFile = imageimport.unlinkIfSameFile
    raceTriggered = False

    def replaceBeforeSafeUnlink(
        path: Path,
        expectedIdentity=None,
        *,
        dirFd=None,
        quarantineParent=None,
        expectedQuarantineParent=None,
    ):
        nonlocal raceTriggered
        raceTriggered = True
        targetPath = assetDir / path.name if dirFd is not None else path
        targetPath.unlink()
        targetPath.write_bytes(replacement)
        return realUnlinkIfSameFile(
            path,
            expectedIdentity,
            dirFd=dirFd,
            quarantineParent=quarantineParent,
            expectedQuarantineParent=expectedQuarantineParent,
        )

    monkeypatch.setattr(imageimport, "unlinkIfSameFile", replaceBeforeSafeUnlink)

    with pytest.raises(OSError):
        removeProjectImage(project, listed[0])

    assert raceTriggered is True
    assert imagePath.read_bytes() == replacement


@pytest.mark.core
def testProjectImages_RejectSymlinkedImageEntries(tmp_path: Path):
    """Test that image symlinks are rejected by listing, reading, and removal."""
    project, assetDir = _createProjectImageStorage(tmp_path)
    assetDir.mkdir(parents=True)
    outside = tmp_path / "outside.png"
    _writeImage(outside)
    imagePath = assetDir / "cover.png"
    _writeImage(imagePath)
    listed = listProjectImages(project)
    assert len(listed) == 1
    imagePath.unlink()
    try:
        os.symlink(outside, imagePath)
    except OSError:
        pytest.skip("Symbolic links are not supported on this platform")

    with pytest.raises(OSError) as exc:
        listProjectImages(project)
    assert exc.value.errno == errno.ELOOP

    with pytest.raises(OSError) as exc:
        readProjectImage(project, listed[0])
    assert exc.value.errno == errno.ELOOP

    with pytest.raises(OSError) as exc:
        readProjectImageByPath(project, "assets/img/cover.png")
    assert exc.value.errno == errno.ELOOP

    with pytest.raises(OSError) as exc:
        removeProjectImage(project, listed[0])
    assert exc.value.errno == errno.ELOOP

    assert imagePath.is_symlink()
    assert outside.read_bytes() == imagePath.read_bytes()


@pytest.mark.core
def testImageImport_StagingFileAllowsPublication(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
):
    """Test that the staging descriptor permits its own publication."""
    createCalls: list[dict[str, object]] = []

    def createExclusive(
        path: Path,
        dirFd: Optional[int] = None,
        mode: int = 0o000,
        *,
        readable: bool = False,
        shareDelete: bool = False,
    ) -> int:
        createCalls.append({
            "path": path,
            "dirFd": dirFd,
            "mode": mode,
            "readable": readable,
            "shareDelete": shareDelete,
        })
        flags = os.O_RDWR | os.O_CREAT | os.O_EXCL
        return os.open(path, flags, mode)

    monkeypatch.setattr(imageimport, "openExclusiveFile", createExclusive)
    stagePath, stageFd = imageimport._createStagingFile(tmp_path, None)
    try:
        assert stagePath.parent == tmp_path
        assert stagePath.name.startswith(".umbraedit-image-")
        assert stagePath.name.endswith(".tmp")
        assert createCalls == [
            {
                "path": stagePath,
                "dirFd": None,
                "mode": 0o600,
                "readable": True,
                "shareDelete": True,
            }
        ]
    finally:
        os.close(stageFd)
        stagePath.unlink()


@pytest.mark.core
def testImageImport_PublishedValidationUsesRetainedDescriptor(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
):
    """Test that publication validation does not reopen a locked target."""
    stagePath = tmp_path / "stage.png"
    targetPath = tmp_path / "target.png"
    _writeImage(stagePath)
    os.link(stagePath, targetPath)

    with open(stagePath, "r+b") as stageFile:
        expectedIdentity = imageimport.fileIdentity(
            os.fstat(stageFile.fileno()),
            fileDescriptor=stageFile.fileno(),
        )
        monkeypatch.setattr(
            imageimport,
            "_publishedTargetIdentity",
            lambda target, targetName, assetFd: expectedIdentity,
        )

        def rejectTargetOpen(*args: object, **kwargs: object) -> int:
            raise AssertionError("The published target must not be reopened")

        monkeypatch.setattr(imageimport.os, "open", rejectTargetOpen)
        assert (
            imageimport._validatePublishedTarget(
                targetPath,
                expectedIdentity,
                "PNG",
                validationFile=stageFile,
            )
            == expectedIdentity
        )


@pytest.mark.core
def testImageImport_ValidImages(
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test importing valid PNG and JPEG images."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    pngSource = fncPath / "cover.png"
    _writeImage(pngSource)
    pngResult = importProjectImage(project, pngSource)
    assert pngResult.relativePath == "assets/img/cover.png"
    assert pngResult.path == projPath / "assets" / "img" / "cover.png"
    assert pngResult.path.read_bytes() == pngSource.read_bytes()

    jpgSource = fncPath / "cover.jpg"
    _writeImage(jpgSource, "JPEG")
    jpgResult = importProjectImage(project, jpgSource)
    assert jpgResult.relativePath == "assets/img/cover.jpg"
    assert jpgResult.path == projPath / "assets" / "img" / "cover.jpg"
    assert jpgResult.path.read_bytes() == jpgSource.read_bytes()


@pytest.mark.core
def testImageImport_RejectsCorruptApngFrame(
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that every animation frame is decoded before import."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    source = fncPath / "animated.png"
    _writeCorruptApng(source)

    with pytest.raises(ImageImportError) as exc:
        importProjectImage(project, source)

    assert exc.value.reason == ImageImportReason.INVALID_IMAGE
    assert not (projPath / "assets" / "img").exists()


@pytest.mark.core
def testImageImport_ExclusiveFallbackHandlesCrossDevice(
    monkeypatch: pytest.MonkeyPatch,
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that EXDEV errors use the exclusive-copy publication fallback."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    source = fncPath / "cover.png"
    _writeImage(source)

    def crossDevice(*args: object, **kwargs: object) -> None:
        raise OSError(errno.EXDEV, "Cross-device link", str(source))

    with monkeypatch.context() as mp:
        mp.setattr("umbraedit.core.imageimport.os.link", crossDevice)
        mp.setattr("umbraedit.core.imageimport.renameNoReplaceIfSameFile", crossDevice)
        result = importProjectImage(project, source)

    assert result.relativePath == "assets/img/cover.png"
    assert result.path.read_bytes() == source.read_bytes()


@pytest.mark.core
def testImageImport_VerificationRejectsReplacement(
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that an imported image is revalidated before it is used."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    source = fncPath / "cover.png"
    _writeImage(source)
    imported = importProjectImage(project, source)
    verifyImportedProjectImage(project, imported)

    imported.path.unlink()
    imported.path.write_bytes(b"replacement")

    with pytest.raises(OSError):
        verifyImportedProjectImage(project, imported)


@pytest.mark.core
def testImageImport_AcceptsJpegMarkerFillBytes(
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that valid JPEG fill bytes before the EOI marker are accepted."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    source = fncPath / "cover.jpg"
    _writeImage(source, "JPEG")
    imageData = source.read_bytes()
    endMarker = imageData.rfind(b"\xff\xd9")
    assert endMarker >= 0
    source.write_bytes(imageData[:endMarker] + b"\xff\xff" + imageData[endMarker:])

    result = importProjectImage(project, source)

    assert result.relativePath == "assets/img/cover.jpg"
    assert result.path.read_bytes() == source.read_bytes()


@pytest.mark.core
def testImageImport_CollisionSuffix(
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that existing project images are never overwritten."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    source = fncPath / "cover.png"
    _writeImage(source)
    original = source.read_bytes()

    first = importProjectImage(project, source)
    second = importProjectImage(project, source)

    assert first.relativePath == "assets/img/cover.png"
    assert second.relativePath == "assets/img/cover_1.png"
    assert first.path.read_bytes() == original
    assert second.path.read_bytes() == original


@pytest.mark.core
def testImageImport_RemovalUsesProjectQuarantine(
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that cleanup retains removed images in the project quarantine."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    source = fncPath / "cover.png"
    _writeImage(source)
    imported = importProjectImage(project, source)

    assert removeImportedProjectImage(project, imported) is True
    assert not imported.path.exists()

    if os.name != "nt":
        quarantine = projPath / ".umbraedit-quarantine"
        assert quarantine.is_dir()
        assert list(quarantine.iterdir())
        assert not (imported.path.parent / ".umbraedit-quarantine").exists()


@pytest.mark.core
def testImageImport_RemovalPreservesReplacement(
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that cleanup never removes a raced image replacement."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    source = fncPath / "cover.png"
    _writeImage(source)
    imported = importProjectImage(project, source)
    imported.path.unlink()
    imported.path.write_bytes(b"replacement")

    with pytest.raises(OSError):
        removeImportedProjectImage(project, imported)

    assert imported.path.read_bytes() == b"replacement"
    if os.name != "nt":
        assert not (imported.path.parent / ".umbraedit-quarantine").exists()


@pytest.mark.core
def testImageImport_RemovalRejectsChangedAssetFolder(
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that cleanup cannot be redirected by replacing the asset folder."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    source = fncPath / "cover.png"
    _writeImage(source)
    imported = importProjectImage(project, source)
    originalAssetDir = imported.path.parent
    movedAssetDir = originalAssetDir.with_name("img-original")
    originalAssetDir.rename(movedAssetDir)
    originalAssetDir.mkdir()

    with pytest.raises(OSError):
        removeImportedProjectImage(project, imported)

    assert (movedAssetDir / imported.path.name).is_file()
    assert not list(originalAssetDir.iterdir())
    if os.name != "nt":
        assert not (originalAssetDir / ".umbraedit-quarantine").exists()


@pytest.mark.core
def testImageImport_Validation(
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test validation of missing, unsupported, and invalid images."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    with pytest.raises(ImageImportError) as exc:
        importProjectImage(project, fncPath / "missing.png")
    assert exc.value.reason == ImageImportReason.NOT_FOUND

    textSource = fncPath / "cover.txt"
    textSource.write_text("Not an image", encoding="utf-8")
    with pytest.raises(ImageImportError) as exc:
        importProjectImage(project, textSource)
    assert exc.value.reason == ImageImportReason.UNSUPPORTED_TYPE

    invalidSource = fncPath / "invalid.png"
    invalidSource.write_bytes(b"not an image")
    with pytest.raises(ImageImportError) as exc:
        importProjectImage(project, invalidSource)
    assert exc.value.reason == ImageImportReason.INVALID_IMAGE

    mismatchSource = fncPath / "mismatch.jpg"
    _writeImage(mismatchSource, "PNG")
    with pytest.raises(ImageImportError) as exc:
        importProjectImage(project, mismatchSource)
    assert exc.value.reason == ImageImportReason.FORMAT_MISMATCH

    otherFormatSource = fncPath / "other-format.jpg"
    _writeImage(otherFormatSource, "GIF")
    with pytest.raises(ImageImportError) as exc:
        importProjectImage(project, otherFormatSource)
    assert exc.value.reason == ImageImportReason.FORMAT_MISMATCH

    truncatedSource = fncPath / "truncated.jpg"
    _writeImage(truncatedSource, "JPEG", (100, 100))
    imageData = truncatedSource.read_bytes()
    truncatedSource.write_bytes(imageData[: int(len(imageData) * 0.9)])
    with pytest.raises(ImageImportError) as exc:
        importProjectImage(project, truncatedSource)
    assert exc.value.reason == ImageImportReason.INVALID_IMAGE

    assert not (projPath / "assets" / "img").exists()


@pytest.mark.core
@pytest.mark.parametrize(("imageFormat", "extension"), [("PNG", ".png"), ("JPEG", ".jpg")])
def testImageImport_RejectsTruncatedImageEnd(
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
    imageFormat: str,
    extension: str,
):
    """Test that a missing PNG IEND or JPEG EOI marker is rejected."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    source = fncPath / f"truncated{extension}"
    _writeImage(source, imageFormat, (1000, 1000))
    source.write_bytes(source.read_bytes()[:-1])

    with pytest.raises(ImageImportError) as exc:
        importProjectImage(project, source)
    assert exc.value.reason == ImageImportReason.INVALID_IMAGE
    assert not (projPath / "assets" / "img").exists()


@pytest.mark.core
def testImageImport_RejectsDecompressionBombWarning(
    monkeypatch: pytest.MonkeyPatch,
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that images above Pillow's warning limit are rejected."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    source = fncPath / "large.png"
    _writeImage(source, size=(32, 32))
    monkeypatch.setattr(PIL.Image, "MAX_IMAGE_PIXELS", 600)

    with pytest.raises(ImageImportError) as exc:
        importProjectImage(project, source)
    assert exc.value.reason == ImageImportReason.IMAGE_TOO_LARGE
    assert not (projPath / "assets" / "img").exists()


@pytest.mark.core
def testImageImport_PortableFilename(
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that imported names are portable and leave room for suffixes."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    assert safeImageStem(Path("CON.png")) == "_CON"
    assert safeImageStem(Path("com1.png")) == "_com1"

    longStem = safeImageStem(Path(f"{'a' * 240}.png"))
    assert len(longStem.encode("utf-8")) + len(b".png") + 16 <= 255

    source = fncPath / "cover.png"
    _writeImage(source)
    first = importProjectImage(project, source)
    second = importProjectImage(project, source)
    assert len(first.path.name.encode("utf-8")) <= 255
    assert len(second.path.name.encode("utf-8")) <= 255
    assert second.path.name.endswith("_1.png")


@pytest.mark.core
def testImageImport_StagesOutsideAssetFolder(
    monkeypatch: pytest.MonkeyPatch,
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that staging files cannot be captured by a backup."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    source = fncPath / "cover.png"
    _writeImage(source)
    realCreateStage = imageimport._createStagingFile
    stageParents = []

    def inspectStage(projectRoot: Path, rootFd: int | None):
        stageParents.append(projectRoot)
        zipFile = fncPath / "during-import.zip"
        assert project.storage.zipIt(zipFile, time()) is True
        with ZipFile(zipFile, mode="r") as archive:
            assert not any(name.startswith(".umbraedit-image-") for name in archive.namelist())
        return realCreateStage(projectRoot, rootFd)

    with monkeypatch.context() as mp:
        mp.setattr("umbraedit.core.imageimport._createStagingFile", inspectStage)
        result = importProjectImage(project, source)

    assert stageParents == [projPath]
    assert result.path.is_file()
    assert list(projPath.glob(".umbraedit-image-*.tmp")) == []


@pytest.mark.core
def testImageImport_NoProject(mockGUI: MockGuiMain, fncPath: Path):
    """Test importing an image without an open project."""
    source = fncPath / "cover.png"
    _writeImage(source)

    with pytest.raises(ImageImportError) as exc:
        importProjectImage(NWProject(), source)
    assert exc.value.reason == ImageImportReason.NO_PROJECT


@pytest.mark.core
def testImageImport_PublishFailure(
    monkeypatch: pytest.MonkeyPatch,
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that a failed atomic publish leaves no partial project image."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    source = fncPath / "cover.png"
    _writeImage(source)

    def causeOSError(*args, **kwargs):
        raise OSError("Publish failed")

    def unsupportedRename(*args, **kwargs):
        raise OSError(errno.ENOTSUP, "Atomic rename is not supported")

    with monkeypatch.context() as mp:
        mp.setattr("umbraedit.core.imageimport.os.link", causeOSError)
        mp.setattr("umbraedit.core.imageimport.renameNoReplaceIfSameFile", unsupportedRename)
        mp.setattr("umbraedit.core.imageimport.os.fsync", causeOSError)
        with pytest.raises(ImageImportError) as exc:
            importProjectImage(project, source)

    assert exc.value.reason == ImageImportReason.WRITE_FAILED
    assert not (projPath / "assets" / "img" / "cover.png").exists()
    assert list(projPath.glob(".umbraedit-image-*.tmp")) == []


@pytest.mark.core
def testImageImport_AtomicRenameFallback(
    monkeypatch: pytest.MonkeyPatch,
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that atomic no-replace rename is used when hard links are unavailable."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    source = fncPath / "cover.png"
    _writeImage(source)
    renameCalls = 0
    realRename = renameNoReplaceIfSameFile

    def causeOSError(*args, **kwargs):
        raise OSError(errno.EPERM, "Hard links are not supported")

    def trackRename(*args, **kwargs):
        nonlocal renameCalls
        renameCalls += 1
        return realRename(*args, **kwargs)

    with monkeypatch.context() as mp:
        mp.setattr("umbraedit.core.imageimport.os.link", causeOSError)
        mp.setattr("umbraedit.core.imageimport.renameNoReplaceIfSameFile", trackRename)
        first = importProjectImage(project, source)
        second = importProjectImage(project, source)

    assert renameCalls == 3
    assert first.relativePath == "assets/img/cover.png"
    assert second.relativePath == "assets/img/cover_1.png"
    assert first.path.read_bytes() == source.read_bytes()
    assert second.path.read_bytes() == source.read_bytes()


@pytest.mark.core
def testImageImport_AtomicRenameFallbackRestoresRacedStagingEntry(
    monkeypatch: pytest.MonkeyPatch,
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that a raced staging entry is restored and never published."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    source = fncPath / "cover.png"
    _writeImage(source)
    realRename = renameNoReplaceBetween
    injected = False

    def causeLinkError(*args, **kwargs):
        raise OSError(errno.EPERM, "Hard links are not supported")

    def raceStagingEntry(
        renameSource: Path,
        renameTarget: Path,
        *,
        sourceDirFd: int | None = None,
        targetDirFd: int | None = None,
    ) -> bool:
        nonlocal injected
        if (
            not injected
            and renameSource.name.startswith(".umbraedit-image-")
            and renameTarget.name.startswith(".umbraedit-rename-")
        ):
            injected = True
            stagePath = projPath / renameSource.name
            stagePath.unlink()
            stagePath.write_bytes(b"invalid concurrent staging data")
        return realRename(
            renameSource,
            renameTarget,
            sourceDirFd=sourceDirFd,
            targetDirFd=targetDirFd,
        )

    with monkeypatch.context() as mp:
        mp.setattr("umbraedit.core.imageimport.os.link", causeLinkError)
        mp.setattr("umbraedit.core.safeio.renameNoReplaceBetween", raceStagingEntry)
        with pytest.raises(ImageImportError) as exc:
            importProjectImage(project, source)

    assert exc.value.reason == ImageImportReason.WRITE_FAILED
    assert injected is True
    target = projPath / "assets" / "img" / "cover.png"
    assert not target.exists()
    stageFiles = list(projPath.glob(".umbraedit-image-*.tmp"))
    assert len(stageFiles) == 1
    assert stageFiles[0].read_bytes() == b"invalid concurrent staging data"


@pytest.mark.core
def testImageImport_AtomicRenameFallbackPreservesConcurrentTarget(
    monkeypatch: pytest.MonkeyPatch,
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that a concurrent target replacement is not removed on failure."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    source = fncPath / "cover.png"
    _writeImage(source)
    concurrentSource = fncPath / "concurrent.png"
    _writeImage(concurrentSource)
    concurrentBytes = concurrentSource.read_bytes()
    realRename = renameNoReplaceBetween
    injected = False

    def causeLinkError(*args, **kwargs):
        raise OSError(errno.EPERM, "Hard links are not supported")

    def replacePublishedTarget(
        renameSource: Path,
        renameTarget: Path,
        *,
        sourceDirFd: int | None = None,
        targetDirFd: int | None = None,
    ) -> bool:
        nonlocal injected
        result = realRename(
            renameSource,
            renameTarget,
            sourceDirFd=sourceDirFd,
            targetDirFd=targetDirFd,
        )
        if not injected and renameTarget.name == "cover.png" and renameSource.name.startswith(".umbraedit-rename-"):
            injected = True
            target = projPath / "assets" / "img" / "cover.png"
            target.unlink()
            target.write_bytes(concurrentBytes)
        return result

    with monkeypatch.context() as mp:
        mp.setattr("umbraedit.core.imageimport.os.link", causeLinkError)
        mp.setattr("umbraedit.core.safeio.renameNoReplaceBetween", replacePublishedTarget)
        with pytest.raises(ImageImportError) as exc:
            importProjectImage(project, source)

    assert exc.value.reason == ImageImportReason.WRITE_FAILED
    assert injected is True
    target = projPath / "assets" / "img" / "cover.png"
    assert not target.exists()
    conflicts = list((projPath / "assets" / "img").glob(".umbraedit-conflict-*"))
    assert len(conflicts) == 1
    assert conflicts[0].read_bytes() == concurrentBytes


@pytest.mark.core
def testImageImport_AtomicRenameFallbackPreservesUnrelatedTargetAfterRace(
    monkeypatch: pytest.MonkeyPatch,
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that fallback recovery never quarantines an unrelated target."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    source = fncPath / "cover.png"
    _writeImage(source)
    unrelatedBytes = b"unrelated target"

    def causeLinkError(*args, **kwargs):
        raise OSError(errno.EPERM, "Hard links are not supported")

    def failRename(*args, **kwargs):
        target = projPath / "assets" / "img" / "cover.png"
        target.write_bytes(unrelatedBytes)
        raise OSError(errno.ESTALE, "The staged source changed")

    with monkeypatch.context() as mp:
        mp.setattr("umbraedit.core.imageimport.os.link", causeLinkError)
        mp.setattr("umbraedit.core.imageimport.renameNoReplaceIfSameFile", failRename)
        with pytest.raises(ImageImportError) as exc:
            importProjectImage(project, source)

    assert exc.value.reason == ImageImportReason.WRITE_FAILED
    target = projPath / "assets" / "img" / "cover.png"
    assert target.read_bytes() == unrelatedBytes
    assert list((projPath / "assets" / "img").glob(".umbraedit-conflict-*")) == []
    assert list(projPath.glob(".umbraedit-image-*.tmp")) == []


@pytest.mark.core
@pytest.mark.parametrize(
    ("mutationKind", "expectedReason"),
    [
        ("invalid", ImageImportReason.INVALID_IMAGE),
        ("mismatch", ImageImportReason.FORMAT_MISMATCH),
    ],
)
def testImageImport_ExclusiveFallbackValidatesPublishedBytes(
    monkeypatch: pytest.MonkeyPatch,
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
    mutationKind: str,
    expectedReason: ImageImportReason,
):
    """Test that the exclusive fallback rejects invalid or mismatched bytes."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    source = fncPath / "cover.png"
    _writeImage(source)
    mismatchSource = fncPath / "mismatch.jpg"
    _writeImage(mismatchSource, "JPEG")
    mutationBytes = b"invalid image bytes" if mutationKind == "invalid" else mismatchSource.read_bytes()
    realCopy = shutil.copyfileobj
    copyCalls = 0

    def causeLinkError(*args, **kwargs):
        raise OSError(errno.ENOTSUP, "Hard links are not supported")

    def unsupportedRename(*args, **kwargs):
        raise OSError(errno.ENOTSUP, "Atomic rename is not supported")

    def mutateStagingFile(sourceFile, targetFile, *args, **kwargs):
        nonlocal copyCalls
        copyCalls += 1
        if copyCalls == 2:
            sourceFile.seek(0)
            sourceFile.truncate()
            sourceFile.write(mutationBytes)
            sourceFile.seek(0)
        return realCopy(sourceFile, targetFile, *args, **kwargs)

    with monkeypatch.context() as mp:
        mp.setattr("umbraedit.core.imageimport.os.link", causeLinkError)
        mp.setattr("umbraedit.core.imageimport.renameNoReplaceIfSameFile", unsupportedRename)
        mp.setattr("umbraedit.core.imageimport.shutil.copyfileobj", mutateStagingFile)
        with pytest.raises(ImageImportError) as exc:
            importProjectImage(project, source)

    assert exc.value.reason == expectedReason
    assert copyCalls == 2
    assert not (projPath / "assets" / "img" / "cover.png").exists()
    assert list(projPath.glob(".umbraedit-image-*.tmp")) == []


@pytest.mark.core
def testImageImport_FallbackWithoutHardLinks(
    monkeypatch: pytest.MonkeyPatch,
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test the exclusive-copy fallback when hard links are unavailable."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    source = fncPath / "cover.png"
    _writeImage(source)

    def causeOSError(*args, **kwargs):
        raise OSError(errno.ENOTSUP, "Hard links are not supported")

    def unsupportedRename(*args, **kwargs):
        raise OSError(errno.ENOTSUP, "Atomic rename is not supported")

    with monkeypatch.context() as mp:
        mp.setattr("umbraedit.core.imageimport.os.link", causeOSError)
        mp.setattr("umbraedit.core.imageimport.renameNoReplaceIfSameFile", unsupportedRename)
        result = importProjectImage(project, source)

    assert result.relativePath == "assets/img/cover.png"
    assert result.path.read_bytes() == source.read_bytes()


@pytest.mark.core
def testImageImport_RejectsReplacedStagingFile(
    monkeypatch: pytest.MonkeyPatch,
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that bytes replaced after validation are never published."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    source = fncPath / "cover.png"
    _writeImage(source)
    realLink = os.link

    def replaceSource(sourcePath, targetPath, **kwargs):
        sourceFile = projPath / Path(sourcePath).name if kwargs.get("src_dir_fd") is not None else Path(sourcePath)
        sourceFile.unlink()
        sourceFile.write_bytes(b"replaced after validation")
        return realLink(sourcePath, targetPath, **kwargs)

    with monkeypatch.context() as mp:
        mp.setattr("umbraedit.core.imageimport.os.link", replaceSource)
        with pytest.raises(ImageImportError) as exc:
            importProjectImage(project, source)

    assert exc.value.reason == ImageImportReason.WRITE_FAILED
    assert not (projPath / "assets" / "img" / "cover.png").exists()
    for stageFile in projPath.glob(".umbraedit-image-*.tmp"):
        stageFile.unlink()


@pytest.mark.core
def testImageImport_PreservesForeignPublishedTarget(
    monkeypatch: pytest.MonkeyPatch,
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that a replaced publication target is never removed as cleanup."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    source = fncPath / "cover.png"
    _writeImage(source)
    realLink = os.link

    def replaceTarget(sourcePath, targetPath, **kwargs):
        result = realLink(sourcePath, targetPath, **kwargs)
        target = projPath / "assets" / "img" / Path(targetPath).name
        target.unlink()
        target.write_bytes(b"foreign target")
        return result

    with monkeypatch.context() as mp:
        mp.setattr("umbraedit.core.imageimport.os.link", replaceTarget)
        with pytest.raises(ImageImportError) as exc:
            importProjectImage(project, source)

    assert exc.value.reason == ImageImportReason.WRITE_FAILED
    target = projPath / "assets" / "img" / "cover.png"
    assert target.read_bytes() == b"foreign target"
    assert list(projPath.glob(".umbraedit-image-*.tmp")) == []


@pytest.mark.core
def testImageImport_ExclusiveFallbackHidesPartialFile(
    monkeypatch: pytest.MonkeyPatch,
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that the exclusive fallback cannot expose partial image data."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    source = fncPath / "cover.png"
    _writeImage(source)
    realCopy = shutil.copyfileobj
    copyCalls = 0

    def causeOSError(*args, **kwargs):
        raise OSError(errno.ENOTSUP, "Hard links are not supported")

    def unsupportedRename(*args, **kwargs):
        raise OSError(errno.ENOTSUP, "Atomic rename is not supported")

    def inspectCopy(sourceFile, targetFile, *args, **kwargs):
        nonlocal copyCalls
        copyCalls += 1
        if copyCalls == 2:
            target = projPath / "assets" / "img" / "cover.png"
            assert target.exists()
            if hasattr(os, "geteuid") and os.geteuid() == 0:
                # The superuser bypasses mode 000, but the descriptor must
                # still be inaccessible to ordinary users while it is copied.
                assert stat.S_IMODE(target.stat().st_mode) == 0
            else:
                with pytest.raises(OSError):
                    target.read_bytes()
        return realCopy(sourceFile, targetFile, *args, **kwargs)

    with monkeypatch.context() as mp:
        mp.setattr("umbraedit.core.imageimport.os.link", causeOSError)
        mp.setattr("umbraedit.core.imageimport.renameNoReplaceIfSameFile", unsupportedRename)
        mp.setattr("umbraedit.core.imageimport.shutil.copyfileobj", inspectCopy)
        result = importProjectImage(project, source)

    assert copyCalls == 2
    assert result.path.read_bytes() == source.read_bytes()


@pytest.mark.core
@pytest.mark.parametrize("sourceName", ["cover,front.png", "cover，front.png"])
def testImageImport_SanitisesMetadataDelimiter(
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
    sourceName: str,
):
    """Test that commas are removed from filenames used in metadata."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    source = fncPath / sourceName
    _writeImage(source)
    result = importProjectImage(project, source)

    assert result.relativePath == "assets/img/cover_front.png"
    assert result.path.read_bytes() == source.read_bytes()


@pytest.mark.core
def testImageImport_BackupAndSaveAs(
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that imported images are included in backups and Save As copies."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    source = fncPath / "cover.png"
    _writeImage(source)
    importProjectImage(project, source)

    oldLockPath = projPath / nwFiles.PROJ_LOCK
    project.storage.lockSession()
    assert oldLockPath.is_file()

    zipFile = fncPath / "project.zip"
    assert project.storage.zipIt(zipFile, time()) is True
    with ZipFile(zipFile, mode="r") as archive:
        assert "assets/img/cover.png" in archive.namelist()

    newPath = fncPath / "project-copy"
    assert project.saveProjectAs(newPath, "Project Copy") is True
    assert (newPath / "assets" / "img" / "cover.png").read_bytes() == source.read_bytes()
    assert not oldLockPath.exists()
    assert (newPath / nwFiles.PROJ_LOCK).is_file()


@pytest.mark.core
def testImageImport_SaveAsAssetCopyFailureRollsBack(
    monkeypatch: pytest.MonkeyPatch,
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that a failed asset copy rolls back Save Project As."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    source = fncPath / "cover.png"
    _writeImage(source)
    imported = importProjectImage(project, source)

    originalStoragePath = project.storage.storagePath
    originalRuntimePath = project.storage.runtimePath
    assert isinstance(originalRuntimePath, Path)
    originalUuid = project.data.uuid
    originalName = project.data.name
    originalChanged = project.projChanged
    newPath = fncPath / "failed-project-copy"

    realCopy = copyRegularFile

    def failAssetCopy(src, dst, **kwargs):
        if Path(src).parent == originalRuntimePath / "assets" / "img":
            raise OSError("Asset copy failed")
        return realCopy(src, dst, **kwargs)

    with monkeypatch.context() as mp:
        mp.setattr("umbraedit.core.project.copyRegularFile", failAssetCopy)
        assert project.saveProjectAs(newPath, "Failed Project Copy") is False

    assert SHARED.lastAlert[0] == "Failed to copy project image file."
    assert project.storage.storagePath == originalStoragePath
    assert project.storage.runtimePath == originalRuntimePath
    assert project.data.uuid == originalUuid
    assert project.data.name == originalName
    assert project.projChanged is originalChanged
    assert imported.path.is_file()
    assert not newPath.exists()


@pytest.mark.core
def testImageImport_RejectsSymlinkedAssetFolder(
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that the asset folder cannot resolve outside the project."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    source = fncPath / "cover.png"
    _writeImage(source)

    outside = fncPath / "outside"
    outside.mkdir()
    try:
        os.symlink(outside, projPath / "assets", target_is_directory=True)
    except OSError:
        pytest.skip("Symbolic links are not supported on this platform")

    with pytest.raises(ImageImportError) as exc:
        importProjectImage(project, source)
    assert exc.value.reason == ImageImportReason.WRITE_FAILED


@pytest.mark.core
@pytest.mark.skipif(os.open not in os.supports_dir_fd, reason="Requires directory descriptors")
def testImageImport_RejectsReplacedAssetDirectoryDuringPublish(
    monkeypatch: pytest.MonkeyPatch,
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that a replaced asset directory cannot redirect publication."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    source = fncPath / "cover.png"
    _writeImage(source)
    assetDir = projPath / "assets" / "img"
    movedAssetDir = projPath / "assets" / "img-original"
    outside = fncPath / "outside-assets"
    outside.mkdir()
    realLink = os.link

    def replaceAssetDir(sourcePath, targetPath, **kwargs):
        if not movedAssetDir.exists():
            assetDir.rename(movedAssetDir)
            try:
                os.symlink(outside, assetDir, target_is_directory=True)
            except OSError:
                movedAssetDir.rename(assetDir)
                pytest.skip("Symbolic links are not supported on this platform")
        return realLink(sourcePath, targetPath, **kwargs)

    with monkeypatch.context() as mp:
        mp.setattr("umbraedit.core.imageimport.os.link", replaceAssetDir)
        mp.setattr(
            "umbraedit.core.imageimport.os.supports_dir_fd",
            os.supports_dir_fd | {replaceAssetDir},
        )
        with pytest.raises(ImageImportError) as exc:
            importProjectImage(project, source)

    assert exc.value.reason == ImageImportReason.WRITE_FAILED
    assert list(outside.iterdir()) == []
    if assetDir.is_symlink():
        assetDir.unlink()
    if movedAssetDir.exists():
        movedAssetDir.rename(assetDir)


@pytest.mark.core
def testImageImport_BackupRejectsSymlinkedAsset(
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that backup does not silently omit a linked image."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    source = fncPath / "cover.png"
    _writeImage(source)
    imported = importProjectImage(project, source)
    outside = fncPath / "outside.png"
    outside.write_bytes(source.read_bytes())
    imported.path.unlink()
    try:
        os.symlink(outside, imported.path)
    except OSError:
        pytest.skip("Symbolic links are not supported on this platform")

    zipFile = fncPath / "project.zip"
    assert project.storage.zipIt(zipFile, time()) is False
    assert not zipFile.exists()


@pytest.mark.core
def testImageImport_SaveAsRejectsSymlinkedAsset(
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that Save As fails rather than omitting a linked image."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    source = fncPath / "cover.png"
    _writeImage(source)
    imported = importProjectImage(project, source)
    outside = fncPath / "outside.png"
    outside.write_bytes(source.read_bytes())
    imported.path.unlink()
    try:
        os.symlink(outside, imported.path)
    except OSError:
        pytest.skip("Symbolic links are not supported on this platform")

    newPath = fncPath / "project-copy"
    assert project.saveProjectAs(newPath, "Project Copy") is False
    assert SHARED.lastAlert[0] == "Failed to copy project image file."
    assert not newPath.exists()


@pytest.mark.core
def testImageImport_SaveAsRejectsReplacedAssetDirectory(
    monkeypatch: pytest.MonkeyPatch,
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that Save As cannot copy through a replaced asset directory."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    source = fncPath / "cover.png"
    _writeImage(source)
    importProjectImage(project, source)
    assetDir = projPath / "assets" / "img"
    movedAssetDir = projPath / "assets" / "img-original"
    outside = fncPath / "outside-assets"
    outside.mkdir()
    realCopy = copyRegularFile

    def replaceAssetDir(sourcePath, targetPath, **kwargs):
        if Path(sourcePath).parent == assetDir and not movedAssetDir.exists():
            assetDir.rename(movedAssetDir)
            try:
                os.symlink(outside, assetDir, target_is_directory=True)
            except OSError:
                movedAssetDir.rename(assetDir)
                pytest.skip("Symbolic links are not supported on this platform")
        return realCopy(sourcePath, targetPath, **kwargs)

    with monkeypatch.context() as mp:
        mp.setattr("umbraedit.core.project.copyRegularFile", replaceAssetDir)
        newPath = fncPath / "project-copy"
        assert project.saveProjectAs(newPath, "Project Copy") is False

    assert SHARED.lastAlert[0] == "Failed to copy project image file."
    assert list(outside.iterdir()) == []
    assert not newPath.exists()
    if assetDir.is_symlink():
        assetDir.unlink()
    if movedAssetDir.exists():
        movedAssetDir.rename(assetDir)


@pytest.mark.core
def testImageImport_SaveAsDoesNotWriteThroughReplacedStagedDirectory(
    monkeypatch: pytest.MonkeyPatch,
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that a replaced staged directory cannot redirect a copy."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)
    target = fncPath / "project-copy"
    outside = fncPath / "outside-content"
    outside.mkdir()
    realCopy = copyRegularFile
    injected = False

    def replaceStagedDirectory(sourcePath, targetPath, **kwargs):
        nonlocal injected
        if not injected:
            injected = True
            contentDir = Path(targetPath).parent
            movedDir = contentDir.parent / "content-original"
            contentDir.rename(movedDir)
            try:
                os.symlink(outside, contentDir, target_is_directory=True)
            except OSError:
                movedDir.rename(contentDir)
                pytest.skip("Symbolic links are not supported on this platform")
        return realCopy(sourcePath, targetPath, **kwargs)

    with monkeypatch.context() as mp:
        mp.setattr("umbraedit.core.project.copyRegularFile", replaceStagedDirectory)
        assert project.saveProjectAs(target, "Project Copy") is False

    assert injected is True
    assert list(outside.iterdir()) == []
    assert not target.exists()
    assert list(fncPath.glob(".umbraedit-stage-*")) == []


@pytest.mark.core
def testImageImport_SaveAsRejectsReplacedSourceFile(
    monkeypatch: pytest.MonkeyPatch,
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that Save As copies only the file identities it scanned."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)
    target = fncPath / "project-copy"
    realCopy = copyRegularFile
    injected = False

    def replaceSource(sourcePath, targetPath, **kwargs):
        nonlocal injected
        if not injected:
            injected = True
            sourceFile = Path(sourcePath)
            sourceFile.unlink()
            sourceFile.write_text("replacement", encoding="utf-8")
        return realCopy(sourcePath, targetPath, **kwargs)

    with monkeypatch.context() as mp:
        mp.setattr("umbraedit.core.project.copyRegularFile", replaceSource)
        assert project.saveProjectAs(target, "Project Copy") is False

    assert injected is True
    assert not target.exists()


@pytest.mark.core
def testImageImport_SaveAsRejectsForeignStagedProjectFile(
    monkeypatch: pytest.MonkeyPatch,
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that a foreign staged project file is never replaced."""
    from umbraedit.core import projectxml

    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)
    target = fncPath / "project-copy"
    realAtomic = projectxml.writeFileAtomic

    def installForeign(stagedTarget, data, **kwargs):
        stagedTarget.write_text("foreign", encoding="utf-8")
        return realAtomic(stagedTarget, data, **kwargs)

    with monkeypatch.context() as mp:
        mp.setattr("umbraedit.core.projectxml.writeFileAtomic", installForeign)
        assert project.saveProjectAs(target, "Project Copy") is False

    assert not target.exists()
    assert list(fncPath.glob(".umbraedit-stage-*")) == []


@pytest.mark.core
@pytest.mark.parametrize(
    ("atomicPath", "fileName"),
    [
        ("umbraedit.core.options.writeFileAtomic", nwFiles.OPTS_FILE),
        ("umbraedit.core.index.writeFileAtomic", nwFiles.INDEX_FILE),
        ("umbraedit.core.storage.writeFileAtomic", nwFiles.MANIFEST_FILE),
    ],
)
def testImageImport_SaveAsRejectsReplacedStagedMetadata(
    monkeypatch: pytest.MonkeyPatch,
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
    atomicPath: str,
    fileName: str,
):
    """Test that staged metadata replaced after publication is detected."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)
    target = fncPath / "project-copy"
    moduleName, functionName = atomicPath.rsplit(".", 1)
    atomicModule = __import__(moduleName, fromlist=[functionName])
    realAtomic = getattr(atomicModule, functionName)

    def replaceAfterWrite(stagedTarget, data, **kwargs):
        identity = realAtomic(stagedTarget, data, **kwargs)
        if stagedTarget.name == fileName:
            stagedTarget.unlink()
            stagedTarget.write_text("foreign", encoding="utf-8")
        return identity

    with monkeypatch.context() as mp:
        mp.setattr(atomicPath, replaceAfterWrite)
        assert project.saveProjectAs(target, "Project Copy") is False

    assert not target.exists()
    assert list(fncPath.glob(".umbraedit-stage-*")) == []


@pytest.mark.core
@pytest.mark.parametrize("failure", ["read", "write"])
def testImageImport_SaveAsRequiresEveryDocumentSave(
    monkeypatch: pytest.MonkeyPatch,
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
    failure: str,
):
    """Test that a failed document read or write aborts Save Project As."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)
    target = fncPath / "project-copy"
    originalPath = project.storage.storagePath

    with monkeypatch.context() as mp:
        if failure == "read":
            mp.setattr("umbraedit.core.document.ProjectDocument.readDocument", lambda *a: None)
        else:
            mp.setattr("umbraedit.core.document.ProjectDocument.writeDocument", lambda *a, **kw: False)
        assert project.saveProjectAs(target, "Project Copy") is False

    assert not target.exists()
    assert project.storage.storagePath == originalPath
    assert list(fncPath.glob(".umbraedit-stage-*")) == []
    if failure == "read":
        assert SHARED.lastAlert[0] == "Failed to read a project document before saving."
    else:
        assert SHARED.lastAlert[0] == "Failed to save a project document before saving."


@pytest.mark.core
def testImageImport_SaveAsRejectsForeignStagingTree(
    monkeypatch: pytest.MonkeyPatch,
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that a replaced staging tree is never published as the project."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)
    target = fncPath / "project-copy"
    originalStage = fncPath / ".umbraedit-original-stage"
    realRename = renameNoReplaceBetween

    def replaceStage(
        source: Path,
        destination: Path,
        *,
        sourceDirFd: int | None = None,
        targetDirFd: int | None = None,
    ) -> bool:
        if destination.name == target.name and source.name.startswith(".umbraedit-stage-"):
            stagePath = fncPath / source.name
            stagePath.rename(originalStage)
            stagePath.mkdir()
            (stagePath / "foreign.txt").write_text("foreign", encoding="utf-8")
        return realRename(
            source,
            destination,
            sourceDirFd=sourceDirFd,
            targetDirFd=targetDirFd,
        )

    with monkeypatch.context() as mp:
        mp.setattr("umbraedit.core.project.renameNoReplaceBetween", replaceStage)
        assert project.saveProjectAs(target, "Project Copy") is False

    assert not target.exists()
    conflicts = list(fncPath.glob(".umbraedit-conflict-*"))
    assert len(conflicts) == 1
    assert (conflicts[0] / "foreign.txt").read_text(encoding="utf-8") == "foreign"
    assert originalStage.is_dir()
    assert "unexpected published project folder" in "\n".join(SHARED.lastAlert).lower()

    shutil.rmtree(conflicts[0])
    shutil.rmtree(originalStage)


@pytest.mark.core
def testImageImport_SaveAsPreservesExistingTargetOnFailure(
    monkeypatch: pytest.MonkeyPatch,
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that rollback never deletes a pre-existing target folder."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    source = fncPath / "cover.png"
    _writeImage(source)
    importProjectImage(project, source)
    target = fncPath / "existing-target"
    target.mkdir()
    originalPath = project.storage.storagePath

    def failAssetCopy(src, dst, **kwargs):
        raise OSError("Asset copy failed")

    with monkeypatch.context() as mp:
        mp.setattr("umbraedit.core.project.copyRegularFile", failAssetCopy)
        assert project.saveProjectAs(target, "Project Copy") is False

    assert target.is_dir()
    assert list(target.iterdir()) == []
    assert project.storage.storagePath == originalPath
    assert list(fncPath.glob(".umbraedit-stage-*")) == []


@pytest.mark.core
def testImageImport_SaveAsDoesNotOverwriteLateSymlink(
    monkeypatch: pytest.MonkeyPatch,
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that a late target symlink is preserved and not overwritten."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    target = fncPath / "project-copy"
    realRename = renameNoReplaceBetween

    def replaceTarget(
        source: Path,
        destination: Path,
        *,
        sourceDirFd: int | None = None,
        targetDirFd: int | None = None,
    ) -> bool:
        if destination.name == target.name and not (fncPath / destination.name).exists():
            outsideTarget = fncPath / "outside-target"
            outsideTarget.mkdir()
            try:
                os.symlink(outsideTarget, fncPath / destination.name, target_is_directory=True)
            except OSError:
                pytest.skip("Symbolic links are not supported on this platform")
        return realRename(
            source,
            destination,
            sourceDirFd=sourceDirFd,
            targetDirFd=targetDirFd,
        )

    with monkeypatch.context() as mp:
        mp.setattr("umbraedit.core.project.renameNoReplaceBetween", replaceTarget)
        assert project.saveProjectAs(target, "Project Copy") is False

    assert target.is_symlink()
    assert list(target.resolve().iterdir()) == []


@pytest.mark.core
def testImageImport_SaveAsReportsAllRollbackFailures(
    monkeypatch: pytest.MonkeyPatch,
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that rollback failures are all reported to the user."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    target = fncPath / "existing-target"
    target.mkdir()
    realRename = renameNoReplaceBetween

    def replaceTarget(
        source: Path,
        destination: Path,
        *,
        sourceDirFd: int | None = None,
        targetDirFd: int | None = None,
    ) -> bool:
        if destination.name == target.name and not (fncPath / destination.name).exists():
            outsideTarget = fncPath / "outside-target"
            outsideTarget.mkdir()
            try:
                os.symlink(outsideTarget, fncPath / destination.name, target_is_directory=True)
            except OSError:
                pytest.skip("Symbolic links are not supported on this platform")
        return realRename(
            source,
            destination,
            sourceDirFd=sourceDirFd,
            targetDirFd=targetDirFd,
        )

    def failCleanup(*args, **kwargs):
        raise OSError("Cleanup failed")

    with monkeypatch.context() as mp:
        mp.setattr("umbraedit.core.project.renameNoReplaceBetween", replaceTarget)
        mp.setattr("umbraedit.core.project.removeTreeIfOwned", failCleanup)
        assert project.saveProjectAs(target, "Project Copy") is False

    alertText = "\n".join(SHARED.lastAlert)
    assert "The incomplete destination could not be removed." in alertText
    assert "The previous target project folder is preserved at:" in alertText

    if target.is_symlink():
        target.unlink()
    for path in fncPath.glob(".umbraedit-stage-*"):
        shutil.rmtree(path)
    for path in fncPath.glob(".umbraedit-saveas-*"):
        shutil.rmtree(path)


@pytest.mark.core
def testImageImport_SaveAsDoesNotRestoreReplacedBackup(
    monkeypatch: pytest.MonkeyPatch,
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that rollback never moves a replaced backup directory."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    target = fncPath / "existing-target"
    target.mkdir()
    realRename = renameNoReplaceBetween

    def replaceBackup(
        source: Path,
        destination: Path,
        *,
        sourceDirFd: int | None = None,
        targetDirFd: int | None = None,
    ) -> bool:
        if source.name == target.name:
            result = realRename(
                source,
                destination,
                sourceDirFd=sourceDirFd,
                targetDirFd=targetDirFd,
            )
            backupPath = fncPath / destination.name
            backupPath.rmdir()
            backupPath.mkdir()
            (backupPath / "foreign.txt").write_text("foreign", encoding="utf-8")
            return result
        if destination.name == target.name:
            raise OSError("Publication failed")
        return realRename(
            source,
            destination,
            sourceDirFd=sourceDirFd,
            targetDirFd=targetDirFd,
        )

    with monkeypatch.context() as mp:
        mp.setattr("umbraedit.core.project.renameNoReplaceBetween", replaceBackup)
        assert project.saveProjectAs(target, "Project Copy") is False

    assert not target.exists()
    backups = list(fncPath.glob(".umbraedit-saveas-*"))
    assert len(backups) == 1
    assert (backups[0] / "foreign.txt").read_text(encoding="utf-8") == "foreign"
    for path in fncPath.glob(".umbraedit-stage-*"):
        shutil.rmtree(path)
    shutil.rmtree(backups[0])


@pytest.mark.core
def testImageImport_SaveAsPreservesReplacedPublishedBackup(
    monkeypatch: pytest.MonkeyPatch,
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that a replaced backup is preserved after successful publication."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    target = fncPath / "existing-target"
    target.mkdir()
    realRename = renameNoReplaceBetween

    def replaceBackup(
        source: Path,
        destination: Path,
        *,
        sourceDirFd: int | None = None,
        targetDirFd: int | None = None,
    ) -> bool:
        result = realRename(
            source,
            destination,
            sourceDirFd=sourceDirFd,
            targetDirFd=targetDirFd,
        )
        if destination.name == target.name and source.name != target.name:
            backups = list(fncPath.glob(".umbraedit-saveas-*"))
            assert len(backups) == 1
            backups[0].rmdir()
            backups[0].mkdir()
            (backups[0] / "foreign.txt").write_text("foreign", encoding="utf-8")
        return result

    with monkeypatch.context() as mp:
        mp.setattr("umbraedit.core.project.renameNoReplaceBetween", replaceBackup)
        assert project.saveProjectAs(target, "Project Copy") is True

    assert (target / nwFiles.PROJ_FILE).is_file()
    backups = list(fncPath.glob(".umbraedit-saveas-*"))
    assert len(backups) == 1
    assert (backups[0] / "foreign.txt").read_text(encoding="utf-8") == "foreign"
    assert "The previous target project folder is preserved at:" in "\n".join(SHARED.lastAlert)
    shutil.rmtree(backups[0])


@pytest.mark.core
def testImageImport_BackupAndSaveAsRejectSymlinkedContent(
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that linked document files are not copied into project copies."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    contentFile = projPath / "content" / f"{C.hSceneDoc}.md"
    outside = fncPath / "outside-content.md"
    outside.write_text("secret", encoding="utf-8")
    contentFile.unlink()
    try:
        os.symlink(outside, contentFile)
    except OSError:
        pytest.skip("Symbolic links are not supported on this platform")

    zipFile = fncPath / "project.zip"
    assert project.storage.zipIt(zipFile, time()) is False
    assert not zipFile.exists()

    newPath = fncPath / "project-copy"
    assert project.saveProjectAs(newPath, "Project Copy") is False
    assert not newPath.exists()


@pytest.mark.core
def testImageImport_BackupAndSaveAsRejectMalformedAssetFolder(
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that a non-directory asset folder is not silently ignored."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    assetPath = projPath / "assets"
    if assetPath.exists():
        shutil.rmtree(assetPath)
    assetPath.write_text("not a directory", encoding="utf-8")

    zipFile = fncPath / "project.zip"
    assert project.storage.zipIt(zipFile, time()) is False
    assert not zipFile.exists()

    newPath = fncPath / "project-copy"
    assert project.saveProjectAs(newPath, "Project Copy") is False
    assert SHARED.lastAlert[0] == "Failed to copy project image file."
    assert not newPath.exists()


@pytest.mark.core
def testImageImport_BackupRejectsSymlinkedMetadata(
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that linked project metadata is not copied into a backup."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    metaFile = projPath / "meta" / nwFiles.INDEX_FILE
    outside = fncPath / "outside-index.json"
    outside.write_text("secret", encoding="utf-8")
    metaFile.unlink()
    try:
        os.symlink(outside, metaFile)
    except OSError:
        pytest.skip("Symbolic links are not supported on this platform")

    zipFile = fncPath / "project.zip"
    assert project.storage.zipIt(zipFile, time()) is False
    assert not zipFile.exists()


@pytest.mark.core
def testImageImport_BackupDetectsReplacedAssetFolder(
    monkeypatch: pytest.MonkeyPatch,
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that replacing the asset folder during a backup is rejected."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    source = fncPath / "cover.png"
    _writeImage(source)
    importProjectImage(project, source)

    assetDir = projPath / "assets" / "img"
    movedAssetDir = projPath / "assets" / "img-original"
    outside = fncPath / "outside-assets"
    outside.mkdir()
    (outside / "cover.png").write_bytes(source.read_bytes())

    def replaceAssetFolder(
        zipObj,
        sourcePath,
        archivePath,
        expectedParent=None,
        expectedSourceIdentity=None,
    ):
        if archivePath.startswith("assets/img/") and not movedAssetDir.exists():
            assetDir.rename(movedAssetDir)
            try:
                os.symlink(outside, assetDir, target_is_directory=True)
            except OSError:
                movedAssetDir.rename(assetDir)
                pytest.skip("Symbolic links are not supported on this platform")
        return _addFileToZip(
            zipObj,
            sourcePath,
            archivePath,
            expectedParent,
            expectedSourceIdentity,
        )

    zipFile = fncPath / "project.zip"
    with monkeypatch.context() as mp:
        mp.setattr("umbraedit.core.storage._addFileToZip", replaceAssetFolder)
        assert project.storage.zipIt(zipFile, time()) is False

    assert not zipFile.exists()
    if assetDir.is_symlink():
        assetDir.unlink()
    if movedAssetDir.exists():
        movedAssetDir.rename(assetDir)


@pytest.mark.core
@pytest.mark.skipif(os.name != "nt", reason="Windows junction test")
def testImageImport_RejectsJunctionAssetFolder(
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that a Windows junction cannot redirect the asset folder."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    source = fncPath / "cover.png"
    _writeImage(source)
    outside = fncPath / "outside-junction"
    outside.mkdir()
    assetParent = projPath / "assets"
    assetParent.mkdir()
    junction = assetParent / "img"
    result = subprocess.run(
        ["cmd", "/c", "mklink", "/J", str(junction), str(outside)],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        pytest.skip("Could not create a Windows junction")

    with pytest.raises(ImageImportError) as exc:
        importProjectImage(project, source)
    assert exc.value.reason == ImageImportReason.WRITE_FAILED
    junction.rmdir()


@pytest.mark.core
def testImageImport_SaveAsSupportsLongTargetName(
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that Save As uses a short sibling name for its rollback copy."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    target = fncPath / ("t" * (220 if os.name != "nt" else 150))
    assert project.saveProjectAs(target, "Long Target") is True
    assert (target / nwFiles.PROJ_FILE).is_file()
    assert list(fncPath.glob(".umbraedit-saveas-*")) == []


@pytest.mark.core
@pytest.mark.skipif(os.name == "nt", reason="POSIX permission test")
def testImageImport_SaveAsRespectsUmask(
    mockGUI: MockGuiMain,
    projPath: Path,
    fncPath: Path,
    mockRnd: MockRnd,
):
    """Test that a new Save As target respects the process umask."""
    project = NWProject()
    mockRnd.reset()
    buildTestProject(project, projPath)

    oldUmask = os.umask(0o077)
    try:
        target = fncPath / "private-project"
        assert project.saveProjectAs(target, "Private Project") is True
    finally:
        os.umask(oldUmask)

    assert stat.S_IMODE(target.stat().st_mode) == 0o700
