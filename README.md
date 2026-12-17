# 智慧课堂视频行为分析与教学质量平台

学校实验室团队项目。平台接入上游课堂视频分析结果，清洗并汇总出勤率、抬头率、前三排入座率等指标，支持课堂报表、看板、视频播放和表格导出。

- `client/` 使用 Vue 3、Vite、Element Plus 和 ECharts 展示课堂分析数据。
- `backend/` 使用 FastAPI 提供接口，结合 MySQL、Pandas 和 NumPy 处理数据，通过 APScheduler 运行定时统计任务。
- 视频播放涉及 FFmpeg 转码，完整的播放流程需要环境中有可执行的 FFmpeg。

## 本地启动

先在仓库根目录执行以下命令构建前端。产物会输出到 `backend/dist/`。

```powershell
Set-Location client
npm ci
npm run build
Set-Location ../backend
```

在 `backend/` 安装 Python 依赖并准备数据库配置。先将配置模板复制为 `config.json`，填入自己有权使用的数据库连接和对应表结构。

```powershell
python -m pip install -r requirements.txt
Copy-Item config.example.json config.json
python -m uvicorn main:app --host 127.0.0.1 --port 10095
```

服务启动后访问 [本机页面](http://127.0.0.1:10095/) 或 [API 文档](http://127.0.0.1:10095/docs)。依赖课表、辅导员表或视频索引的功能还需要相应格式的本地数据。建议使用合成数据进行演示。

此仓库是前后端源代码快照。随附的数据库配置为模板，学校数据、原始视频和历史原型文档由原项目目录保管。
