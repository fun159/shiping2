# 处理home.py 的逻辑
# import datetime
# import json
import pandas as pd
import numpy as np
import re

from db.db_mysql import get_ktspfx_course_analysis_data,get_statistics_data_from_db,get_ktspfx_course_analysis_field_name
from services.handle_logic import handle_statistics_data

# 获取所有数据
# return dict
def get_all_data(semester=None):
    # 获取查询结果
    data = get_ktspfx_course_analysis_data(semester)
    return data

def get_all_data_field_name():
    return get_ktspfx_course_analysis_field_name()

# 获取statistics_data
def get_statistics_data():
    # 获取查询结果
    results = get_statistics_data_from_db()
    data = handle_statistics_data(results)
    return data

# 获取辅导员邮件数据
def get_counselor_course_mail_info():
    merged_data = get_all_data()

    # 将列表转换为DataFrame
    if isinstance(merged_data, list) and len(merged_data) > 0:
        merged_data = pd.DataFrame(merged_data)

    # 定义字段映射关系
    field_mapping = {
        "semester": "学期",
        "course_name": "课程名",
        "teacher_number": "教师工号",
        "teacher": "任课教师",
        "class_name": "班级",
        "classroom": "教室",
        "date": "日期",
        "class_time": "上课时间",
        "enrollment": "选课人数",
        "attendance": "出勤人数",
        "attendance_rate": "出勤率",
        "teacher_college": "学院",
        "three_front": "前三排人数",
        "head_up": "抬头率",
        "fixed_time": "教师固定讲台时间占比",
        "writing_time": "教师板书时间占比",
        "inter_time": "教师互动次数"
    }

    merged_data = merged_data.rename(columns=field_mapping)

    # ========== 原process_counselor_data内容开始 ==========
    # 数据清洗
    df = merged_data[(merged_data["出勤人数"] != 0) & (merged_data["前三排人数"] != 0)]
    df = df[df["抬头率"].apply(lambda x: float(x.strip('%')) / 100 if isinstance(x, str) else x) > 0]

    # 读取辅导员映射表
    df_fdy = pd.read_excel(r"班级辅导员.xlsx")

    # 合并数据
    df_merged = pd.merge(df, df_fdy, left_on="班级", right_on="班级", how='left')

    # 构建返回结构
    result = []
    for counselor_name, group in df_merged.groupby('辅导员名字'):
        group = group.replace({
            '出勤人数': {0: '未检测'},
            '出勤率': {0: '未检测'}
        })

        if '班级' in group.columns:
            group = group.drop(columns=['班级'])
        if '辅导员名字' in group.columns:
            group = group.drop(columns=['辅导员名字'])

        result.append({
            "counselor_name": counselor_name,
            "classes": [{
                "courses": group.to_dict('records')
            }]
        })
    return result
# 获取教师邮件数据
def get_teacher_course_mail_info():
    df = get_all_data()

    # 将列表转换为DataFrame
    if isinstance(df, list) and len(df) > 0:
        df = pd.DataFrame(df)

    # 定义字段映射关系（移除teacher_college的映射）
    field_mapping = {
        "semester": "学期",
        "course_name": "课程名",
        "teacher_number": "教师工号",
        "teacher": "任课教师",
        "classroom": "教室",
        "date": "日期",
        "class_time": "上课时间",
        "enrollment": "选课人数",
        "attendance": "出勤人数",
        "attendance_rate": "出勤率",
        "class_name": "班级",
        "three_front": "前三排人数",
        "head_up": "抬头率",
        "fixed_time": "教师固定讲台时间占比",
        "writing_time": "教师板书时间占比",
        "inter_time": "教师互动次数"
    }

    df = df.rename(columns=field_mapping)

    # 读取数据并过滤"待定教师4"
    df = df[df["任课教师"] != "待定教师4"]

    # 删除出勤人数为0 或者 前三排人数为0或者抬头率为0的数据
    df = df[(df["出勤人数"] != 0) & (df["前三排人数"] != 0)]
    df = df[df["抬头率"].apply(lambda x: float(x.strip('%')) / 100 if isinstance(x, str) else x) > 0]

    result = {
        "code": "200",
        "message": "success",
        "data": []
    }

    for teacher_id, group_data in df.groupby("教师工号"):
        teacher_name = group_data["任课教师"].iloc[0]

        teacher_data = {
            "teacher_number": teacher_id,
            "teacher": teacher_name,
            "courses": []
        }

        for _, row in group_data.iterrows():
            course_data = {}
            for target_field, source_field in field_mapping.items():
                if source_field in row:
                    course_data[target_field] = row[source_field]

            teacher_data["courses"].append(course_data)
        result["data"].append(teacher_data)

    return result

