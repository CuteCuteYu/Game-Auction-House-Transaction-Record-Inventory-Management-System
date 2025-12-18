# -*- coding: utf-8 -*-
"""
模型模块

该模块用于定义应用程序的数据模型，包括请求和响应的Pydantic模型。
"""

from pydantic import BaseModel, EmailStr
from datetime import datetime

# 用户注册请求模型
class UserCreate(BaseModel):
    """用户注册请求模型
    
    Attributes:
        username: 用户名
        email: 邮箱地址
        password: 密码
    """
    username: str
    email: EmailStr
    password: str

# 用户登录请求模型
class UserLogin(BaseModel):
    """用户登录请求模型
    
    Attributes:
        email: 邮箱地址
        password: 密码
    """
    email: EmailStr
    password: str

# 用户响应模型
class User(BaseModel):
    """用户响应模型
    
    Attributes:
        id: 用户ID
        username: 用户名
        email: 邮箱地址
        created_at: 创建时间
    """
    id: int
    username: str
    email: str
    created_at: datetime

# 令牌响应模型
class Token(BaseModel):
    """令牌响应模型
    
    Attributes:
        access_token: 访问令牌
        token_type: 令牌类型
        user: 用户信息
    """
    access_token: str
    token_type: str
    user: User