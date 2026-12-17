# 处理statistics_data
import re
import numpy as np
import pandas as pd
from tool.course_duration import check_hour_range2, get_week,count_semester

def handle_statistics_data(results):
    # 处理重复的课程数据，例如某老师在某个时间有2条分析的数据，只保留1条数据
    # 如果重复的数据是同一个老师同一时间上了两门课（在不同的课室），则删除
    df = pd.DataFrame(results)

    # 确保数值列是数值类型
    numeric_cols = ['person_num', 'number_of_student', 'head_up', 'fixed_time', 'writing_time', 'inter_time','three_seat_number']
    for col in numeric_cols:
        if col in df.columns:
            # 将列转换为数值类型，非数值转为NaN，然后填充0
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

    # 处理星期和上课时间
    weekdays = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]

    # 添加星期几列
    df['weekday_name'] = df['start_time'].dt.weekday.map(lambda x: weekdays[x])

    # 添加周数列 (使用之前定义的get_week函数)
    df['week'] = df['start_time'].apply(get_week)

    # 添加节次列 (使用之前定义的check_hour_range2函数)
    df['class_time'] = df['start_time'].apply(check_hour_range2)

    # 处理开课学院，只保留"/"前面的部分
    df['teacher_college'] = df['teacher_college'].str.split('/').str[0]

    # 创建日期格式化字符串
    df['date'] = df.apply(
        lambda x: x['start_time'].strftime(f"%Y-%m-%d {x['week']} {x['weekday_name']}"),
        axis=1
    )

    df = handle_repeat_analysis(df)

    # 数值转换
    df['attendance'] = df['person_num'].astype(int)
    df['enrollment'] = df['number_of_student'].astype(int)

    # 处理出勤率和出勤人数
    # 如果出勤人数 > 应到人数，则设为应到人数
    mask = df['attendance'] > df['enrollment']
    df.loc[mask, 'attendance'] = df.loc[mask, 'enrollment']

    # 计算出勤率 (避免除以零)
    attendance_rate = df.apply(
        lambda x: 0.0 if x['enrollment'] == 0
        else round(x['attendance'] / x['enrollment'] * 100, 2),
        axis=1
    )
    df['attendance_rate'] = attendance_rate.clip(0, 100).astype(str) + '%'

    # 处理抬头率
    df['head_up_rate'] = df.apply(
        lambda x: 0.0 if x['attendance'] == 0
        else round(x['head_up'] / x['attendance'] * 100, 2),
        axis=1
    )
    df['head_up'] = df['head_up_rate'].clip(0, 100).astype(str) + '%'

    # 处理fixed_time和writing_time的百分比
    for col in ['fixed_time', 'writing_time']:
        # 确保是浮点数
        df[col] = df[col].astype(float)
        # 计算百分比
        df[col] = (df[col] * 3 * 100 / 40).round(0)
        df[col] = df[col].clip(0, 100).astype(int).astype(str) + '%'

    # 处理inter_time
    df['inter_time'] = df['inter_time'].astype(int)

    # 处理前三排人数
    df = fix_front(df)
    # 计算前三排率
    df['three_front_rate'] = df.apply(
        lambda x: 0.0 if x['three_seat_number'] == 0
        else round(x['three_front'] / x['three_seat_number'] * 100, 2),
        axis=1
    )
    df['three_front_rate'] = df['three_front_rate'].clip(0, 100).astype(str) + '%'
    # 重命名列以符合输出要求
    df = df.rename(columns={
        'teacher_name': 'teacher',
        'class_room_number': 'classroom',
        'class_names': 'class_name'
    })

    # 添加固定列
    df['semester'] = df.apply(
        lambda x: count_semester(x['start_time']),
        axis=1
    )
    df = df[df["class_time"] != "第9-12节"]  # 只保留1-8节
    # 调整列顺序
    final_columns = [
        "ccid", "c_c_instance_id","semester", "course_name", "teacher_number", "teacher",
        "classroom", "date", "class_time", "enrollment", "attendance",
        "attendance_rate", "class_name", "teacher_college", "three_front",
        "three_front_rate","head_up", "fixed_time", "writing_time", "inter_time"
    ]

    df = df[final_columns]

    # 转换为最终数据结构
    merged_data = df.to_dict('records')
    return merged_data

def clean_class_name(class_str):
    """清理班级名称的函数"""
    class_str = str(class_str).strip()
    # 替换可能的中文标点
    class_str = class_str.replace("，", ",").replace("、", ",")
    # 去除多余空格
    class_str = re.sub(r"\s+", " ", class_str)
    return class_str

def process_attendance_data(df):
    """处理出勤数据，拆分包含多个班级的行"""
    processed_data = []

    # 处理每一行数据
    for index, row in df.iterrows():
        class_str = clean_class_name(row['班级'])
        classes = [c.strip() for c in class_str.split(",") if c.strip()]

        if len(classes) == 0:
            # 如果没有班级信息，保留原始行
            processed_data.append(row.to_dict())
        elif len(classes) == 1:
            # 如果只有一个班级，保留原始行
            new_row = row.copy()
            new_row['班级'] = classes[0]
            processed_data.append(new_row.to_dict())
        else:
            # 如果有多个班级，拆分成多行
            for class_name in classes:
                new_row = row.copy()
                new_row['班级'] = class_name

                # 如果有选课人数，平均分配
                if '选课人数' in new_row and pd.notna(new_row['选课人数']):
                    try:
                        new_row['选课人数'] = int(new_row['选课人数'] / len(classes))
                    except:
                        pass

                processed_data.append(new_row.to_dict())

    # 创建新的DataFrame
    new_df = pd.DataFrame(processed_data)

    # 按班级排序
    new_df = new_df.sort_values(by='班级')

    # 清理数值列
    numeric_cols = ['选课人数', '出勤人数', '出勤率', '前二排人数']
    for col in numeric_cols:
        if col in new_df.columns:
            # 处理百分比值
            if col == '出勤率':
                new_df[col] = new_df[col].apply(lambda x: re.sub(r"[^\d.]", "", str(x)) if '%' in str(x) else x)
            try:
                new_df[col] = pd.to_numeric(new_df[col], errors='ignore')
            except:
                pass

    return new_df

