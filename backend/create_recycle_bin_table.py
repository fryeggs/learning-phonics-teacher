#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建回收站表的数据库迁移脚本
"""

import sys
import os

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.dirname(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from app.models.database import engine, Base
from app.models.recycle_bin import RecycleBin

def create_recycle_bin_table():
    """创建回收站表"""
    try:
        print("正在创建回收站表...")
        
        # 创建表
        RecycleBin.__table__.create(engine, checkfirst=True)
        
        print("✅ 回收站表创建成功！")
        
    except Exception as e:
        print(f"❌ 创建回收站表失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = create_recycle_bin_table()
    if success:
        print("数据库迁移完成")
    else:
        print("数据库迁移失败")
        sys.exit(1)
