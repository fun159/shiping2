import pandas as pd
import re
import os
import shutil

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
                
                
                processed_data.append(new_row.to_dict())
    
    # 创建新的DataFrame
    new_df = pd.DataFrame(processed_data)
    
    # 按班级排序
    new_df = new_df.sort_values(by='班级')
    
    # 清理数值列
    numeric_cols = ['选课人数', '出勤人数', '出勤率', '前三排人数']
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

def main():
    output_dir = r"辅导员分类结果"
    # 删除文件夹
    if os.path.exists(output_dir):
        # 删除文件夹及其所有内容
        shutil.rmtree(output_dir)
        print(f"成功删除文件夹: {output_dir}")
    # 创建输出文件夹
    os.makedirs(output_dir, exist_ok=True)

    try:
        # 读取辅导员数据
        df_fdy = pd.read_excel(r"班级辅导员.xlsx")
        
        # 读取并处理出勤数据
        df_data = pd.read_excel(r"出勤数据.xlsx", header=0)
        print("原始数据预览:")
        print(df_data.head())

        # 删除出勤人数为0 或者 前三排人数为0或者抬头率为0的数据
        df_data = df_data[(df_data["出勤人数"] >= 15) & (df_data["前三排人数"] > 0)]
        df_data = df_data[df_data["抬头率"].apply(lambda x: float(x.strip('%')) / 100 if isinstance(x, str) else x) > 0]

        if '班级' not in df_data.columns:
            print("错误：出勤数据中未找到'班级'列")
            print("可用列名:", df_data.columns.tolist())
            return
        
        # 处理出勤数据
        processed_data = process_attendance_data(df_data)
        
        # 合并两个表
        df_merged = pd.merge(processed_data, df_fdy, on="班级", how='left')
        
        # 按辅导员分组并保存
        for name, group in df_merged.groupby('辅导员名字'):
            # 将0值替换为未检测
            group = group.replace({
                '出勤人数': {0: '未检测'},
                '出勤率': {0: '未检测'}
            })
            # 替换文件名中的非法字符
            safe_name = re.sub(r'[\\/*?:"<>|]', "_", str(name))
            output_path = os.path.join(output_dir, f"{safe_name}.xlsx")
            group.to_excel(output_path, index=False)
            print(f"已生成文件: {output_path}")
        
        print(f"\n处理完成！所有文件已保存到 {output_dir} 文件夹")
        print(f"原始数据行数: {len(df_data)}")
        print(f"处理后数据行数: {len(processed_data)}")
        print(f"合并后数据行数: {len(df_merged)}")
        
    except Exception as e:
        print(f"处理过程中出错: {e}")

if __name__ == "__main__":
    main()