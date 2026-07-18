#!/usr/bin/env python3
"""Break-glass administrator password reset with hidden terminal input."""

import argparse
from getpass import getpass
from pathlib import Path
import sys


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.models import AuthSession, PasswordResetRequest  # noqa: E402, F401
from app.models.database import Base, SessionLocal, engine  # noqa: E402
from app.models.user import User  # noqa: E402
from app.services.user_service import UserService  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(
        description="安全重置现有启用管理员的密码（密码不会出现在命令参数中）"
    )
    parser.add_argument("--username", help="管理员用户名；省略时在终端输入")
    args = parser.parse_args()
    username = (args.username or input("管理员用户名：")).strip()
    if not username:
        print("未提供管理员用户名。", file=sys.stderr)
        return 2

    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        user = db.query(User).filter(User.username == username).first()
        if not user or not user.is_admin or not user.is_active:
            print("找不到匹配的启用管理员，未进行任何修改。", file=sys.stderr)
            return 3

        first = getpass("输入新密码（至少 12 个字符）：")
        second = getpass("再次输入新密码：")
        if first != second:
            print("两次输入不一致，未进行任何修改。", file=sys.stderr)
            return 4
        try:
            UserService(db).reset_password_by_admin(user.id, first)
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            return 5

    print(f"管理员 {username} 的密码已重置，所有旧会话均已撤销。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
