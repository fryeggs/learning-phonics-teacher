#!/usr/bin/env python3
"""Legacy-compatible administrator creator with no embedded credentials."""

import argparse
from getpass import getpass
from pathlib import Path
import sys


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.models.database import Base, SessionLocal, engine  # noqa: E402
from app.schemas.user import UserCreate  # noqa: E402
from app.services.user_service import UserService  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="创建管理员（密码使用终端隐藏输入）")
    parser.add_argument("--username", required=True)
    parser.add_argument("--email", required=True)
    parser.add_argument("--full-name", default="Administrator")
    args = parser.parse_args()
    password = getpass("输入新管理员密码（至少 12 个字符）：")
    confirmation = getpass("再次输入密码：")
    if password != confirmation:
        print("两次输入不一致，未创建账号。", file=sys.stderr)
        return 2

    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        service = UserService(db)
        try:
            user = service.create_user(
                UserCreate(
                    username=args.username,
                    email=args.email,
                    full_name=args.full_name,
                    password=password,
                )
            )
        except (ValueError, TypeError) as exc:
            print(str(exc), file=sys.stderr)
            return 3
        user.is_admin = True
        db.commit()
    print(f"管理员 {args.username} 已创建。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
