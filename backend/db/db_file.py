# 文件数据的读写
import pandas as pd

# 读取课程表数据
# 返回筛选后的数据：第几节 < 9 且 场地名称以 A1-、A2-、A3-、A4-、A5-、A11-、A12- 开头
# return df_course
def get_course_schedule(semester):
    file_name = "./新课程表_" + semester + ".csv"
    # df_course = pd.read_csv("./course_schedule.csv")
    df_course = pd.read_csv(file_name,dtype={'教职工号': str})
    # 添加筛选条件：第几节 < 9 且 场地名称匹配模式
    pattern = r'^A(?:1(?:1|2)?|[2-5])-'
    return df_course[
        (df_course['第几节'] < 9) &
        df_course['场地名称'].str.contains(pattern, na=False, regex=True)
        ]