# 客户留言智能分流系统

基于 **FastAPI + DeepSeek 大模型**的客户留言自动分类服务。输入一段客户留言，系统自动输出三项结构化结果：

- **业务类型**：售前咨询 / 技术售后 / 商务合作
- **紧急程度**：高 / 中 / 低
- **核心诉求**：一句话概括客户真正想解决的问题

项目包含 Web 操作页面、REST API、Docker 部署配置和准确率评估脚本，可直接用于演示与交付。

## 功能特性

- 大模型驱动：调用 DeepSeek `deepseek-chat`，开启 JSON 输出模式，`temperature=0` 保证结果稳定
- 对隐晦表达、情绪宣泄、中英混杂留言有良好识别能力
- 前端单页应用：原生 HTML + CSS + Fetch API，无需前端构建工具
- 密钥通过 `.env` 管理，代码中不出现任何明文 Key
- 自带评估脚本，一键统计分类准确率

## 系统架构

整体数据流如下：

```text
用户浏览器（index.html）
        │  粘贴留言，点击「开始分析」
        │  POST /api/route  {"message": "..."}
        ▼
FastAPI 服务（main.py）
        │  参数校验后调用 route_message()
        ▼
分类逻辑（router.py）
        │  加载 .env 中的 DEEPSEEK_API_KEY
        │  通过 OpenAI 兼容 SDK 发起请求
        ▼
DeepSeek API（deepseek-chat）
        │  按 System Prompt 要求返回严格 JSON
        ▼
router.py 解析 JSON，提取三个字段
        │
        ▼
FastAPI 返回 JSON 响应 → 前端渲染结果卡片
```

## 目录结构

```text
router-demo/
├── main.py            # FastAPI 入口，提供 /api/route 接口和 / 页面
├── router.py          # 大模型分类逻辑与 Prompt
├── index.html         # 前端页面
├── evaluate.py        # 准确率评估脚本（10 条极限用例）
├── requirements.txt   # Python 依赖
├── Dockerfile         # 容器化配置（python:3.10-slim）
├── .env.example       # 密钥配置示例
└── .gitignore         # Git 排除规则
```

## 本地运行

环境要求：Python 3.10 及以上。

```bash
# 1. 安装依赖
python -m pip install -r requirements.txt

# 2. 配置密钥：复制示例文件并填入你的 DeepSeek API Key
cp .env.example .env        # Windows 使用：copy .env.example .env
# 然后编辑 .env，将 DEEPSEEK_API_KEY 替换为真实密钥

# 3. 启动服务
python -m uvicorn main:app --reload --port 8000
```

启动后访问：

- 前端页面：`http://127.0.0.1:8000/`
- 接口文档：`http://127.0.0.1:8000/docs`

## Docker 运行

```bash
# 构建镜像
docker build -t customer-router:2.0 .

# 运行容器（通过 --env-file 注入密钥，密钥不进入镜像）
docker run -d --name customer-router --env-file .env -p 8000:8000 customer-router:2.0
```

访问地址与本地运行一致。常用管理命令：

```bash
docker logs -f customer-router   # 查看日志
docker stop customer-router      # 停止容器
docker rm -f customer-router     # 删除容器
```

## 准确率评估

无需启动服务，直接运行：

```bash
python evaluate.py
```

脚本会逐条调用 DeepSeek，对比预期业务类型，输出每条判定结果与最终准确率报告，并单独记录 JSON 解析失败等异常用例。

## 安全说明

- `.env` 已被 `.gitignore` 排除，**请勿将真实 API Key 提交到仓库**
- 如怀疑密钥泄露，请立即到 DeepSeek 平台删除并重新创建
- 本项目仅用于演示与学习，生产使用前请自行补充鉴权、限流等安全措施
