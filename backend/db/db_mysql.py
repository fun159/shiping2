# 从数据库中读写数据
from core.db import get_mysql_db,get_statistics_db
import pymysql
from typing import List, Dict, Any
import datetime
from services.handle_logic import handle_statistics_data

def get_all_data_from_db():
    conn, cursor = get_mysql_db()
    sql = """
            SELECT
            (CAST(DATE_FORMAT(ci.start_time, '%Y%m%d') AS UNSIGNED) * 10000000000 + ar.c_c_instance_id) AS ccid,
            ar.c_c_instance_id, 
            ar.person_num, 
            ar.three_front,
            cr.three_seat_number,
            ar.head_up,
            ar.fixed_time,
            ar.writing_time,
            ar.inter_time,
            ci.start_time,
            ci.end_time,
            cr.class_room_number, 
            c.course_name, 
            tc.number_of_student, 
            t.teacher_name,
            GROUP_CONCAT(DISTINCT ktspfx_class.class_name SEPARATOR ', ') AS class_names,
            t.teacher_number,
            t.teacher_college
        FROM (
            SELECT 
                c_c_instance_id,
                -- 处理person_num字段（新增单引号替换）
                COALESCE(MAX(
                    CASE WHEN JSON_VALID(ar_clean.cleaned_value) = 1 
                    THEN JSON_EXTRACT(ar_clean.cleaned_value, '$."API_person_num"') 
                    ELSE 0 
                    END
                ), 0) AS person_num,

                -- 处理three_front字段（整合单引号替换）
                COALESCE(MAX(
                    CASE WHEN JSON_VALID(ar_clean.bool_cleaned) = 1 
                    THEN JSON_EXTRACT(ar_clean.bool_cleaned, '$."API_three_front"')
                    ELSE 0 
                    END
                ), 0) AS three_front,

                -- 处理head_up字段（新增单引号替换）
                COALESCE(MAX(
                    CASE WHEN JSON_VALID(ar_clean.cleaned_value) = 1 
                    THEN JSON_EXTRACT(ar_clean.cleaned_value, '$."API_head_up"') 
                    ELSE 0 
                    END
                ), 0) AS head_up,

                -- 处理fixed_time字段（整合单引号替换）
                COALESCE(SUM(
                    CASE WHEN JSON_VALID(ar_clean.bool_cleaned) = 1 
                    THEN JSON_EXTRACT(ar_clean.bool_cleaned, '$."API_fixed_time"')
                    ELSE 0 
                    END
                ), 0) AS fixed_time,

                -- 处理writing_time字段
                COALESCE(SUM(
                    CASE WHEN JSON_VALID(ar_clean.bool_cleaned) = 1 
                    THEN JSON_EXTRACT(ar_clean.bool_cleaned, '$."API_writing_time"')
                    ELSE 0 
                    END
                ), 0) AS writing_time,

                -- 处理inter_time字段
                COALESCE(SUM(
                    CASE WHEN JSON_VALID(ar_clean.bool_cleaned) = 1 
                    THEN JSON_EXTRACT(ar_clean.bool_cleaned, '$."API_inter_time"')
                    ELSE 0 
                    END
                ), 0) AS inter_time

            FROM ktspfx_analyse_result
            -- 使用CTE进行一次性数据清洗
            CROSS JOIN LATERAL (
                SELECT 
                    REPLACE(analyse_value, '''', '"') AS cleaned_value,
                    REPLACE(REPLACE(REPLACE(analyse_value, '''', '"'), 'True', '1'), 'False', '0') AS bool_cleaned
            ) AS ar_clean
            GROUP BY c_c_instance_id
        ) AS ar
        JOIN ktspfx_c_c_instance ci ON ar.c_c_instance_id = ci.c_c_instance_id
        JOIN ktspfx_teacher_course tc ON ci.teacher_course_id = tc.teacher_course_id
        JOIN ktspfx_class_room cr ON ci.class_room_id = cr.class_room_id
        JOIN ktspfx_teacher t ON t.teacher_id = tc.teacher_id
        JOIN ktspfx_class_teacher_course ctc ON ctc.teacher_course_id = tc.teacher_course_id
        JOIN ktspfx_class ON ktspfx_class.class_id = ctc.class_id
        JOIN ktspfx_course c ON c.course_id = tc.course_id
        WHERE tc.course_id NOT IN (1, 7)
        GROUP BY 
            ar.c_c_instance_id,
            ar.person_num, 
            ar.three_front,
            ar.head_up,
            ar.fixed_time,
            ar.writing_time,
            ar.inter_time,
            ci.start_time,
            ci.end_time,
            cr.class_room_number, 
            c.course_name, 
            tc.number_of_student, 
            t.teacher_name,
            t.teacher_number,
            t.teacher_college

            """

    cursor.execute(sql)
    # 获取查询结果
    results = cursor.fetchall()

    # 关闭游标和连接
    cursor.close()
    conn.close()

    return results

