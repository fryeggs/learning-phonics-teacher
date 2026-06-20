import importlib.util
from pathlib import Path
import sqlite3

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def load_backup_module():
    script = PROJECT_ROOT / "backend" / "scripts" / "database_backup.py"
    assert script.exists()
    spec = importlib.util.spec_from_file_location("database_backup", script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def make_database(path: Path, value: str):
    connection = sqlite3.connect(path)
    connection.execute("create table sample (value text not null)")
    connection.execute("insert into sample(value) values (?)", (value,))
    connection.commit()
    connection.close()


def read_value(path: Path) -> str:
    connection = sqlite3.connect(path)
    value = connection.execute("select value from sample").fetchone()[0]
    connection.close()
    return value


def test_online_backup_and_guarded_restore_rehearsal(tmp_path):
    module = load_backup_module()
    source = tmp_path / "source.db"
    backup_dir = tmp_path / "backups"
    restore_target = tmp_path / "restore.db"
    make_database(source, "original")
    make_database(restore_target, "replace-me")

    backup = module.create_backup(source, backup_dir)
    assert backup.exists()
    assert module.integrity_check(backup) == "ok"
    assert read_value(backup) == "original"

    with pytest.raises(RuntimeError, match="停止"):
        module.restore_database(backup, restore_target, backup_dir, application_stopped=False)

    pre_restore = module.restore_database(
        backup,
        restore_target,
        backup_dir,
        application_stopped=True,
    )
    assert pre_restore.exists()
    assert read_value(pre_restore) == "replace-me"
    assert read_value(restore_target) == "original"
    assert module.integrity_check(restore_target) == "ok"
