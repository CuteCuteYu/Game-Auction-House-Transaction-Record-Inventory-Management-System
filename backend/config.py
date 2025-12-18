# -*- coding: utf-8 -*-
"""
配置模块

该模块用于存储应用程序的配置信息，包括CORS设置、JWT配置和文件路径等。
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

# JWT配置
SECRET_KEY = "your-secret-key"  # 在生产环境中应该使用环境变量
ALGORITHM = "HS256"  # JWT签名算法
ACCESS_TOKEN_EXPIRE_MINUTES = 30  # 访问令牌过期时间（分钟）

# CSV文件路径
USERS_CSV = "users.csv"  # 用户数据存储文件