# 原始的统计数据
def get_statistics_data_from_db():
    conn, cursor = get_statistics_db()
    sql = """
        select * from ktspfx_statistics  
        """
    cursor.execute(sql)
    # 获取查询结果
    results = cursor.fetchall()

    # 关闭游标和连接
    cursor.close()
    conn.close()

    return results

# 批量写入
def batch_replace_statistics_data(table_name, data: List[Dict[str, Any]], batch_size: int = 1000):
    """批量替换数据到数据库"""
    conn, cursor = get_statistics_db()
    if not conn or not cursor:
        print("获取数据库连接失败")
        return

    # 动态获取字段名 (排除cursor自动添加的id字段)
    if not data:
        print("无数据需要处理")
        return

    keys = [key for key in data[0].keys() if key != 'id']

    # 构建REPLACE语句
    columns = ", ".join(keys)
    placeholders = ", ".join(["%s"] * len(keys))
    query = f"""
        REPLACE INTO {table_name} 
        ({columns})
        VALUES ({placeholders})
    """

    print(f"开始批量插入数据，共 {len(data)} 条...")

    try:
        # 分批次处理
        total = 0
        for i in range(0, len(data), batch_size):
            batch = data[i:i + batch_size]

            # 准备批量数据 (按顺序提取值)
            batch_values = []
            for row in batch:
                # 确保字段顺序与columns一致
                batch_values.append(tuple(row[key] for key in keys))

            # 执行批量插入
            cursor.executemany(query, batch_values)
            conn.commit()

            count = len(batch)
            total += count
            # print(f"已写入批次 {i // batch_size + 1}，本批次 {count} 条，累计 {total} 条")

        print(f"数据替换完成！共成功写入 {total} 条记录")
    except pymysql.Error as e:
        conn.rollback()
        print(f"数据库操作失败:table {table_name}:{e}")
    finally:
        cursor.close()
        conn.close()

# 最终统计好的数据
def get_ktspfx_course_analysis_data(semester=None):
    conn, cursor = get_statistics_db()
    data = []
    try:
        if semester:
            # 参数化查询防止SQL注入
            sql = """SELECT * FROM ktspfx_statistics_course_analysis 
                     WHERE semester = %s AND teacher_college != '党委学生工作部'"""
            cursor.execute(sql, (semester,))
        else:
            sql = """SELECT * FROM ktspfx_statistics_course_analysis 
                     WHERE teacher_college != '党委学生工作部'"""
            cursor.execute(sql)
        # 获取查询结果
        data = cursor.fetchall()
    except Exception as e:
        # 可以在这里记录日志或处理异常
        print(f"数据库查询出错: {e}")
    finally:
        # 确保无论是否出错都关闭连接
        cursor.close()
        conn.close()
        return data

# 表  ktspfx_statistics_course_analysis的所有字段名
# 数据为空的时候，要组装DataFrame需要用到字段名
def get_ktspfx_course_analysis_field_name():
    """
    从数据库查询获取ktspfx_statistics_course_analysis表的所有字段名，顺序与表结构定义一致
    返回字段名列表，用于数据为空时构建DataFrame
    """
    conn, cursor = get_statistics_db()
    field_names = []

    # 查询表的字段信息
    sql = """
    SELECT COLUMN_NAME 
    FROM INFORMATION_SCHEMA.COLUMNS 
    WHERE TABLE_NAME = 'ktspfx_statistics_course_analysis'
    ORDER BY ORDINAL_POSITION
    """
    cursor.execute(sql)
    # 提取字段名并保持原有序列
    field_names = [row['COLUMN_NAME'] for row in cursor.fetchall()]

    # 确保关闭连接
    cursor.close()
    conn.close()
    return field_names




