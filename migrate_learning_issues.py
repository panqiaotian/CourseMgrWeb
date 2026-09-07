#!/usr/bin/env python3
"""数据库迁移脚本：添加 learning_issues 表"""
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, '/Users/mycore/Projects/CourseMgrWeb')

from sqlalchemy import create_engine, text
from models import get_session

def migrate():
    """执行数据库迁移"""
    db_path = './data/course.db'
    
    if not os.path.exists(db_path):
        print(f"错误：数据库文件不存在: {db_path}")
        return False
    
    try:
        # 创建引擎和会话
        engine = create_engine(f'sqlite:///{db_path}')
        
        with engine.connect() as conn:
            # 检查表是否已存在
            result = conn.execute(text(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='learning_issues'"
            ))
            
            if result.fetchone():
                print("learning_issues 表已存在，跳过迁移")
                return True
            
            # 创建表
            conn.execute(text('''
                CREATE TABLE learning_issues (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id INTEGER NOT NULL,
                    course_record_id INTEGER,
                    issue_type VARCHAR(50) NOT NULL,
                    issue_category VARCHAR(100),
                    issue_content TEXT NOT NULL,
                    severity VARCHAR(20) DEFAULT '中',
                    status VARCHAR(20) DEFAULT '待跟进',
                    created_at DATE,
                    last_updated_at DATE,
                    resolved_at DATE,
                    follow_up_notes TEXT,
                    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
                    FOREIGN KEY (course_record_id) REFERENCES course_records(id)
                )
            '''))
            
            # 创建索引
            conn.execute(text('''
                CREATE INDEX idx_learning_issues_student ON learning_issues(student_id)
            '''))
            conn.execute(text('''
                CREATE INDEX idx_learning_issues_status ON learning_issues(status)
            '''))
            conn.execute(text('''
                CREATE INDEX idx_learning_issues_created ON learning_issues(created_at)
            '''))
            
            conn.commit()
            print("✓ learning_issues 表创建成功")
            print("✓ 索引创建成功")
            return True
            
    except Exception as e:
        print(f"✗ 迁移失败: {e}")
        return False

if __name__ == '__main__':
    success = migrate()
    sys.exit(0 if success else 1)
