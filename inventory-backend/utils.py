# -*- coding: utf-8 -*-
"""
工具模块

该模块用于存储应用程序的辅助函数，包括用户认证等功能。
"""

from csv_db import read_csv
from config import USERS_FILE

# 用户认证（简单实现，实际应用应使用更安全的方式）
def authenticate_user(username: str, password: str):
    """验证用户身份
    
    Args:
        username: 用户名
        password: 密码
    
    Returns:
        用户是否认证成功
    """
    users = read_csv(USERS_FILE)
    for user in users:
        if user["username"] == username and user["password"] == password:
            return True
    return False