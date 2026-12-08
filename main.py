"""
客户留言智能分流 Web 服务

基于 FastAPI，复用 router.py 中的 route_message 分类逻辑。
启动方式（在 /workspace 目录下）：
    uvicorn main:app --reload --port 8000
访问 http://127.0.0.1:8000/ 打开前端页面，
访问 http://127.0.0.1:8000/docs 查看自动生成的接口文档。
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from router import route_message

app = FastAPI(
    title="客户留言智能分流服务",
    description="接收客户留言，返回业务类型、紧急程度和核心诉求",
    version="1.0.0",
)

# 允许前端页面（包括直接双击打开的 file:// 页面）跨域调用本接口
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class RouteRequest(BaseModel):
    """请求体：客户留言"""

    message: str = Field(..., min_length=1, description="客户留言原文")


@app.post("/api/route")
def route(request: RouteRequest):
    """对客户留言进行分类，返回业务类型、紧急程度、核心诉求。"""
    return route_message(request.message)


@app.get("/", include_in_schema=False)
def index():
    """访问根路径时直接返回前端页面。"""
    return FileResponse(Path(__file__).parent / "index.html")
