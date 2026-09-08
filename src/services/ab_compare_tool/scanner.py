import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

from .archive_utils import detect_archive_kind, extract_archive


@dataclass
class FileEntry:
    virtual_path: str
    actual_path: Path
    size: int
    from_archive: bool
    parent_archive: Optional[str] = None


def _normalize_path(path_text: str) -> str:
    return path_text.replace("\\", "/").lstrip("/")


def scan_directory(
    root_dir: Path,
    temp_extract_root: Path,
    extract_archives: bool,
    errors: List[str],
    max_archive_depth: int = 5,
    progress_callback: Any = None,
    label: str = "",
) -> Dict[str, FileEntry]:
    entries: Dict[str, FileEntry] = {}
    root_dir = root_dir.resolve()
    temp_extract_root.mkdir(parents=True, exist_ok=True)
    _scan_label = str(label or root_dir.name)

    def _report() -> None:
        if progress_callback:
            progress_callback(
                "scanning",
                f"扫描 {_scan_label}: 已发现 {len(entries)} 个文件...",
                len(entries),
                0,
            )

    def _walk(
        current_dir: Path,
        virtual_prefix: str,
        in_archive: bool,
        parent_archive: Optional[str],
        archive_depth: int,
    ) -> None:
        try:
            children = sorted(current_dir.iterdir(), key=lambda p: p.name.lower())
        except Exception as exc:
            errors.append(f"cannot read directory {current_dir}: {exc}")
            return

        for child in children:
            child_virtual = _normalize_path(f"{virtual_prefix}{child.name}")

            if child.is_symlink():
                # Skip symlink to avoid loops and external references.
                continue

            if child.is_dir():
                _walk(
                    current_dir=child,
                    virtual_prefix=f"{child_virtual}/",
                    in_archive=in_archive,
                    parent_archive=parent_archive,
                    archive_depth=archive_depth,
                )
                continue

            if not child.is_file():
                continue

            try:
                size = child.stat().st_size
            except Exception as exc:
                errors.append(f"cannot stat file {child}: {exc}")
                continue

            entries[child_virtual] = FileEntry(
                virtual_path=child_virtual,
                actual_path=child,
                size=size,
                from_archive=in_archive,
                parent_archive=parent_archive,
            )

            # Report progress every 10 files during scanning to keep the UI responsive.
            if progress_callback and len(entries) % 10 == 0:
                _report()

            if not extract_archives:
                continue

            if archive_depth >= max_archive_depth:
                continue

            archive_kind = detect_archive_kind(child.name)
            if archive_kind is None:
                continue

            hash_key = hashlib.md5(f"{child_virtual}|{child}".encode("utf-8")).hexdigest()
            extract_dir = temp_extract_root / hash_key

            ok, msg = extract_archive(child, extract_dir)
            if not ok:
                errors.append(f"extract failed [{child_virtual}] {msg}")
                continue

            archive_virtual_prefix = f"{child_virtual}!/"
            parent_tag = child_virtual if not in_archive else parent_archive
            _walk(
                current_dir=extract_dir,
                virtual_prefix=archive_virtual_prefix,
                in_archive=True,
                parent_archive=parent_tag,
                archive_depth=archive_depth + 1,
            )

    _walk(
        current_dir=root_dir,
        virtual_prefix="",
        in_archive=False,
        parent_archive=None,
        archive_depth=0,
    )
    # Final report for scanning phase.
    if progress_callback:
        _report()
    return entries
