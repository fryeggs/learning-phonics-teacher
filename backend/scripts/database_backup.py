#!/usr/bin/env python3
"""Verified online backup and guarded restore for the local SQLite database."""

import argparse
from datetime import datetime, timezone
import os
from pathlib import Path
import sqlite3
from typing import Optional


def integrity_check(database: Path) -> str:
    connection = sqlite3.connect(f"file:{Path(database)}?mode=ro", uri=True)
    try:
        return str(connection.execute("PRAGMA integrity_check").fetchone()[0])
    finally:
        connection.close()


def create_backup(database: Path, backup_dir: Path) -> Path:
    source = Path(database)
    if not source.is_file():
        raise FileNotFoundError(f"数据库不存在：{source}")
    destination_dir = Path(backup_dir)
    destination_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    destination = destination_dir / f"{source.stem}-{timestamp}.db"

    source_connection = sqlite3.connect(source)
    destination_connection = sqlite3.connect(destination)
    try:
        source_connection.backup(destination_connection)
    finally:
        destination_connection.close()
        source_connection.close()
    if integrity_check(destination) != "ok":
        destination.unlink(missing_ok=True)
        raise RuntimeError("备份数据库完整性检查失败")
    return destination


def restore_database(
    backup: Path,
    database: Path,
    backup_dir: Path,
    *,
    application_stopped: bool,
) -> Optional[Path]:
    if not application_stopped:
        raise RuntimeError("恢复数据库前必须确认应用已经停止")
    source = Path(backup)
    if not source.is_file() or integrity_check(source) != "ok":
        raise RuntimeError("待恢复备份不存在或完整性检查失败")

    target = Path(database)
    target.parent.mkdir(parents=True, exist_ok=True)
    pre_restore = create_backup(target, backup_dir) if target.exists() else None
    temporary = target.with_suffix(target.suffix + ".restore-tmp")
    temporary.unlink(missing_ok=True)

    source_connection = sqlite3.connect(f"file:{source}?mode=ro", uri=True)
    target_connection = sqlite3.connect(temporary)
    try:
        source_connection.backup(target_connection)
    finally:
        target_connection.close()
        source_connection.close()
    if integrity_check(temporary) != "ok":
        temporary.unlink(missing_ok=True)
        raise RuntimeError("恢复后的临时数据库完整性检查失败")
    os.replace(temporary, target)
    return pre_restore


def main() -> int:
    parser = argparse.ArgumentParser(description="自然拼读项目 SQLite 备份与恢复")
    subparsers = parser.add_subparsers(dest="command", required=True)
    backup_parser = subparsers.add_parser("backup", help="在线创建并校验备份")
    backup_parser.add_argument("--database", type=Path, required=True)
    backup_parser.add_argument("--backup-dir", type=Path, required=True)
    restore_parser = subparsers.add_parser("restore", help="校验并恢复备份")
    restore_parser.add_argument("--backup", type=Path, required=True)
    restore_parser.add_argument("--database", type=Path, required=True)
    restore_parser.add_argument("--backup-dir", type=Path, required=True)
    restore_parser.add_argument("--confirm-application-stopped", action="store_true")
    args = parser.parse_args()

    if args.command == "backup":
        path = create_backup(args.database, args.backup_dir)
        print(f"备份完成并通过完整性检查：{path}")
        return 0
    pre_restore = restore_database(
        args.backup,
        args.database,
        args.backup_dir,
        application_stopped=args.confirm_application_stopped,
    )
    print(f"恢复完成并通过完整性检查；恢复前备份：{pre_restore or '无'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
