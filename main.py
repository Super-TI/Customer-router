"""
客户留言智能分流 Web 服务

基于 FastAPI，复用 router.py 中的 route_message 分类逻辑。
启动方式（在 /workspace 目录下）：
    uvicorn main:app --reload --port 8000
访问 http://127.0.0.1:8000/ 打开前端页面，
访问 http://127.0.0.1:8000/docs 查看自动生成的接口文档。
"""

import logging
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field

from router import route_message

# 配置日志：异常信息会输出到终端，Docker 下可用 docker logs 查看
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger("customer-router")

# 大模型调用失败时的兜底响应（与前端字段契约保持一致）
FALLBACK_RESPONSE = {
    "业务类型": "未知",
    "紧急程度": "低",
    "核心诉求": "系统繁忙，请稍后再试",
}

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


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """全局异常处理：大模型超时、JSON 解析失败等异常统一兜底。

    不再向前端抛 500，而是返回友好的兜底 JSON，同时记录完整异常日志。
    参数校验（422）等 HTTPException 走 FastAPI 默认处理，不受影响。
    """
    logger.exception(
        "请求处理失败 %s %s：%s", request.method, request.url.path, exc
    )
    return JSONResponse(status_code=200, content=FALLBACK_RESPONSE)


@app.post("/api/route")
def route(request: RouteRequest):
    """对客户留言进行分类，返回业务类型、紧急程度、核心诉求。"""
    return route_message(request.message)


@app.get("/", include_in_schema=False)
def index():
    """访问根路径时直接返回前端页面。"""
    return FileResponse(Path(__file__).parent / "index.html")
