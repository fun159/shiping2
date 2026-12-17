from datetime import datetime
import math
import pandas as pd

def get_weekdays(weekday_index):
    # 定义星期名称列表
    weekdays = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]
    return weekdays[weekday_index]

def check_hour_range2(start_datetime):
    total_minutes = start_datetime.hour * 60 + start_datetime.minute

    if total_minutes < 540:  # 9:00 之前
        return "第1节"
    elif total_minutes < 580:  # 9:40 之前
        return "第2节"
    elif total_minutes < 630:  # 10:30 之前
        return "第3节"
    elif total_minutes < 720:  # 12:00 之前
        return "第4节"
    elif total_minutes < 870:  # 14:30 之前
        return "第5节"
    elif total_minutes < 930:  # 15:30 之前
        return "第6节"
    elif total_minutes < 980:  # 16:20 之前
        return "第7节"
    elif total_minutes < 1060:  # 17:40 之前
        return "第8节"
    else:  # 其他时间
        return "第9-12节"

"""def get_week(input_date, start_date=None):
    # 定义起始日期
    if start_date is None:
        semester = get_current_semester()
        start_date = semester_start_date(semester)
    # 计算日期差（天数）
    delta = input_date - start_date
    # 计算周数，使用向上取整并加上起始周
    week_num = math.ceil(delta.days // 7) + 1
    return f"第{week_num}周"
"""
def get_week(input_date, start_date=None):
    # 定义起始日期
    if start_date is None:
        semester = count_semester(input_date)  
        start_date = semester_start_date(semester)
        
        # 如果找不到对应的学期，使用课程日期所在年份的默认学期
        if start_date is None:
            year = input_date.year
            month = input_date.month
            if 2 <= month <= 8:  # 春季学期
                start_date = datetime(year, 2, 24)  # 春季学期大致开始时间
            else:  # 秋季学期
                start_date = datetime(year, 8, 25)  # 秋季学期大致开始时间
    
    # 计算日期差（天数）
    delta = input_date - start_date
    days = delta.days
    
    # 计算周数，确保不为负数
    week_num = max(1, (days // 7) + 1)  # 使用max确保周数至少为1
    return f"第{week_num}周"


# 获取当前学期
# return "2024-2025第二学期"
def get_current_semester():
    # 获取当前日期
    today = datetime.now()

    current_semester = count_semester(today)

    return current_semester

# 计算学期
def count_semester(start_date):
    if not isinstance(start_date, pd.Timestamp):
        start_date = pd.to_datetime(start_date, errors='coerce')

    # 获取所有学期列表
    semesters = get_semester_list()


    # 筛选出已经开始且还未结束的学期（只比较开始日期）
    current_semester = None

    # 遍历所有学期，按照开始日期排序（最近的学期在前）
    for semester in semesters:
        # 如果当前日期晚于学期开始日期，则认为是当前学期
        if start_date >= semester['start_date']:
            current_semester = semester['name']
            break

    return current_semester

# 获取学期的开始日期
def semester_start_date(semester):
    semester_list = get_semester_list()

    # 在列表中查找匹配的学期
    for s in semester_list:
        if s['name'] == semester:
            return s['start_date']

    # 如果没有找到匹配的学期，返回None
    return None


# 获取各个学期
def get_semester_list():
    return [
        {'name': '2025-2026第一学期', 'start_date': datetime(2025, 8, 25)},
        {'name': '2024-2025第二学期', 'start_date': datetime(2025, 2, 24)},
    ]