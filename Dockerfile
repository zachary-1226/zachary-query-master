# 使用官方轻量级 Python 镜像作为基础
FROM python:3.10-slim

# 设置环境变量，确保输出不被缓存，并禁用 Poetry 创建虚拟环境
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    POETRY_VIRTUALENVS_CREATE=false \
    POETRY_NO_INTERACTION=1

# 设定全局工作目录
WORKDIR /app

# 安装必要的系统构建依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 安装包管理工具 Poetry
RUN pip install --no-cache-dir poetry

# 首先拷贝项目配置文件
COPY pyproject.toml /app/

# 安装项目依赖，完成后清理缓存
RUN poetry install --no-root && \
    pip cache purge

# 拷贝整个仓库内容，包括 .git 隐藏文件夹
COPY . /app/

# 暴露 FastAPI 默认测试端口
EXPOSE 8000

# 默认启动命令：运行 pytest 验证核心逻辑
CMD ["pytest"]
