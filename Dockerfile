# ---------- 阶段一：构建前端 ----------
FROM node:20-alpine AS web
WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json* ./
RUN npm install --no-audit --no-fund
COPY frontend/ ./
# vite.config.js 的 outDir 为 ../backend/static/app，解析后即 /app/backend/static/app
RUN npm run build

# ---------- 阶段二：运行后端 ----------
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
WORKDIR /app

COPY backend/requirements.txt ./backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt

COPY backend/ ./backend/
COPY --from=web /app/backend/static/app ./backend/static/app

WORKDIR /app/backend
# 首次启动自动建表并写入演示数据
RUN python init_db.py

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
