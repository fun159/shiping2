import os
import subprocess
from pathlib import Path
from tempfile import NamedTemporaryFile
from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import StreamingResponse
import mimetypes
from typing import Tuple  # 添加这行在文件顶部

import pandas as pd

router = APIRouter(prefix="/video", tags=["video"])
VIDEO_DIR = Path("./video")
SUPPORTED_EXTENSIONS = [".mp4", ".webm", ".mkv"]  # 添加更多格式支持

# 返回视频列表
@router.get("/video_list")
async def get_video_list():
    """返回csv文件"""
    data = pd.read_csv(f"{VIDEO_DIR}/video_info.csv")
    data.rename(columns={
    '视频名称': 'video_name', 
    '上课时间': 'class_time',
    '上课地点': 'class_location',
    '上课节点': 'class_period',
    '上课老师': 'teacher_name'},inplace=True)

    return {"code":"200",
        "message": "success",
        "data":data.to_dict('records')
        }
    
@router.get("/{filename}")
async def stream_video(request: Request, filename: str):
    """视频流端点，支持HEVC解码和范围请求"""
    file_path = get_video_path(filename)
    file_size = file_path.stat().st_size
    
    # 检查文件是否为HEVC编码
    is_hevc = await check_if_hevc(file_path)
    
    # 处理范围请求
    range_header = request.headers.get("range")
    if range_header:
        start, end = parse_range_header(range_header, file_size)
        content_length = end - start + 1
        
        if is_hevc:
            # 对HEVC视频使用转码流
            return transcode_and_stream(file_path, start, content_length, file_size)
        
        # 非HEVC视频直接流式传输
        headers = {
            "Content-Range": f"bytes {start}-{end}/{file_size}",
            "Accept-Ranges": "bytes",
            "Content-Length": str(content_length),
            "Content-Type": mimetypes.guess_type(str(file_path))[0] or "video/mp4",
        }
        
        async def file_sender():
            with open(file_path, "rb") as f:
                f.seek(start)
                remaining = content_length
                while remaining > 0:
                    chunk_size = min(10240 * 1024, remaining)  # 10MB 块大小
                    chunk = f.read(chunk_size)
                    if not chunk:
                        break
                    remaining -= len(chunk)
                    yield chunk
                    
        return StreamingResponse(file_sender(), headers=headers, status_code=206)
    
    else:
        # 无范围请求时
        if is_hevc:
            # 对HEVC视频使用转码流
            return transcode_and_stream(file_path, 0, file_size, file_size)
        
        headers = {
            "Content-Length": str(file_size),
            "Content-Type": mimetypes.guess_type(str(file_path))[0] or "video/mp4",
        }
        return StreamingResponse(open(file_path, "rb"), headers=headers)


    
def get_video_path(filename: str):
    """验证并返回安全的文件路径"""
    file_path = VIDEO_DIR / filename
    if (not file_path.exists() or file_path.is_dir() 
        or file_path.suffix.lower() not in SUPPORTED_EXTENSIONS):
        raise HTTPException(status_code=404, detail="Video not found")
    return file_path

async def check_if_hevc(file_path: Path) -> bool:
    """检查视频是否为HEVC编码"""
    try:
        # 使用ffprobe检查视频编码
        cmd = [
            "ffprobe", 
            "-v", "error", 
            "-select_streams", "v:0", 
            "-show_entries", "stream=codec_name", 
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(file_path)
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        codec = result.stdout.strip().lower()
        return codec in ["hevc", "h265"]
    except Exception:
        # 默认假设非HEVC
        return False

def parse_range_header(range_header: str, file_size: int) -> Tuple[int, int]:
    """解析范围请求头"""
    start, end = 0, file_size - 1
    try:
        range_units = range_header.split("=")
        if len(range_units) == 2 and range_units[0] == "bytes":
            ranges = range_units[1].split("-")
            start = int(ranges[0]) if ranges[0] else 0
            end = int(ranges[1]) if len(ranges) > 1 and ranges[1] else file_size - 1
            
            # 验证范围有效性
            if start >= file_size:
                start = 0
            if end >= file_size:
                end = file_size - 1
            if start > end:
                start, end = 0, file_size - 1
    except ValueError:
        pass
    return start, end

def transcode_and_stream(file_path: Path, start: int, content_length: int, total_size: int):
    """转码HEVC视频并流式传输"""
    # 创建临时文件用于转码
    temp_file = NamedTemporaryFile(suffix='.mp4', delete=False)
    
    try:
        # 使用ffmpeg将HEVC转码为H.264
        cmd = [
            "ffmpeg",
            "-ss", str(start),  # 从指定位置开始
            "-i", str(file_path),
            "-t", str(content_length / (total_size / file_path.stat().st_size)),  # 估计持续时间
            "-c:v", "libx264",  # 转码为H.264
            "-preset", "veryfast",  # 平衡速度和质量
            "-tune", "zerolatency",  # 低延迟
            "-f", "mp4",
            "-movflags", "frag_keyframe+empty_moov",  # 分段输出
            "-"  # 输出到标准输出
        ]
        
        # 启动ffmpeg进程
        process = subprocess.Popen(
            cmd, 
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL
        )
        
        # 设置响应头
        headers = {
            "Content-Type": "video/mp4",
            "Transfer-Encoding": "chunked",
            "Accept-Ranges": "bytes",
        }
        
        # 定义流式响应生成器
        async def stream_generator():
            try:
                while True:
                    chunk = process.stdout.read(10240)  # 10KB块
                    if not chunk:
                        break
                    yield chunk
            finally:
                # 确保清理进程
                process.stdout.close()
                process.terminate()
                process.wait()
                os.unlink(temp_file.name)  # 删除临时文件
                
        return StreamingResponse(stream_generator(), headers=headers)
        
    except Exception as e:
        # 清理临时文件
        os.unlink(temp_file.name)
        raise HTTPException(status_code=500, detail=f"Error transcoding video: {str(e)}")