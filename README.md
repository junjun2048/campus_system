# 校园墙 · 多分区信息撮合平台

面向在校学生的校园墙Web 系统，共七个分区：闲置物品交易、失物招领、拼车、校园活动、校园杂谈、校园恋爱匹配、导师评价。

---

## 一、技术栈

| 层次 | 选型 |
| --- | --- |
| 后端 | Python 3.14 / FastAPI / SQLAlchemy 2.0 ORM / Pydantic v2 |
| 数据库 | SQLite（WAL 模式 + 外键开启） |
| 前端 | Vue3 `<script setup>` / Element Plus / Pinia / Vue Router / Axios / ECharts |
| 鉴权 | JWT（PyJWT）双令牌 + 刷新轮换 + 吊销表 + User-Agent 指纹 |
| 密码技术 | HMAC-SHA256(pepper)+bcrypt、AES-256-GCM、HMAC-SHA256、SHA-256 哈希链、HKDF、CSPRNG、恒定时比较 |
| 中间件 | 无 |
| 图片存储 | 本地 `backend/static/uploads/` |

## 二、目录结构

```
campus-wall/
├── README.md
├── sql/                      由 ORM 元数据导出的 schema.sql / seed.sql（可真实执行）
├── backend/
│   ├── requirements.txt
│   ├── run.py                完整系统启动（uvicorn）
│   ├── run_module.py         单模块启动入口
│   ├── init_db.py            一键重建数据库并写入演示数据
│   ├── pytest.ini
│   ├── app/
│   │   ├── main.py           完整应用兼容入口
│   │   ├── factory.py        完整应用与单模块应用工厂
│   │   ├── module_runner.py  单模块命令行启动器
│   │   ├── modules/          九个可独立挂载的业务模块
│   │   ├── core/             配置、数据库、密码技术、令牌、鉴权依赖、异常、校验
│   │   ├── infra/            统一响应、审计日志（哈希链）、限流、上传、安全响应头
│   │   ├── models/           24 张表的 ORM 模型
│   │   ├── schemas/          Pydantic 请求/响应模型
│   │   ├── services/         业务服务层（七大分区、社交、消息、举报、管理与统计）
│   │   ├── routers/          路由实现（105 个 API 操作）
│   │   └── seed/             演示数据
│   ├── tools/                SQL 导出与校验、前端校验、截图脚本
│   ├── tests/                单元测试 12 项 + 集成测试 88 项；全量回归 100 项
│   ├── static/uploads/       图片上传目录
│   └── static/app/           前端 dist 打包产物（由后端挂载到 /app）
└── frontend/                 Vue3 + Element Plus + ECharts 源码
```

## 三、快速开始

```bash
cd backend
python -m venv .venv                       # 可选
.venv\Scripts\activate                      # Windows
pip install -r requirements.txt
python init_db.py                           # 建表 + 写入演示数据
python run.py                               # http://127.0.0.1:8000/
```

浏览器访问 <http://127.0.0.1:8000/>，会自动跳转到 `/app/`（前端单页应用）。

系统采用模块化单体结构。每个模块拥有独立清单和可单独启动的 FastAPI 应用，完整系统仍使用同一个数据库和统一入口。

```bash
python run_module.py --list
python run_module.py accounts --port 8101
python run_module.py content --port 8102
python run_module.py trade --port 8103
```

可用模块为 `accounts`、`content`、`trade`、`carpool`、`activity`、`match`、`communication`、`governance` 和 `system`。单模块运行时只挂载该模块路由，不会注册其他业务模块的接口。

用 Docker 一条命令启动（会自动构建前端并初始化数据库）：

```bash
docker compose up -d --build     # 访问 http://127.0.0.1:8000/
```

### 演示账号

| 角色 | 用户名 | 密码 |
| --- | --- | --- |
| 平台管理员 | `admin@campus-wall.local` | `Admin@123` |
| 普通学生 | `alice@campus-wall.local` / `bob@campus-wall.local` 等 | `Campus@123` |

### 本版新增能力（详见 docs/10）

- **第七个分区「导师评价」**：导师档案统一使用 `posts.section = advisor`，与其他分区共享发布、审核、检索和详情流程；
  匿名评价作为帖子子资源并取代普通留言，支持四维评分和审核，仅管理员可追溯评价作者
- **跨帖自动撮合**：求购↔出售、失物↔招领、同路线拼车互相推荐（详情页展示匹配度与理由）
- **站内通知**：审核结果、报名结果、交易状态、匹配、举报回执等 7 类事件 + 未读红点
- **交易闭环**：超时自动释放、双方任一方可核验交接、完成后**互评**（好评 +1 信用分）
- **报名可取消**、满员/满额自动结束、失物可标记「已找到」
- **拼车匹配**：招拼与求拼帖按路线重合和出发时间自动推荐，支持申请加入或发送同行邀请；确认同行后系统向双方发送加密保存的联系方式
- **邮箱/手机号认证**：支持密码登录、验证码登录和忘记密码，验证码有效期 5 分钟、单次使用并限制发送频率与错误次数
- **移动端适配**（窄屏自动切换底部导航）、列表分区结构化筛选、管理端 CSV 导出
- **合规**：用户协议与隐私政策页、账号注销、一键备份、Docker 部署

> 恋爱匹配：**首次进入先填问卷**，填完自动进入推荐；之后每次进入都会推荐**新的人**（系统自动过滤你已匹配过的对象），并可点「换一批新人」翻页。
