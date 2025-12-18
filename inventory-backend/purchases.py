# -*- coding: utf-8 -*-
"""
进货模块

该模块用于处理进货相关的路由和业务逻辑，包括获取进货记录和添加进货记录等功能。
"""

from fastapi import APIRouter
import uuid
from models import Purchase
from csv_db import read_csv, write_csv, get_user_data
from config import PURCHASES_FILE, INVENTORY_FILE

# 创建路由实例
router = APIRouter()

# 获取用户的进货记录
@router.get("/purchases/{username}")
def get_purchases(username: str):
    """获取指定用户的进货记录
    
    Args:
        username: 用户名
    
    Returns:
        指定用户的所有进货记录
    """
    return get_user_data(PURCHASES_FILE, username)

# 添加进货记录
@router.post("/purchases")
def add_purchase(purchase: Purchase):
    """添加进货记录
    
    Args:
        purchase: 进货信息
    
    Returns:
        添加结果信息
    """
    # 读取现有数据
    purchases = read_csv(PURCHASES_FILE)
    inventory = read_csv(INVENTORY_FILE)
    
    # 生成唯一ID
    purchase_id = str(uuid.uuid4())
    
    # 添加进货记录
    new_purchase = {
        "id": purchase_id,
        "username": purchase.username,
        "item_name": purchase.item_name,
        "price": str(purchase.price),
        "quantity": str(purchase.quantity),
        "purchase_time": purchase.purchase_time
    }
    purchases.append(new_purchase)
    write_csv(PURCHASES_FILE, purchases, new_purchase.keys())
    
    # 更新存货
    item_found = False
    for i, item in enumerate(inventory):
        if item["username"] == purchase.username and item["item_name"] == purchase.item_name:
            inventory[i]["quantity"] = str(int(item["quantity"]) + purchase.quantity)
            item_found = True
            break
    
    if not item_found:
        new_item = {
            "id": str(uuid.uuid4()),
            "username": purchase.username,
            "item_name": purchase.item_name,
            "quantity": str(purchase.quantity),
            "price": str(purchase.price)
        }
        inventory.append(new_item)
    
    write_csv(INVENTORY_FILE, inventory, inventory[0].keys() if inventory else new_item.keys())
    
    return {"message": "Purchase added successfully", "id": purchase_id}