# -*- coding: utf-8 -*-
"""
销售模块

该模块用于处理销售相关的路由和业务逻辑，包括获取销售记录和添加销售记录等功能。
"""

from fastapi import APIRouter, HTTPException
import uuid
from models import Sale
from csv_db import read_csv, write_csv, get_user_data
from config import SALES_FILE, INVENTORY_FILE, PURCHASES_FILE

# 创建路由实例
router = APIRouter()

# 获取用户的销售记录
@router.get("/sales/{username}")
def get_sales(username: str):
    """获取指定用户的销售记录
    
    Args:
        username: 用户名
    
    Returns:
        指定用户的所有销售记录
    """
    return get_user_data(SALES_FILE, username)

# 添加销售记录
@router.post("/sales")
def add_sale(sale: Sale):
    """添加销售记录
    
    Args:
        sale: 销售信息
    
    Returns:
        添加结果信息
    
    Raises:
        HTTPException: 存货不足或物品不存在时抛出
    """
    # 读取现有数据
    sales = read_csv(SALES_FILE)
    inventory = read_csv(INVENTORY_FILE)
    purchases = read_csv(PURCHASES_FILE)
    
    # 更新存货
    item_found = False
    item_index = -1
    for i, item in enumerate(inventory):
        if item["username"] == sale.username and item["item_name"] == sale.item_name:
            current_quantity = int(item["quantity"])
            if current_quantity < sale.quantity:
                raise HTTPException(status_code=400, detail="Insufficient inventory")
            # 更新存货数量
            new_quantity = current_quantity - sale.quantity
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
    
    if not item_found:
        raise HTTPException(status_code=400, detail="Item not found in inventory")
    
    # 计算成本和利润
    item_purchases = [p for p in purchases if p["username"] == sale.username and p["item_name"] == sale.item_name]
    if not item_purchases:
        raise HTTPException(status_code=400, detail="No purchase record found for this item")
    
    # 简单的加权平均成本计算
    total_cost = sum(float(p["price"]) * int(p["quantity"]) for p in item_purchases)
    total_quantity = sum(int(p["quantity"]) for p in item_purchases)
    avg_cost = total_cost / total_quantity if total_quantity > 0 else 0
    
    revenue = sale.price * sale.quantity
    cost = avg_cost * sale.quantity
    profit = revenue - cost
    
    # 生成唯一ID
    sale_id = str(uuid.uuid4())
    
    # 添加销售记录
    new_sale = {
        "id": sale_id,
        "username": sale.username,
        "sale_time": sale.sale_time,
        "customer": sale.customer,
        "item_name": sale.item_name,
        "quantity": str(sale.quantity),
        "price": str(sale.price),
        "cost": str(cost),
        "revenue": str(revenue),
        "profit": str(profit)
    }
    sales.append(new_sale)
    write_csv(SALES_FILE, sales, new_sale.keys())
    
    # 更新存货文件
    if inventory:
        write_csv(INVENTORY_FILE, inventory, inventory[0].keys())
    else:
        # 如果inventory为空，创建一个空文件，不写入任何记录
        with open(INVENTORY_FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["id", "username", "item_name", "quantity", "price"])
            writer.writeheader()
    
    return {"message": "Sale added successfully", "id": sale_id, "profit": profit}