# 迁移脚本：为 schedules 表添加 status 字段（进行中 / 已归档）
import sqlite3
import json
import os

# 读取配置获取数据库路径
config_path = os.path.join(os.path.dirname(__file__), 'config.json')
db_path = './data/course.db'
if os.path.exists(config_path):
    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)
        db_path = config.get('database_path', db_path)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# 检查 status 列是否已存在
columns = [row[1] for row in cursor.execute("PRAGMA table_info(schedules)").fetchall()]
if 'status' in columns:
    print('schedules 表已存在 status 字段，无需迁移。')
else:
    cursor.execute("ALTER TABLE schedules ADD COLUMN status VARCHAR DEFAULT '进行中'")
    # 将已有记录统一设置为"进行中"
    cursor.execute("UPDATE schedules SET status = '进行中' WHERE status IS NULL")
    conn.commit()
    print(f'迁移成功：schedules 表已添加 status 字段，{cursor.rowcount} 条已有记录已设置为"进行中"。')

conn.close()