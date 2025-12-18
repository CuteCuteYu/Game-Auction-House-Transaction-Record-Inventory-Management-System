# -*- coding: utf-8 -*-
"""
存货模块

该模块用于处理存货相关的路由和业务逻辑，包括获取存货记录、调整存货数量和获取调整记录等功能。
"""

from fastapi import APIRouter
import uuid
from models import InventoryAdjustment
from csv_db import read_csv, write_csv, get_user_data
from config import INVENTORY_FILE, ADJUSTMENTS_FILE

# 创建路由实例
router = APIRouter()

# 获取用户的存货记录
@router.get("/inventory/{username}")
def get_inventory(username: str):
    """获取指定用户的存货记录
    
    Args:
        username: 用户名
    
    Returns:
        指定用户的所有存货记录
    """
    return get_user_data(INVENTORY_FILE, username)

# 调整存货数量
@router.post("/inventory/adjust")
def adjust_inventory(adjustment: InventoryAdjustment):
    """调整存货数量
    
    Args:
        adjustment: 存货调整信息
    
    Returns:
        调整结果信息
    """
    # 读取现有数据
    inventory = read_csv(INVENTORY_FILE)
    adjustments = read_csv(ADJUSTMENTS_FILE)
    
    # 检查并更新存货
    item_found = False
    item_index = -1
    for i, item in enumerate(inventory):
        if item["username"] == adjustment.username and item["item_name"] == adjustment.item_name:
            # 更新存货数量
            new_quantity = int(item["quantity"]) + adjustment.quantity
            if new_quantity <= 0:
                # 如果数量为0或负数，标记要删除
                item_index = i
            else:
                # 否则更新数量
                inventory[i]["quantity"] = str(new_quantity)
            item_found = True
            break
    
    # 如果需要删除物品
    if item_found and item_index != -1:
        inventory.pop(item_index)
    elif not item_found and adjustment.quantity > 0:
        # 如果物品不存在且调整数量为正，创建新物品
        new_item = {
            "id": str(uuid.uuid4()),
            "username": adjustment.username,
            "item_name": adjustment.item_name,
            "quantity": str(adjustment.quantity),
            "price": "0"
        }
        inventory.append(new_item)
    
    # 记录调整
    adjustment_id = str(uuid.uuid4())
    new_adjustment = {
        "id": adjustment_id,
        "username": adjustment.username,
        "item_name": adjustment.item_name,
        "quantity": str(adjustment.quantity),
        "reason": adjustment.reason,
        "adjustment_time": adjustment.adjustment_time
    }
    adjustments.append(new_adjustment)
    
    # 写入数据
    if inventory:
        write_csv(INVENTORY_FILE, inventory, inventory[0].keys())
    else:
        # 如果inventory为空，创建一个空文件，不写入任何记录
        with open(INVENTORY_FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["id", "username", "item_name", "quantity", "price"])
            writer.writeheader()
    write_csv(ADJUSTMENTS_FILE, adjustments, new_adjustment.keys())
    
    return {"message": "Inventory adjusted successfully", "id": adjustment_id}

# 获取存货调整记录
@router.get("/inventory/adjustments/{username}")
def get_adjustments(username: str):
    """获取指定用户的存货调整记录
    
    Args:
        username: 用户名
    
    Returns:
        指定用户的所有存货调整记录
    """
    return get_user_data(ADJUSTMENTS_FILE, username)