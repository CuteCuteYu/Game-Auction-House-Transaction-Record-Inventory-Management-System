# -*- coding: utf-8 -*-
"""
利润分析模块

该模块用于处理利润分析相关的路由和业务逻辑，包括计算总利润、按商品利润分析等功能。
"""

from fastapi import APIRouter
from csv_db import get_user_data
from config import SALES_FILE

# 创建路由实例
router = APIRouter()

# 利润分析接口
@router.get("/profit-analysis/{username}")
def get_profit_analysis(username: str):
    """获取指定用户的利润分析数据
    
    Args:
        username: 用户名
    
    Returns:
        利润分析数据，包括总收入、总成本、总利润和按商品分组的利润
    """
    sales = get_user_data(SALES_FILE, username)
    
    total_revenue = sum(float(sale["revenue"]) for sale in sales)
    total_cost = sum(float(sale["cost"]) for sale in sales)
    total_profit = sum(float(sale["profit"]) for sale in sales)
    
    # 按物品分组的利润
    item_profit = {}
    for sale in sales:
        item = sale["item_name"]
        if item not in item_profit:
            item_profit[item] = 0
        item_profit[item] += float(sale["profit"])
    
    return {
        "total_revenue": total_revenue,
        "total_cost": total_cost,
        "total_profit": total_profit,
        "item_profit": item_profit,
        "sales_count": len(sales)
    }