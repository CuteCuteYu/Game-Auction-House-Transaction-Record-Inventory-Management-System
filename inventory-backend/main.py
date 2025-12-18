# -*- coding: utf-8 -*-
"""
主应用模块

该模块用于创建FastAPI应用实例，配置中间件，注册路由，并启动服务器。
"""

from fastapi import FastAPI
from config import configure_cors, USERS_FILE, PURCHASES_FILE, SALES_FILE, INVENTORY_FILE, ADJUSTMENTS_FILE
from csv_db import initialize_csv_files
from models import User, LoginResponse
from utils import authenticate_user
from purchases import router as purchases_router
from sales import router as sales_router
from inventory import router as inventory_router
from analysis import router as analysis_router
from reports import router as reports_router

# 创建FastAPI应用实例
app = FastAPI()

# 配置CORS中间件
configure_cors(app)

# 初始化CSV文件
initialize_csv_files([USERS_FILE, PURCHASES_FILE, SALES_FILE, INVENTORY_FILE, ADJUSTMENTS_FILE])

# 登录接口
@app.post("/login", response_model=LoginResponse)
def login(user: User):
    """用户登录接口
    
    Args:
        user: 用户登录信息
    
    Returns:
        登录结果信息
    
    Raises:
        HTTPException: 登录失败时抛出
    """
    if authenticate_user(user.username, user.password):
        return LoginResponse(username=user.username, message="Login successful")
    from fastapi import HTTPException
    raise HTTPException(status_code=401, detail="Invalid credentials")

# 注册路由
app.include_router(purchases_router)  # 进货相关路由
app.include_router(sales_router)  # 销售相关路由
app.include_router(inventory_router)  # 存货相关路由
app.include_router(analysis_router)  # 利润分析相关路由
app.include_router(reports_router)  # 报表相关路由

# 主函数，用于直接运行服务器
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=3001)