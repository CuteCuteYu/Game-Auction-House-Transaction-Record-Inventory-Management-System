# -*- coding: utf-8 -*-
"""
工具模块

该模块用于存储应用程序的辅助函数，包括用户管理、密码处理和JWT令牌生成等功能。
"""

import csv
import os
import hashlib
from datetime import datetime, timedelta
from jose import jwt
from config import USERS_CSV, SECRET_KEY, ALGORITHM

# 确保CSV文件存在并创建必要的字段
def initialize_csv():
    """初始化CSV文件，如果文件不存在则创建
    
    创建用户CSV文件并添加必要的表头
    """
    if not os.path.exists(USERS_CSV):
        with open(USERS_CSV, "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["id", "username", "email", "password_hash", "created_at"])

# 获取指定邮箱的用户信息
def get_user_by_email(email: str):
    """根据邮箱地址获取用户信息
    
    Args:
        email: 邮箱地址
    
    Returns:
        用户信息字典，如果不存在则返回None
    """
    with open(USERS_CSV, "r", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            if row["email"] == email:
                return {
                    "id": int(row["id"]),
                    "username": row["username"],
                    "email": row["email"],
                    "password_hash": row["password_hash"],
                    "created_at": datetime.fromisoformat(row["created_at"])
                }
    return None

# 获取指定用户名的用户信息
def get_user_by_username(username: str):
    """根据用户名获取用户信息
    
    Args:
        username: 用户名
    
    Returns:
        用户信息字典，如果不存在则返回None
    """
    with open(USERS_CSV, "r", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            if row["username"] == username:
                return {
                    "id": int(row["id"]),
                    "username": row["username"],
                    "email": row["email"],
                    "password_hash": row["password_hash"],
                    "created_at": datetime.fromisoformat(row["created_at"])
                }
    return None

# 获取下一个用户ID
def get_next_user_id():
    """获取下一个可用的用户ID
    
    Returns:
        下一个用户ID（整数）
    """
    try:
        with open(USERS_CSV, "r", newline="") as file:
            reader = csv.DictReader(file)
            ids = [int(row["id"]) for row in reader]
            return max(ids) + 1 if ids else 1
    except:
        return 1

# 密码哈希处理
def hash_password(password: str) -> str:
    """对密码进行哈希处理
    
    Args:
        password: 明文密码
    
    Returns:
        哈希后的密码
    """
    return hashlib.sha256(password.encode()).hexdigest()

# 验证密码
def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码是否正确
    
    Args:
        plain_password: 明文密码
        hashed_password: 哈希后的密码
    
    Returns:
        密码是否匹配
    """
    return hash_password(plain_password) == hashed_password

# 创建访问令牌
def create_access_token(data: dict, expires_delta: timedelta | None = None):
    """创建JWT访问令牌
    
    Args:
        data: 要包含在令牌中的数据
        expires_delta: 令牌过期时间
    
    Returns:
        生成的JWT令牌
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt