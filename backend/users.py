# -*- coding: utf-8 -*-
"""
用户模块

该模块用于处理用户相关的路由和业务逻辑，包括用户注册和登录功能。
"""

from fastapi import APIRouter, HTTPException
from datetime import timedelta
from config import ACCESS_TOKEN_EXPIRE_MINUTES
from models import UserCreate, UserLogin, User, Token
from utils import (
    get_user_by_email,
    get_user_by_username,
    get_next_user_id,
    hash_password,
    verify_password,
    create_access_token
)
import csv
from datetime import datetime
from config import USERS_CSV

# 创建路由实例
router = APIRouter()

# 用户注册接口
@router.post("/register", response_model=User)
async def register(user: UserCreate):
    """用户注册接口
    
    Args:
        user: 用户注册请求数据
    
    Returns:
        注册成功的用户信息
    
    Raises:
        HTTPException: 邮箱或用户名已存在时抛出
    """
    # 检查邮箱是否已存在
    if get_user_by_email(user.email):
        raise HTTPException(status_code=400, detail="邮箱已被注册")
    
    # 检查用户名是否已存在
    if get_user_by_username(user.username):
        raise HTTPException(status_code=400, detail="用户名已被使用")
    
    # 创建新用户
    user_id = get_next_user_id()
    password_hash = hash_password(user.password)
    created_at = datetime.now().isoformat()
    
    # 保存到CSV文件
    with open(USERS_CSV, "a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([user_id, user.username, user.email, password_hash, created_at])
    
    return {
        "id": user_id,
        "username": user.username,
        "email": user.email,
        "created_at": datetime.fromisoformat(created_at)
    }

# 用户登录接口
@router.post("/login", response_model=Token)
async def login(user: UserLogin):
    """用户登录接口
    
    Args:
        user: 用户登录请求数据
    
    Returns:
        包含访问令牌和用户信息的响应
    
    Raises:
        HTTPException: 邮箱或密码错误时抛出
    """
    # 验证用户
    db_user = get_user_by_email(user.email)
    if not db_user or not verify_password(user.password, db_user["password_hash"]):
        raise HTTPException(status_code=401, detail="邮箱或密码错误")
    
    # 创建访问令牌
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(db_user["id"])}, expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": db_user["id"],
            "username": db_user["username"],
            "email": db_user["email"],
            "created_at": db_user["created_at"]
        }
    }