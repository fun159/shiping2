from core.db import get_mysql_db
from db.db_file import get_course_schedule
from services.handle_home import *
from fastapi import APIRouter
from tool.course_duration import get_current_semester

router = APIRouter(
    prefix="/home",
    tags=["home"],
)

# 获取首页的数据
@router.get("/home_info")
async def home_info():
    # 转换为最终数据结构
    # 计算现在是哪个学期，默认当前学期
    current_semester = get_current_semester()
    data = get_all_data(current_semester)
    return {"code":"200",
            "message": "success",
            "data":data
            }

# 获取辅导员邮件数据
@router.get("/counselor_course_info")
async def counselor_course_information():
    result = get_counselor_course_mail_info()
    return {
        "code": "200",
        "message": "success",
        "data": result
    }

# 获取教师邮件的数据
@router.get("/teacher_course_info")
async def teacher_course_info():
    result = get_teacher_course_mail_info()
    return {
        "code": "200",
        "message": "success",
        "data": result
    }


# 首页大屏数据
@router.get("/big_Screen_data")
async def big_Screen_data(week:int=100):
    """返回所有数据，week为筛选的第几周。默认选择所有周"""
    curr_semester = get_current_semester()
    data = get_all_data(curr_semester)
    if not data:
        field_names = get_all_data_field_name()
        data = pd.DataFrame(columns=field_names)
    else:
        data = pd.DataFrame(data)
    data["week"] = data["date"].apply(lambda x: re.search(r'\d+', x.split(" ")[1]).group()).astype(int)
    if week != 100:
        data = data[data["week"] == week]
    data["head_up"] = data["head_up"].str.rstrip('%').astype('float')  
    data["attendance_rate"] = data["attendance_rate"].str.rstrip('%').astype('float')

    data["day_of_the_week"] = data["date"].apply(lambda x: x.split(" ")[2])
    if data.empty:
        head_up_rate = 0
    else:
        head_up_rate = round(data["head_up"].mean(),2)

    
    # 获取班级数量
    conn,cursor = get_mysql_db()
    sql = f"""SELECT count(*) as result FROM ktspfx_class;"""
    cursor.execute(sql)
    result = cursor.fetchone()
    total_class = int(result["result"]) - 2
    # 关闭游标和连接
    cursor.close()
    conn.close()
    #课堂活跃度平均抬头率
    count_gt_70 = data[data["head_up"] > 70].shape[0]  
    total_count = data.shape[0]
    proportion = count_gt_70 / total_count if total_count > 0 else 0
    high_head_up_rate = round(proportion,4)*100

    # 各学院课堂活跃热力图
    
    # 分组计算均值
    grouped = data.groupby(["teacher_college", "day_of_the_week"])["head_up"].mean().reset_index()
    # 构建热力图数据结构
    colleges = grouped["teacher_college"].unique().tolist()
    weeks = grouped["day_of_the_week"].unique().tolist()

    # 创建二维数组（学院为行，周为列）
    heatmap_data = [[0] * len(weeks) for _ in range(len(colleges))]
    for i, college in enumerate(colleges):
        for j, week in enumerate(weeks):
            value = grouped[
                (grouped["teacher_college"] == college) & 
                (grouped["day_of_the_week"] == week)
            ]["head_up"].values
            if len(value) > 0:
                heatmap_data[i][j] = round(float(value[0]),2)  # 确保为浮点数
    # 构造稀疏矩阵数据结构
    sparse_data = []
    for i in range(len(colleges)):
        for j in range(len(weeks)):
            if heatmap_data[i][j] != 0:
                sparse_data.append([j, i, heatmap_data[i][j]])

    
    #返回每节课平均抬头率
    avg_head_up_rate_grouby =data.groupby("class_time")[["head_up"]].mean().round(2)
    avg_head_up_rate_keys = avg_head_up_rate_grouby.index.tolist()   
    avg_head_up_rate_values = [row[0] for row in avg_head_up_rate_grouby.values] 

    # 专注度比例
    def get_focus_level(degree):
        if degree > 80:
            return "高专注度(>80%)"
        elif 40 <= degree <= 80:
            return "中等专注度(40-80%)"
        else:
            return "低专注度(<40%)"
    
    data["focus_level"] = data["head_up"].apply(get_focus_level)
    # 计算各类专注度的比例
    focus_counts = data["focus_level"].value_counts()
    # 确保所有专注度类别都有值
    categories = ["高专注度(>80%)", "中等专注度(40-80%)", "低专注度(<40%)"]
    counts_dict = {cat: focus_counts.get(cat, 0) for cat in categories}
    # 计算总样本数
    total = len(data)
    # 计算比例
    if total == 0:
        # 数据为空时，返回空列表或包含默认值的列表
        focus_proportion_data = []
    else:
        proportions = {cat: round(count / total * 100, 2) for cat, count in counts_dict.items()}
        focus_proportion_data = [
            {"value": proportion, "name": label}
            for label, proportion in zip(proportions.keys(), proportions.values())
        ]
    

    #返回每周平均抬头率
    data.sort_values(by="week", ascending=True, inplace=True)
    week_head_up_rate_grouby =data.groupby("week")[["head_up"]].mean().round(2)
    # 创建键值列表
    week_head_up_rate_weeks = week_head_up_rate_grouby.index.tolist()   
    week_head_up_rate_values = [row[0] for row in week_head_up_rate_grouby.values] 


    #返回总的课程数量
    course_data = get_course_schedule(curr_semester)
    total_course= course_data.shape[0]
    # 教师数量
    total_teacher = len(course_data["教师姓名"].unique())
    # 开设课程数
    offer_courses = len(course_data["课程名称"].unique())
    #返回全课程平均出勤率
    if data.empty:
        avgAttendance = 0.0
    else:
        avgAttendance = np.average(data["attendance_rate"])
    overall_attendance = round(avgAttendance/100, 2)
    count_gt_90 = data[data["attendance_rate"] >= 90].shape[0]
    total_count = data.shape[0]
    proportion = count_gt_90 / total_count if total_count > 0 else 0
    

    #返回学院平均出勤率
    college_avg_attendance_rate =data.groupby("teacher_college")[["attendance_rate"]].mean().to_dict('index')
    
    # 整体前三排率
    data["three_front_rate"] = data["three_front_rate"].str.rstrip('%').astype('float')
    if data.empty:
        avg_three_front_rate = 0.0
    else:
        avg_three_front_rate = round(data["three_front_rate"].mean(),2)

    # 按周返回前三排率
    data.sort_values(by="week", ascending=True, inplace=True)
    week_three_front_rate_grouby = data.groupby("week")[["three_front_rate"]].mean().round(2)
    week_three_front_rate_weeks = week_three_front_rate_grouby.index.tolist() 
    week_three_front_rate_values = [row[0] for row in week_three_front_rate_grouby.values]  # 提取每

    result_to_client = {
        "code": "200",
        "message": "success",
        "data": {"total_class" : total_class,
                 "total_teacher" : total_teacher,
                 "offer_courses" : offer_courses,
                "number_of_courses_analyzed" : len(data), # 获取已经分析的课程数量
                "head_up_rate" : head_up_rate , # 抬头率
                "high_head_up_rate" : high_head_up_rate,#课堂活跃度平均抬头率
                "classroom_Heatmap_of_colleges": {
                    "colleges": colleges,
                    "weeks": weeks,
                    "heatmapData": sparse_data,
                    "colorScale": {
                        # 处理空数据情况
                        "min": min([min(row) for row in heatmap_data if row]) if any(heatmap_data) else 0,
                        "max": max([max(row) for row in heatmap_data if row]) if any(heatmap_data) else 0
                    },  # 各学院课堂活跃热力图
                },
                "avg_head_up_rate": {"key":avg_head_up_rate_keys,
                                    "values":avg_head_up_rate_values}, #返回每节课平均抬头率
                "focus_proportion": focus_proportion_data,
                "week_head_up_rate": {"key":week_head_up_rate_weeks, # 专注度比例
                                    "values":week_head_up_rate_values}, #返回每周平均抬头率
                "total_course":total_course,            #返回总的课程数量
                "overall_attendance": {"overall_attendance":round(overall_attendance*100,2),
                        "proportion": round(proportion*100,2)},       #返回全课程平均出勤率
                "college_avg_attendance_rate":college_avg_attendance_rate,      #返回学院平均出勤率
                "avg_three_front_rate": avg_three_front_rate, # 整体前三排率
                "week_three_front_rate": { "weeks":week_three_front_rate_weeks,
                                            "values":week_three_front_rate_values
                                    }

        }
    }
    return result_to_client
