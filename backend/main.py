# -*- coding: utf-8 -*-
"""
主应用模块

该模块用于创建FastAPI应用实例，配置中间件，注册路由，并启动服务器。
"""

from fastapi import FastAPI
from config import configure_cors
from utils import initialize_csv
from users import router as users_router

# 创建FastAPI应用实例
app = FastAPI()

# 配置CORS中间件
configure_cors(app)

# 初始化CSV文件
initialize_csv()

# 注册路由
app.include_router(users_router)  # 用户相关路由

# 健康检查接口
@app.get("/health")
async def health_check():
    """健康检查接口
    
    Returns:
        服务状态信息
    """
    return {"status": "ok", "message": "Backend service is running"}

# 主函数，用于直接运行服务器
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=3000)