import re
from fastapi import APIRouter
import pandas as pd
import numpy as np

from services.handle_home import get_all_data
from db.db_file import get_course_schedule
from tool.course_duration import get_current_semester

router = APIRouter(
    prefix="/attendance",
    tags=["attendance"],
)

#无分页
@router.get("/attendance_info")
async def attendance_info():
    data = get_all_data()
    return {"code":"200",
            "message": "success",
            "data":data
    }

# 返回当前的没有分析的课程
# week_num::int,第几周
@router.get("/unanalyzed_attendance_info")
async def unanalyzed_attendance_info(week_num):
    week_num = int(week_num)
    semester = get_current_semester()
    data = get_all_data(semester)

    df = pd.DataFrame(data)
    # 从日期列中提取日期部分
    df["DJJK"] = df["class_time"].apply(lambda x: re.search(r'\d+', x).group()) 
    df["DJJK"] = df["DJJK"].astype(int)  # 转为整数
    df = df[df["DJJK"] <=8]
    df["date"] = df["date"].apply(lambda x: x.split(" ")[0]) 
    course_data = get_course_schedule(semester)
    course_data = course_data[course_data["第几周"]==week_num]
    # 使用简洁的merge方法
    # 5. 执行严格匹配
    merged = pd.merge(
        course_data,
        df.assign(is_in_df=True),
        left_on=["日期", "场地名称", "第几节"],
        right_on=["date", "classroom", "DJJK"],
        how="left",
        indicator=True
    )

    # 6. 分析匹配结果
    unmatched = merged[merged["_merge"] == "left_only"]
    data = course_data[
        course_data.set_index(["日期", "场地名称", "第几节"]).index.isin(
        unmatched.set_index(["日期", "场地名称", "第几节"]).index)]
    # 处理NaN值 - 转换为None（JSON兼容）
    data = data.replace({np.nan: None})
    return {"code":"200",
            "message": "success",
            "data":data.to_dict('records')
    }

#返回总的课程数量
@router.get("/total_course")
async def total_course():
    semester = get_current_semester()
    df = get_course_schedule(semester)

    grouped = df.groupby(['日期', '第几节', '场地名称'])
    # 获取唯一组合的数量
    number = len(grouped)
    return {"code":"200",
            "message": "success",
            "data":number,
            }

#返回第几周课程数量
@router.get("/course_number")
async def course_number(week:int):
    semester = get_current_semester()
    df = get_course_schedule(semester)

    grouped = df[df['第几周'] == week].groupby(['日期', '第几节', '场地名称'])
    # 获取唯一组合的数量
    number = len(grouped)
    return {"code":"200",
            "message": "success",
            "data":number,
            }
