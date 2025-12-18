# -*- coding: utf-8 -*-
"""
报表模块

该模块用于处理报表导出和数据清空相关的路由和业务逻辑，包括生成HTML报表和清空指定用户的数据等功能。
"""

from fastapi import APIRouter, HTTPException, Response
from datetime import datetime
from csv_db import read_csv, write_csv, get_user_data
from config import (
    PURCHASES_FILE, SALES_FILE, INVENTORY_FILE, ADJUSTMENTS_FILE
)

# 创建路由实例
router = APIRouter()

# 导出报表接口
@router.get("/export-report/{username}")
def export_report(username: str):
    """导出指定用户的报表
    
    Args:
        username: 用户名
    
    Returns:
        HTML格式的报表，包含进货记录、销售记录、当前库存、调整记录和利润分析
    """
    # 获取用户的所有数据
    purchases = get_user_data(PURCHASES_FILE, username)
    sales = get_user_data(SALES_FILE, username)
    inventory = get_user_data(INVENTORY_FILE, username)
    adjustments = get_user_data(ADJUSTMENTS_FILE, username)
    
    # 计算利润分析数据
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
    
    # 生成HTML报表 - 使用字符串拼接的方式，完全避免格式化问题
    html = []
    
    html.append('<!DOCTYPE html>')
    html.append('<html lang="zh-CN">')
    html.append('<head>')
    html.append('    <meta charset="UTF-8">')
    html.append('    <meta name="viewport" content="width=device-width, initial-scale=1.0">')
    html.append('    <title>游戏拍卖行交易记录进销存管理系统 - 报表</title>')
    html.append('    <style>')
    html.append('        body {')
    html.append('            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Oxygen, Ubuntu, sans-serif;')
    html.append('            margin: 0;')
    html.append('            padding: 2rem;')
    html.append('            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);')
    html.append('            color: #1a202c;')
    html.append('        }')
    html.append('        .report-container {')
    html.append('            background: white;')
    html.append('            border-radius: 1.5rem;')
    html.append('            padding: 2rem;')
    html.append('            box-shadow: 0 1rem 3rem rgba(0, 0, 0, 0.15);')
    html.append('            max-width: 1200px;')
    html.append('            margin: 0 auto;')
    html.append('        }')
    html.append('        h1 {')
    html.append('            font-size: 2rem;')
    html.append('            font-weight: 700;')
    html.append('            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);')
    html.append('            -webkit-background-clip: text;')
    html.append('            -webkit-text-fill-color: transparent;')
    html.append('            background-clip: text;')
    html.append('            margin-bottom: 2rem;')
    html.append('            text-align: center;')
    html.append('        }')
    html.append('        h2 {')
    html.append('            font-size: 1.5rem;')
    html.append('            font-weight: 600;')
    html.append('            color: #4a5568;')
    html.append('            margin: 2rem 0 1rem;')
    html.append('            padding-bottom: 0.5rem;')
    html.append('            border-bottom: 2px solid #e2e8f0;')
    html.append('        }')
    html.append('        h3 {')
    html.append('            font-size: 1.25rem;')
    html.append('            font-weight: 600;')
    html.append('            color: #718096;')
    html.append('            margin: 1.5rem 0 1rem;')
    html.append('        }')
    html.append('        .report-info {')
    html.append('            background: #f8fafc;')
    html.append('            border-radius: 0.8rem;')
    html.append('            padding: 1rem;')
    html.append('            margin-bottom: 2rem;')
    html.append('            text-align: center;')
    html.append('            color: #4a5568;')
    html.append('        }')
    html.append('        table {')
    html.append('            width: 100%;')
    html.append('            border-collapse: collapse;')
    html.append('            margin-bottom: 2rem;')
    html.append('            background: white;')
    html.append('            border-radius: 0.8rem;')
    html.append('            overflow: hidden;')
    html.append('            box-shadow: 0 0.3rem 1rem rgba(0, 0, 0, 0.05);')
    html.append('        }')
    html.append('        th, td {')
    html.append('            padding: 1rem;')
    html.append('            text-align: left;')
    html.append('            border-bottom: 1px solid #e2e8f0;')
    html.append('        }')
    html.append('        th {')
    html.append('            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);')
    html.append('            color: white;')
    html.append('            font-weight: 600;')
    html.append('        }')
    html.append('        tr:hover {')
    html.append('            background: #f8fafc;')
    html.append('        }')
    html.append('        .summary-cards {')
    html.append('            display: grid;')
    html.append('            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));')
    html.append('            gap: 1.5rem;')
    html.append('            margin: 2rem 0;')
    html.append('        }')
    html.append('        .summary-card {')
    html.append('            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);')
    html.append('            color: white;')
    html.append('            border-radius: 1rem;')
    html.append('            padding: 1.5rem;')
    html.append('            text-align: center;')
    html.append('            box-shadow: 0 0.3rem 1rem rgba(102, 126, 234, 0.3);')
    html.append('        }')
    html.append('        .summary-card h3 {')
    html.append('            font-size: 1rem;')
    html.append('            font-weight: 500;')
    html.append('            opacity: 0.9;')
    html.append('            margin: 0 0 0.5rem;')
    html.append('            color: white;')
    html.append('        }')
    html.append('        .summary-card .amount {')
    html.append('            font-size: 2rem;')
    html.append('            font-weight: 700;')
    html.append('            margin: 0;')
    html.append('        }')
    html.append('        .summary-card .amount.profit {')
    html.append('            color: #48bb78;')
    html.append('        }')
    html.append('        .no-data {')
    html.append('            text-align: center;')
    html.append('            color: #718096;')
    html.append('            font-style: italic;')
    html.append('            margin: 2rem 0;')
    html.append('            padding: 2rem;')
    html.append('            background: #f8fafc;')
    html.append('            border-radius: 0.8rem;')
    html.append('        }')
    html.append('    </style>')
    html.append('</head>')
    
    html.append('<body>')
    html.append('    <div class="report-container">')
    html.append(f'        <h1>游戏拍卖行交易记录进销存管理系统 - 报表</h1>')
    html.append('        <div class="report-info">')
    html.append(f'            <p>生成时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>')
    html.append(f'            <p>用户名: {username}</p>')
    html.append('        </div>')
    
    html.append('        <!-- 摘要信息 -->')
    html.append('        <div class="summary-cards">')
    html.append('            <div class="summary-card">')
    html.append('                <h3>进货记录数</h3>')
    html.append(f'                <p class="amount">{len(purchases)}</p>')
    html.append('            </div>')
    html.append('            <div class="summary-card">')
    html.append('                <h3>销售记录数</h3>')
    html.append(f'                <p class="amount">{len(sales)}</p>')
    html.append('            </div>')
    html.append('            <div class="summary-card">')
    html.append('                <h3>当前库存物品数</h3>')
    html.append(f'                <p class="amount">{len(inventory)}</p>')
    html.append('            </div>')
    html.append('            <div class="summary-card">')
    html.append('                <h3>调整记录数</h3>')
    html.append(f'                <p class="amount">{len(adjustments)}</p>')
    html.append('            </div>')
    html.append('        </div>')
    
    html.append('        <!-- 利润分析 -->')
    html.append('        <h2>利润分析</h2>')
    html.append('        <div class="summary-cards">')
    html.append('            <div class="summary-card">')
    html.append('                <h3>总收入</h3>')
    html.append(f'                <p class="amount">¥{total_revenue:.2f}</p>')
    html.append('            </div>')
    html.append('            <div class="summary-card">')
    html.append('                <h3>总成本</h3>')
    html.append(f'                <p class="amount">¥{total_cost:.2f}</p>')
    html.append('            </div>')
    html.append('            <div class="summary-card">')
    html.append('                <h3>总利润</h3>')
    html.append(f'                <p class="amount profit">¥{total_profit:.2f}</p>')
    html.append('            </div>')
    html.append('            <div class="summary-card">')
    html.append('                <h3>销售笔数</h3>')
    html.append(f'                <p class="amount">{len(sales)}</p>')
    html.append('            </div>')
    html.append('        </div>')
    
    html.append('        <h3>按商品利润分析</h3>')
    
    # 生成利润分析表格
    if item_profit:
        html.append('        <table>')
        html.append('            <thead>')
        html.append('                <tr>')
        html.append('                    <th>货物名称</th>')
        html.append('                    <th>总利润</th>')
        html.append('                </tr>')
        html.append('            </thead>')
        html.append('            <tbody>')
        for item, profit in item_profit.items():
            html.append('                <tr>')
            html.append(f'                    <td>{item}</td>')
            html.append(f'                    <td>¥{profit:.2f}</td>')
            html.append('                </tr>')
        html.append('            </tbody>')
        html.append('        </table>')
    else:
        html.append('        <p class="no-data">暂无利润数据</p>')
    
    html.append('        <!-- 进货记录 -->')
    html.append('        <h2>进货记录</h2>')
    
    # 生成进货记录表格
    if purchases:
        html.append('        <table>')
        html.append('            <thead>')
        html.append('                <tr>')
        html.append('                    <th>时间</th>')
        html.append('                    <th>货物名称</th>')
        html.append('                    <th>价格</th>')
        html.append('                    <th>数量</th>')
        html.append('                </tr>')
        html.append('            </thead>')
        html.append('            <tbody>')
        for purchase in purchases:
            html.append('                <tr>')
            html.append(f'                    <td>{purchase["purchase_time"]}</td>')
            html.append(f'                    <td>{purchase["item_name"]}</td>')
            html.append(f'                    <td>¥{float(purchase["price"]):.2f}</td>')
            html.append(f'                    <td>{purchase["quantity"]}</td>')
            html.append('                </tr>')
        html.append('            </tbody>')
        html.append('        </table>')
    else:
        html.append('        <p class="no-data">暂无进货记录</p>')
    
    html.append('        <!-- 销售记录 -->')
    html.append('        <h2>销售记录</h2>')
    
    # 生成销售记录表格
    if sales:
        html.append('        <table>')
        html.append('            <thead>')
        html.append('                <tr>')
        html.append('                    <th>时间</th>')
        html.append('                    <th>货物名称</th>')
        html.append('                    <th>数量</th>')
        html.append('                    <th>价格</th>')
        html.append('                    <th>利润</th>')
        html.append('                </tr>')
        html.append('            </thead>')
        html.append('            <tbody>')
        for sale in sales:
            html.append('                <tr>')
            html.append(f'                    <td>{sale["sale_time"]}</td>')
            html.append(f'                    <td>{sale["item_name"]}</td>')
            html.append(f'                    <td>{sale["quantity"]}</td>')
            html.append(f'                    <td>¥{float(sale["price"]):.2f}</td>')
            html.append(f'                    <td>¥{float(sale["profit"]):.2f}</td>')
            html.append('                </tr>')
        html.append('            </tbody>')
        html.append('        </table>')
    else:
        html.append('        <p class="no-data">暂无销售记录</p>')
    
    html.append('        <!-- 当前库存 -->')
    html.append('        <h2>当前库存</h2>')
    
    # 生成库存表格
    if inventory:
        html.append('        <table>')
        html.append('            <thead>')
        html.append('                <tr>')
        html.append('                    <th>货物名称</th>')
        html.append('                    <th>数量</th>')
        html.append('                    <th>成本价格</th>')
        html.append('                </tr>')
        html.append('            </thead>')
        html.append('            <tbody>')
        for item in inventory:
            html.append('                <tr>')
            html.append(f'                    <td>{item["item_name"]}</td>')
            html.append(f'                    <td>{item["quantity"]}</td>')
            html.append(f'                    <td>¥{float(item["price"]):.2f}</td>')
            html.append('                </tr>')
        html.append('            </tbody>')
        html.append('        </table>')
    else:
        html.append('        <p class="no-data">暂无库存记录</p>')
    
    html.append('        <!-- 调整记录 -->')
    html.append('        <h2>调整记录</h2>')
    
    # 生成调整记录表格
    if adjustments:
        html.append('        <table>')
        html.append('            <thead>')
        html.append('                <tr>')
        html.append('                    <th>时间</th>')
        html.append('                    <th>货物名称</th>')
        html.append('                    <th>调整数量</th>')
        html.append('                    <th>原因</th>')
        html.append('                </tr>')
        html.append('            </thead>')
        html.append('            <tbody>')
        for adjustment in adjustments:
            html.append('                <tr>')
            html.append(f'                    <td>{adjustment["adjustment_time"]}</td>')
            html.append(f'                    <td>{adjustment["item_name"]}</td>')
            html.append(f'                    <td>{adjustment["quantity"]}</td>')
            html.append(f'                    <td>{adjustment["reason"]}</td>')
            html.append('                </tr>')
        html.append('            </tbody>')
        html.append('        </table>')
    else:
        html.append('        <p class="no-data">暂无调整记录</p>')
    
    html.append('    </div>')
    html.append('</body>')
    html.append('</html>')
    
    html_content = '\n'.join(html)
    
    return Response(content=html_content, media_type="text/html")

