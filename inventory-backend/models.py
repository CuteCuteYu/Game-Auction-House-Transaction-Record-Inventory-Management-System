# -*- coding: utf-8 -*-
"""
模型模块

该模块用于定义应用程序的数据模型，包括请求和响应的Pydantic模型。
"""

from pydantic import BaseModel

# 用户模型
class User(BaseModel):
    """用户模型
    
    Attributes:
        username: 用户名
        password: 密码
    """
    username: str
    password: str

# 登录响应模型
class LoginResponse(BaseModel):
    """登录响应模型
    
    Attributes:
        username: 用户名
        message: 登录结果消息
    """
    username: str
    message: str

# 进货模型
class Purchase(BaseModel):
    """进货模型
    
    Attributes:
        username: 用户名
        item_name: 物品名称
        price: 价格
        quantity: 数量
        purchase_time: 进货时间
    """
    username: str
    item_name: str
    price: float
    quantity: int
    purchase_time: str

# 销售模型
class Sale(BaseModel):
    """销售模型
    
    Attributes:
        username: 用户名
        sale_time: 销售时间
        customer: 客户名称
        item_name: 物品名称
        quantity: 数量
        price: 价格
    """
    username: str
    sale_time: str
    customer: str
    item_name: str
    quantity: int
    price: float

# 存货调整模型
class InventoryAdjustment(BaseModel):
    """存货调整模型
    
    Attributes:
        username: 用户名
        item_name: 物品名称
        quantity: 调整数量
        reason: 调整原因
        adjustment_time: 调整时间
    """
    username: str
    item_name: str
    quantity: int
    reason: str
    adjustment_time: str