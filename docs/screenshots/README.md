# 报告用界面截图

本目录用于存放课程报告所需的界面截图（11 张）。

生成方式（需在**普通桌面会话**中执行，沙箱/容器因禁止子进程创建而无法启动无头浏览器）：

```bash
cd backend
python run.py                        # 终端 1：启动后端（自动挂载前端到 /app）
python tools/capture_screenshots.py  # 终端 2：使用本机 Edge 无头模式自动截图
```

预期产出文件：

| 文件 | 页面 |
| --- | --- |
| `01-login.png` | 登录页 |
| `02-home-feed.png` | 信息流（七分区切换/搜索/排序） |
| `03-post-detail.png` | 帖子详情（含分区专有字段） |
| `04-student-home.png` | 学生登录后的首页 |
| `05-post-create.png` | 发布页（分区专有表单） |
| `06-match-center.png` | 恋爱匹配中心 |
| `07-messages.png` | 站内消息（AES-GCM 密文解密展示） |
| `08-my-deals.png` | 我的交易（HMAC 交接凭证） |
| `09-profile.png` | 个人中心与统计 |
| `10-admin-dashboard.png` | 管理端数据概览（ECharts 饼图/柱状图） |
| `11-admin-logs-verify.png` | 操作日志与 SHA-256 哈希链一键校验 |

详见 [../09-验证报告.md](../09-验证报告.md) 第 9.7 节。