# 清空数据接口
@router.post("/clear-data/{username}")
def clear_data(username: str):
    """清空指定用户的数据
    
    Args:
        username: 用户名
    
    Returns:
        清空结果信息
    
    Raises:
        HTTPException: 清空数据失败时抛出
    """
    try:
        # 清空用户的所有数据（除了用户登录数据）
        for file_path, fieldnames in [
            (PURCHASES_FILE, ["id", "username", "item_name", "price", "quantity", "purchase_time"]),
            (SALES_FILE, ["id", "username", "sale_time", "customer", "item_name", "quantity", "price", "cost", "revenue", "profit"]),
            (INVENTORY_FILE, ["id", "username", "item_name", "quantity", "price"]),
            (ADJUSTMENTS_FILE, ["id", "username", "item_name", "quantity", "reason", "adjustment_time"])
        ]:
            # 读取所有数据
            all_data = read_csv(file_path)
            # 保留其他用户的数据
            other_users_data = [data for data in all_data if data["username"] != username]
            # 写入保留的数据
            if other_users_data:
                write_csv(file_path, other_users_data, fieldnames)
            else:
                # 如果没有其他用户的数据，创建空文件
                with open(file_path, "w", newline="") as f:
                    writer = csv.DictWriter(f, fieldnames=fieldnames)
                    writer.writeheader()
        
        return {"message": "数据清空成功"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"清空数据失败: {str(e)}")