import pymysql
from pymysql.cursors import DictCursor
import json

def get_mysql_db():
    #获取配置文件信息
    config = read_config()["DATABASE"]
    if config:
        try:
            conn = pymysql.connect(
                host=config['host'],
                user=config['user'],
                passwd=config['passwd'],
                port=config['port'],
                db=config['db'],
                charset=config['charset']
            )
            cursor = conn.cursor(cursor=DictCursor)
            return conn,cursor
        except pymysql.Error as e:
            print(f"数据库连接出错: {e}")

# 统计数据库
def get_statistics_db():
    # 获取配置文件信息
    config = read_config()["STATISTICS_DB"]
    if config:
        try:
            conn = pymysql.connect(
                host=config['host'],
                user=config['user'],
                passwd=config['passwd'],
                port=config['port'],
                db=config['db'],
                charset=config['charset']
            )
            cursor = conn.cursor(cursor=DictCursor)
            return conn, cursor
        except pymysql.Error as e:
            print(f"数据库连接出错: {e}")

# 读取 JSON 配置文件
def read_config():
    try:
        with open('./config.json', 'r') as file:
            return json.load(file)
    except FileNotFoundError:
        print("未找到配置文件 config.json")
        return None
    except json.JSONDecodeError:
        print("配置文件格式错误，无法解析为 JSON")
        return None








