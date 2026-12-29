# 校园墙 · 常用命令（Windows 下可用 Git Bash / WSL 执行）
PY ?= python
BACKEND = backend
FRONTEND = frontend

.PHONY: help install db run test test-unit test-integration sql verify build-web backup docker clean

help:
	@echo "make install    安装后端依赖"
	@echo "make db         重建数据库并写入演示数据"
	@echo "make run        启动后端（单端口演示 http://127.0.0.1:8000）"
	@echo "make test       运行全量回归（100 个用例）"
	@echo "make test-unit  运行纯函数单元测试（12 个用例）"
	@echo "make test-integration  运行模块与接口集成测试（88 个用例）"
	@echo "make sql        导出 schema.sql / seed.sql"
	@echo "make verify     校验 SQL 真实执行与 ORM/DDL 字段一致性"
	@echo "make backup     备份数据库与上传图片"
	@echo "make build-web  重新构建前端到 backend/static/app"
	@echo "make docker     构建并启动 Docker 容器"

install:
	cd $(BACKEND) && $(PY) -m pip install -r requirements.txt

db:
	cd $(BACKEND) && $(PY) init_db.py

run:
	cd $(BACKEND) && $(PY) run.py

test:
	cd $(BACKEND) && $(PY) -m pytest -q

test-unit:
	cd $(BACKEND) && $(PY) -m pytest -q -m unit

test-integration:
	cd $(BACKEND) && $(PY) -m pytest -q -m integration

sql:
	cd $(BACKEND) && $(PY) tools/export_sql.py

verify:
	cd $(BACKEND) && $(PY) tools/verify_sql.py

backup:
	cd $(BACKEND) && $(PY) tools/backup.py

build-web:
	cd $(FRONTEND) && npm install && npm run build

docker:
	docker compose up -d --build

clean:
	find . -name "__pycache__" -type d -prune -exec rm -rf {} +
	rm -rf $(BACKEND)/.pytest_cache
