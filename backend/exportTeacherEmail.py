import pandas as pd
import os
import shutil

# 配置参数
input_file = "出勤数据.xlsx"  # 输入文件路径
output_folder = "教师任课数据"  # 输出文件夹名称（自动创建）
excluded_file = "排除的课程数据(有指标未分析的数据).csv"  # 排除数据的保存文件

# 读取数据
df = pd.read_excel(input_file, engine='openpyxl')

# 1. 保存原始数据副本用于找出排除数据
original_df = df.copy()

# 2. 过滤数据
# 先过滤"待定教师4"
df_filtered = df[df["任课教师"] != "待定教师4"]

# 再过滤出勤人数和前三排人数
df_filtered = df_filtered[(df_filtered["出勤人数"] >= 10) & (df_filtered["前三排人数"] > 0)]

# 处理抬头率：字符串转换为小数后过滤 >0 的值
def convert_headup_rate(x):
    if isinstance(x, str):
        # 处理可能存在的其他符号并转换为浮点数
        return float(x.strip('%').replace(' ', ''))/100
    return x

df_filtered = df_filtered[df_filtered["抬头率"].apply(convert_headup_rate) > 0]

# 3. 找出被排除的数据
# 合并所有排除条件（使用原始数据中的索引）
excluded_mask = (
    (df["任课教师"] == "待定教师4") |
    (df["出勤人数"] < 10) |
    (df["前三排人数"] <= 0) |
    (df["抬头率"].apply(convert_headup_rate) <= 0)
)

excluded_df = df[excluded_mask]

# 4. 保存排除的数据到CSV
excluded_df.to_csv(excluded_file, index=False)
print(f"已排除 {len(excluded_df)} 条记录，保存到 {excluded_file}")

# 5. 打印剩余数据数量
print(f"过滤后剩余数据量: {len(df_filtered)} 条")

# 6. 保存过滤后的数据
df_filtered.to_excel("出勤数据（排除未分析).xlsx", index=False)
print("已导出【出勤数据（排除未分析).xlsx】")

# 7. 创建教师文件夹（使用过滤后的数据）
# 删除文件夹
if os.path.exists(output_folder):
    shutil.rmtree(output_folder)
    print(f"成功删除文件夹: {output_folder}")

# 创建输出文件夹
os.makedirs(output_folder, exist_ok=True)
print(f"成功创建文件夹: {output_folder}")

# 按教师工号分组处理
for (teacher_id, group_data) in df_filtered.groupby("教师工号"):
    # 提取学院和教师名（取第一条记录）
    college = group_data["学院"].iloc[0]
    teacher_name = group_data["任课教师"].iloc[0]

    # 安全校验
    if group_data["学院"].nunique() > 1:
        print(f"警告：工号 {teacher_id} 存在跨学院数据！学院列表：{group_data['学院'].unique()}")

    # 生成文件名并保存
    filename = f"{teacher_id}_{teacher_name}.xlsx"
    save_path = os.path.join(output_folder, filename)
    group_data.to_excel(save_path, index=False, engine='openpyxl')

print(f"处理完成！所有教师文件已保存至 [{output_folder}] 文件夹")
print(f"总处理统计：")
print(f"原始数据量: {len(df)} 条")
print(f"排除数据量: {len(excluded_df)} 条")
print(f"有效数据量: {len(df_filtered)} 条")