def update_ktspfx_course_analysis():
    data = get_handle_statistics_data()
    if not data:
        print("未获取到数据，终止更新")
        return False
    # 保存数据
    batch_replace_statistics_data("ktspfx_statistics_course_analysis", data, batch_size=1000)
    print(f"成功保存/更新 {len(data)} 条记录")

# 获取statistics_data
def get_handle_statistics_data():
    # 获取查询结果
    results = get_statistics_data_from_db()
    data = handle_statistics_data(results)
    return data

# 周报数据
# semester:: str 学期
# week:: int 第几周
def get_week_data(semester, week):
    # 所有的数据
    all_data = get_ktspfx_course_analysis_data()
    # 筛选数据 todo
    # data = all_data.filter()
    data = []
    return data

# 查询视频拉取数量
def get_pull_video_num(today):
    """
    查询需要拉取的视频数量及最后一条视频名称

    返回:
        tuple: (pull_video_num: int, last_pull_video_name: str)
    """
    # 获取数据库连接
    conn_statistics, cursor_statistics = get_statistics_db()
    conn, cursor = get_mysql_db()

    try:
        # 2. 查询ktspfx_statistics_process中小于今天日期的最后一条记录
        cursor_statistics.execute("""
            SELECT * FROM ktspfx_statistics_process 
            WHERE date < %s 
            ORDER BY date DESC 
            LIMIT 1
        """, (today,))
        process_data = cursor_statistics.fetchone()

        # 3. 判断处理状态记录是否存在
        if process_data and process_data.get('last_pull_video_name'):
            # 存在处理记录且有最后一条视频名称
            last_video_name = process_data['last_pull_video_name']

            # 在ktspfx_vedio_file中查找具有相同remark的记录
            cursor.execute("""
                SELECT id, remark 
                FROM ktspfx_vedio_file 
                WHERE remark = %s 
                ORDER BY id DESC 
                LIMIT 1
            """, (last_video_name,))
            video_data = cursor.fetchone()

            if video_data:
                # 找到记录，获取id作为起点
                last_id = video_data['id']

                # 查询id大于该记录的记录
                cursor.execute("""
                    SELECT COUNT(*) AS cnt, MAX(remark) AS last_remark 
                    FROM ktspfx_vedio_file 
                    WHERE id > %s
                """, (last_id,))
                data = cursor.fetchone()
                pull_video_num = data['cnt']
                last_pull_video_name = data['last_remark']
            else:
                # 未找到记录，查询全部记录
                cursor.execute("""
                    SELECT COUNT(*) AS cnt, MAX(remark) AS last_remark 
                    FROM ktspfx_vedio_file
                """)
                data = cursor.fetchone()
                pull_video_num = data['cnt']
                last_pull_video_name = data['last_remark']
        else:
            # 无处理记录或没有最后一条视频名称，查询全部记录
            cursor.execute("""
                SELECT COUNT(*) AS cnt, MAX(remark) AS last_remark 
                FROM ktspfx_vedio_file
            """)
            data = cursor.fetchone()
            pull_video_num = data['cnt']
            last_pull_video_name = data['last_remark']

        return pull_video_num, last_pull_video_name

    except Exception as e:
        print(f"查询视频拉取数量出错: {e}")
        return 0, None

    finally:
        # 关闭连接
        cursor.close()
        conn.close()
        cursor_statistics.close()
        conn_statistics.close()

