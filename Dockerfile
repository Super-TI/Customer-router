# 客户留言智能分流服务镜像
FROM python:3.10-slim

# 不生成 .pyc 文件，日志实时输出，方便 docker logs 查看
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# 先安装依赖，利用 Docker 层缓存：依赖不变时重建镜像更快
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 拷贝业务代码和前端页面
COPY main.py router.py index.html ./

# 容器内必须监听 0.0.0.0，否则宿主机无法访问
EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
