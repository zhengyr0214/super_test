import gzip
import os
import shutil
import tarfile
import zipfile
from pathlib import Path
from typing import Optional, Tuple

try:
    import py7zr  # type: ignore
except Exception:
    py7zr = None

try:
    import rarfile  # type: ignore
except Exception:
    rarfile = None


def detect_archive_kind(file_name: str) -> Optional[str]:
    name = file_name.lower()
    if name.endswith(".tar.gz") or name.endswith(".tgz"):
        return "tar"
    if name.endswith(".tar.bz2") or name.endswith(".tbz2"):
        return "tar"
    if name.endswith(".tar.xz") or name.endswith(".txz"):
        return "tar"
    if name.endswith(".tar"):
        return "tar"
    if name.endswith(".zip"):
        return "zip"
    if name.endswith(".7z"):
        return "7z"
    if name.endswith(".rar"):
        return "rar"
    if name.endswith(".gz"):
        return "gz"
    return None


def _is_within_directory(base_dir: Path, target: Path) -> bool:
    base_abs = base_dir.resolve()
    target_abs = target.resolve()
    return str(target_abs).startswith(str(base_abs))


def _safe_join(base_dir: Path, member_name: str) -> Path:
    member_name = member_name.replace("\\", "/")
    target = (base_dir / member_name).resolve()
    if not _is_within_directory(base_dir, target):
        raise ValueError(f"unsafe archive member path: {member_name}")
    return target


def _extract_zip(src: Path, dest: Path) -> None:
    with zipfile.ZipFile(src) as zf:
        for member in zf.infolist():
            target = _safe_join(dest, member.filename)
            if member.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(member, "r") as fsrc, open(target, "wb") as fdst:
                shutil.copyfileobj(fsrc, fdst)


def _extract_tar(src: Path, dest: Path) -> None:
    with tarfile.open(src, "r:*") as tf:
        for member in tf.getmembers():
            target = _safe_join(dest, member.name)
            if member.isdir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            if member.issym() or member.islnk():
                # Ignore links for safety.
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            extracted = tf.extractfile(member)
            if extracted is None:
                continue
            with extracted, open(target, "wb") as fdst:
                shutil.copyfileobj(extracted, fdst)


def _extract_gz(src: Path, dest: Path) -> None:
    output_name = src.name[:-3] if src.name.lower().endswith(".gz") else f"{src.name}.out"
    target = _safe_join(dest, output_name)
    target.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(src, "rb") as fsrc, open(target, "wb") as fdst:
        shutil.copyfileobj(fsrc, fdst)


def _extract_7z(src: Path, dest: Path) -> None:
    if py7zr is None:
        raise RuntimeError("py7zr is not installed")
    with py7zr.SevenZipFile(src, mode="r") as zf:
        zf.extractall(path=str(dest))


def _extract_rar(src: Path, dest: Path) -> None:
    if rarfile is None:
        raise RuntimeError("rarfile is not installed")
    with rarfile.RarFile(src) as rf:
        rf.extractall(path=str(dest))


def extract_archive(src: Path, dest: Path) -> Tuple[bool, str]:
    kind = detect_archive_kind(src.name)
    if kind is None:
        return False, "not an archive"
    dest.mkdir(parents=True, exist_ok=True)
    try:
        if kind == "zip":
            _extract_zip(src, dest)
        elif kind == "tar":
            _extract_tar(src, dest)
        elif kind == "gz":
            _extract_gz(src, dest)
        elif kind == "7z":
            _extract_7z(src, dest)
        elif kind == "rar":
            _extract_rar(src, dest)
        else:
            return False, f"unsupported archive type: {kind}"
        return True, "ok"
    except Exception as exc:
        return False, str(exc)