# 前三排人数校正
# 多节课连着上的，前三排人数>2的，取较大值
def fix_front(merged_df):
    # 2. 提取节次数字（从"上课时间"列）
    merged_df["three_front"] = merged_df["three_front"].astype(int)

    # 提取数字并转换为整数，如果提取不到则设为NaN（后续根据需要可以填充默认值）
    merged_df['节次'] = pd.to_numeric(merged_df['class_time'].str.extract(r'(\d+)', expand=False),
                                      errors='coerce').fillna(0).astype(int)

    # 3. 排序数据以便处理连续课程
    merged_df = merged_df.sort_values(
        ['teacher_college', 'course_name', 'teacher_number', 'date', '节次']
    )

    # 4. 标记连续课程
    merged_df['连续组'] = (
        merged_df.groupby(
            ['teacher_college', 'course_name', 'teacher_number', 'date']
        )['节次'].diff().ne(1).cumsum()
    )

    # 5. 计算每组连续课程的前三排人数最大值
    max_front_row = merged_df.groupby(
        ['teacher_college', 'course_name', 'teacher_number', 'date', '连续组']
    )['three_front'].transform('max')

    # 6. 计算连续两节课的差值
    diff_front_row = merged_df.groupby(
        ['teacher_college', 'course_name', 'teacher_number', 'date', '连续组']
    )['three_front'].transform(lambda x: x.diff().abs().max())

    # 7. 应用修正规则
    # 条件：连续课程且差值超过2
    correction_condition = (
            (merged_df.groupby(
                ['teacher_college', 'course_name', 'teacher_number', 'date', '连续组']
            )['节次'].transform('size') >= 2) &  # 至少连续两节课
            (diff_front_row > 2)  # 前三排人数差值超过2
    )

    # 8. 应用修正
    merged_df['修正后前三排人数'] = np.where(
        correction_condition,
        max_front_row,
        merged_df['three_front']
    )

    # 9. 更新抬头率（因为前三排人数变化会影响抬头率）
    # 注意：抬头率 = 抬头人数 / 出勤人数
    # 由于抬头人数未变，但前三排人数变化会影响抬头率计算
    # 这里我们假设抬头人数不变，只更新前三排人数

    # 10. 创建修正标记
    merged_df['是否修正'] = np.where(correction_condition, '是', '否')

    # 12. 验证修正结果
    # print("修正前三排人数结果示例:")
    # print(merged_df[['date', 'class_time', 'three_front', '修正后前三排人数', '是否修正']].head(10))

    # 13. 统计修正情况
    num_corrections = correction_condition.sum()
    total_pairs = merged_df.groupby(
        ['teacher_college', 'course_name', 'teacher_number', 'date', '连续组']
    ).filter(lambda x: len(x) >= 2).shape[0]

    # print(f"\n修正统计:")
    # print(f"总连续课程对数: {total_pairs}")
    # print(f"修正记录数: {num_corrections} ({num_corrections / total_pairs * 100:.2f}%)")

    merged_df["three_front"] = merged_df["修正后前三排人数"]
    merged_df.drop(columns=["修正后前三排人数", "是否修正", "节次", "连续组"], inplace=True)
    return merged_df

# 处理重复的课程数据，例如某老师在某个时间有2条分析的数据，只保留1条数据
# 如果重复的数据是同一个老师同一时间上了两门课（在不同的课室），则删除
def handle_repeat_analysis(df):
    # 教室一致性检查
    # 计算每个分组内class_room_number的unique数量
    class_room_unique = df.groupby(['teacher_number', 'start_time'])['class_room_number'].transform('nunique')

    # 标记需删除的分组（group内存在多个不同class_room_number）
    df['invalid_group'] = class_room_unique > 1

    # 标记重复分组（排除无效分组）
    df['repeat_flag'] = (~df['invalid_group']) & (
            df.groupby(['teacher_number', 'start_time'])['teacher_number'].transform('size') > 1
    )

    # 打印被删除组的数据 ---
    # 获取教室不一致的分组（这些分组将被删除）
    df_invalid = df[df['invalid_group']].copy()

    # 打印被删除的分组数据
    if not df_invalid.empty:
        print("\n删除以下教室号不一致的分组:")
        print(df_invalid.drop(columns=['repeat_flag', 'invalid_group']))

    # 构建重复分组数据框（只包含有效重复分组）
    df_repeat = df[df['repeat_flag']].copy().drop(columns=['repeat_flag', 'invalid_group'])

    # 过滤无效分组
    valid_df = df[~df['invalid_group']].copy()

    # 在有效数据上执行聚合
    all_columns = [col for col in valid_df.columns if
                   col not in ['teacher_number', 'start_time', 'repeat_flag', 'invalid_group']]
    default_agg = {col: 'first' for col in all_columns}

    special_agg = {
        'person_num': 'max',
        'three_front': 'max',
        'head_up': 'max',
        'fixed_time': 'max',
        'writing_time': 'max',
        'inter_time': 'max'
    }

    aggregation_dict = {**default_agg, **special_agg}

    # 执行分组聚合
    grouped = valid_df.groupby(
        ['teacher_number', 'start_time'],
        as_index=False
    ).agg(aggregation_dict)

    if not df_repeat.empty:
        print(f"\n重复分组的数据（教室号一致）:\n{df_repeat}")
    return grouped