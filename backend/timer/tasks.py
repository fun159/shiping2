# 设置定时任务
from datetime import datetime, date
from db.db_mysql import get_all_data_from_db,batch_replace_statistics_data, update_ktspfx_course_analysis,get_pull_video_num,get_analyse_video_num,update_statistics_process

# 定时查数据并更新
async def query_teacher_course_info():
    print(f"定时任务执行时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    result = get_all_data_from_db()
    # 查询数据写入数据库
    batch_replace_statistics_data("ktspfx_statistics", result, batch_size=1000)
    # 更新最新的表数据
    update_ktspfx_course_analysis()

# 每日统计视频拉取、分析进度
async def update_daily_process():
    # 获取今天日期
    today = date.today()
    # 获取统计数据
    pull_video_num, last_pull_video_name = get_pull_video_num(today)
    analyse_video_num, analyse_course_num,last_analyse_date = get_analyse_video_num(today)
    update_statistics_process(today,pull_video_num, last_pull_video_name,analyse_video_num, analyse_course_num,last_analyse_date)





