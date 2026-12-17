import os
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
import uvicorn
from routers import attendance_statistics, first_three_rows, home, test_interface, video, task_process
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import sys
from pathlib import Path
import mimetypes

# 添加项目根目录到 Python 路径
BASE_DIR = Path(__file__).resolve().parent
sys.path.append(str(BASE_DIR))

# 在应用启动前添加 MIME 类型覆盖
mimetypes.init()
mimetypes.add_type('application/javascript', '.js')
mimetypes.add_type('text/css', '.css')
mimetypes.add_type('image/svg+xml', '.svg')
mimetypes.add_type('image/x-icon', '.ico')  # 添加ico文件的MIME类型

from timer.scheduler import TimerScheduler

timer_scheduler = TimerScheduler()

@asynccontextmanager
async def lifespan(app: FastAPI):
    timer_scheduler.start()
    yield
    timer_scheduler.shutdown()


app = FastAPI(lifespan=lifespan)

# 配置跨域访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 添加favicon.ico处理路由
@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    """处理网站图标请求"""
    # 假设favicon.ico文件位于dist目录下
    favicon_path = os.path.join(dist_dir, "favicon.ico")

    # 检查文件是否存在
    if os.path.exists(favicon_path) and os.path.isfile(favicon_path):
        return FileResponse(favicon_path, media_type="image/x-icon")
    # 如果文件不存在，返回404
    return JSONResponse({"error": "Favicon not found"}, status_code=404)


# 1. 首先注册API路由（优先级最高）
app.include_router(attendance_statistics.router, prefix="/api")
app.include_router(first_three_rows.router, prefix="/api")
app.include_router(home.router, prefix="/api")
app.include_router(test_interface.router, prefix="/api")
app.include_router(video.router, prefix="/api")
app.include_router(task_process.router, prefix="/api")

# 2. 然后添加静态文件服务
current_dir = os.path.dirname(os.path.abspath(__file__))
dist_dir = os.path.join(current_dir, "dist")
static = StaticFiles(directory=dist_dir, html=True)
app.mount("/static", static, name="static")


# 3. 最后添加SPA回退路由（优先级最低）
@app.get("/{full_path:path}")
async def serve_spa(full_path: str, request: Request):
    # 检查是否为API请求 - 应该已经被处理了
    if full_path.startswith("api/"):
        return JSONResponse({"error": "Not found"}, status_code=404)

    # 检查请求的文件是否存在
    file_path = os.path.join(dist_dir, full_path)

    # 如果请求的是静态文件
    if full_path.startswith("static/"):
        # 移除前缀以匹配实际文件路径
        actual_path = full_path.replace("static/", "", 1)
        actual_file_path = os.path.join(dist_dir, actual_path)

        if os.path.exists(actual_file_path) and os.path.isfile(actual_file_path):
            return FileResponse(actual_file_path)
    else:
        # 检查是否为其他静态资源请求（如图片、CSS等）
        static_extensions = ['.png', '.jpg', '.jpeg', '.gif', '.css', '.js', '.svg', '.ttf', '.woff', '.woff2', '.ico']
        if any(full_path.endswith(ext) for ext in static_extensions):
            if os.path.exists(file_path) and os.path.isfile(file_path):
                return FileResponse(file_path)

    # 非静态文件请求，返回 index.html 让前端路由处理
    return FileResponse(os.path.join(dist_dir, "index.html"))


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=10095)