# 查询分析视频的数量和分析的课程数量
# return video_num, course_num,last_analyse_date
def get_analyse_video_num(today):
    conn_statistics, cursor_statistics = None, None
    conn_main, cursor_main = None, None
    video_num = 0
    course_num = 0
    last_analyse_date = None  # 初始化返回的日期

    try:
        # 获取数据库连接
        conn_statistics, cursor_statistics = get_statistics_db()
        conn_main, cursor_main = get_mysql_db()

        # 1. 从统计表中查询最后一条处理记录
        cursor_statistics.execute("""
            SELECT date 
            FROM ktspfx_statistics_process 
            WHERE date < %s 
            ORDER BY date DESC 
            LIMIT 1
        """, (today,))
        process_data = cursor_statistics.fetchone()

        # 2. 根据查询结果确定数据范围
        if process_data:
            # 有历史记录 - 获取历史记录的日期
            last_date = process_data['date']
            start_date = last_date - datetime.timedelta(days=1)

            # 查询分析视频数量和课程数量
            cursor_main.execute("""
                SELECT 
                    COUNT(DISTINCT task_id) AS video_num,
                    COUNT(DISTINCT c_c_instance_id) AS course_num,
                    MAX(c_c_instance_id) AS last_c_c_instance_id  # 获取最后一条记录ID
                FROM ktspfx_analyse_result 
                WHERE analyse_time >= %s AND analyse_time < %s
            """, (start_date, today))
        else:
            # 无历史记录 - 查询所有小于今天的数据
            cursor_main.execute("""
                SELECT 
                    COUNT(DISTINCT task_id) AS video_num,
                    COUNT(DISTINCT c_c_instance_id) AS course_num,
                    MAX(c_c_instance_id) AS last_c_c_instance_id  # 获取最后一条记录ID
                FROM ktspfx_analyse_result 
                WHERE analyse_time < %s
            """, (today,))

        # 获取结果
        result = cursor_main.fetchone()
        if result:
            video_num = result['video_num']
            course_num = result['course_num']
            last_c_c_instance_id = result['last_c_c_instance_id']

            # 3. 查询最后一条记录的start_time日期
            if last_c_c_instance_id:
                cursor_main.execute("""
                    SELECT start_time 
                    FROM ktspfx_c_c_instance 
                    WHERE c_c_instance_id = %s
                """, (last_c_c_instance_id,))
                c_c_instance_data = cursor_main.fetchone()
                if c_c_instance_data and c_c_instance_data['start_time']:
                    # 取日期部分
                    last_analyse_date = c_c_instance_data['start_time'].date()

        return video_num, course_num, last_analyse_date

    except Exception as e:
        print(f"查询分析视频数量出错: {e}")
        return 0, 0, None

    finally:
        # 确保所有数据库连接关闭
        if cursor_main: cursor_main.close()
        if conn_main: conn_main.close()
        if cursor_statistics: cursor_statistics.close()
        if conn_statistics: conn_statistics.close()

# 每日统计视频拉取、分析进度并写入数据库
def update_statistics_process(today, pull_video_num, last_pull_video_name, analyse_video_num, analyse_course_num,last_analyse_date):
    print(today, pull_video_num, last_pull_video_name, analyse_video_num, analyse_course_num,last_analyse_date)
    try:
        # 获取数据库连接
        conn, cursor = get_statistics_db()

        # 插入或更新统计记录 (使用 REPLACE INTO)
        try:
            cursor.execute("""
                REPLACE INTO ktspfx_statistics_process (
                    date, 
                    pull_video_num, 
                    last_pull_video_name, 
                    analyse_video_num, 
                    analyse_course_num,
                    last_analyse_date
                )
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                today,
                pull_video_num,
                last_pull_video_name,
                analyse_video_num,
                analyse_course_num,
                last_analyse_date
            ))
            conn.commit()
            print(f"[成功] 已更新 {today} 的统计数据")
            return True

        except Exception as e:
            conn.rollback()
            print(f"[错误] 写入统计数据失败: {e}")
            return False

    except Exception as e:
        print(f"[错误] 统计过程失败: {e}")
        return False

    finally:
        # 确保关闭连接
        if 'cursor' in locals() and cursor:
            cursor.close()
        if 'conn' in locals() and conn:
            conn.close()

def get_statistics_process():
    conn, cursor = get_statistics_db()
    sql = """
            select * from ktspfx_statistics_process  
            """
    cursor.execute(sql)
    # 获取查询结果
    results = cursor.fetchall()

    # 关闭游标和连接
    cursor.close()
    conn.close()

    return results

def get_statistics_email():
    conn, cursor = get_statistics_db()
    sql = """
            select * from ktspfx_statistics_email  
            """
    cursor.execute(sql)
    # 获取查询结果
    results = cursor.fetchall()

    # 关闭游标和连接
    cursor.close()
    conn.close()

    return results