# -*- coding: utf-8 -*-
"""
配置模块

该模块用于存储应用程序的配置信息，包括CORS设置和数据文件路径等。
"""

from fastapi.middleware.cors import CORSMiddleware

# FastAPI应用实例配置
def configure_cors(app):
    """配置CORS中间件，允许跨域请求
    
    Args:
        app: FastAPI应用实例
    """
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # 允许所有来源，生产环境中应限制为特定域名
        allow_credentials=True,
        allow_methods=["*"],  # 允许所有HTTP方法
        allow_headers=["*"],  # 允许所有HTTP头
    )

# 数据文件路径
USERS_FILE = "users.csv"  # 用户数据存储文件
PURCHASES_FILE = "purchases.csv"  # 进货记录存储文件
SALES_FILE = "sales.csv"  # 销售记录存储文件
INVENTORY_FILE = "inventory.csv"  # 存货记录存储文件
ADJUSTMENTS_FILE = "adjustments.csv"  # 调整记录存储文件