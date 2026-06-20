#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FastAPI服务器启动脚本
解决模块导入问题
"""

import sys
import os
import uvicorn

# 添加app目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

if __name__ == "__main__":
    # 启动FastAPI服务器
    uvicorn.run(
        "app.main:app",  # 应用模块和实例
        host="127.0.0.1",  # 监听地址
        port=8000,  # 监听端口
        reload=True,  # 开发模式，代码变更时自动重载
        reload_dirs=["app"]  # 监控的目录
    )
