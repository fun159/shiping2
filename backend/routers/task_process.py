from fastapi import APIRouter
from db.db_mysql import get_statistics_process,get_statistics_email

router = APIRouter(
    prefix="/task",
    tags=["task"],
)

# 获取首页的数据
@router.get("/task_info")
async def task_info():
    # 转换为最终数据结构
    # 计算现在是哪个学期，默认当前学期
    data = get_statistics_process()
    return {"code": "200",
            "message": "success",
            "data": data
            }

# 获取每日邮件统计数据
@router.get("/email_info")
async def email_info():
    data = get_statistics_email()
    return {
        "code": "200",
        "message": "success",
        "data": data
    }