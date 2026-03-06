# -*- coding: utf-8 -*-
"""
P0-3: 数据库初始化脚本
创建项目所需的所有数据库表
"""

import os
import sqlite3
import json
from datetime import datetime


class DatabaseInitializer:
    """数据库初始化器"""
    
    def __init__(self, base_dir: str = None):
        self.base_dir = base_dir or r"I:\项目\神工系统"
        self.db_path = os.path.join(self.base_dir, "data", "story.db")
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
    
    def init_database(self) -> bool:
        """
        初始化数据库
        
        Returns:
            bool: 是否成功
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # 1. 事件日志表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS events_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_id TEXT UNIQUE,
                    chapter_id TEXT,
                    event_type TEXT,
                    description TEXT,
                    involved_characters TEXT,
                    location TEXT,
                    timestamp TEXT,
                    metadata TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 2. 世界图谱边表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS world_graph_edges (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source_node TEXT,
                    target_node TEXT,
                    relation_type TEXT,
                    weight REAL DEFAULT 1.0,
                    chapter_id TEXT,
                    timestamp TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 3. 角色关系表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS character_relationships (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    char_id_a TEXT,
                    char_id_b TEXT,
                    trust_delta INTEGER DEFAULT 0,
                    hostility_delta INTEGER DEFAULT 0,
                    chapter_id TEXT,
                    timestamp TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 4. 伏笔追踪表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS foreshadowing_ledger (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    clue_id TEXT UNIQUE,
                    description TEXT,
                    status TEXT DEFAULT 'active',
                    created_chapter TEXT,
                    resolved_chapter TEXT,
                    timestamp TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 5. 角色状态表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS character_states (
                    char_id TEXT PRIMARY KEY,
                    name TEXT,
                    archetype TEXT,
                    core_motive TEXT,
                    static_profile TEXT,
                    location TEXT,
                    physical_health INTEGER,
                    mental_state TEXT,
                    emotional_state TEXT,
                    relationships TEXT,
                    created_at TEXT,
                    updated_at TEXT
                )
            ''')
            
            # 6. 章节表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS chapters (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    chapter_id TEXT UNIQUE,
                    chapter_number INTEGER,
                    title TEXT,
                    content TEXT,
                    word_count INTEGER DEFAULT 0,
                    status TEXT DEFAULT 'draft',
                    beat_type TEXT DEFAULT 'normal',
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT
                )
            ''')
            
            # 7. 系统配置表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS system_config (
                    key TEXT PRIMARY KEY,
                    value TEXT,
                    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 8. 运行日志表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS run_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    run_id TEXT,
                    phase TEXT,
                    task_id TEXT,
                    status TEXT,
                    message TEXT,
                    timestamp TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 创建索引
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_events_chapter ON events_log(chapter_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_events_type ON events_log(event_type)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_chapters_status ON chapters(status)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_foreshadow_status ON foreshadowing_ledger(status)')
            
            conn.commit()
            return True
            
        except Exception as e:
            print(f"数据库初始化失败: {e}")
            conn.rollback()
            return False
            
        finally:
            conn.close()
    
    def verify_tables(self) -> dict:
        """验证表是否创建成功"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        
        conn.close()
        
        expected_tables = [
            'events_log',
            'world_graph_edges', 
            'character_relationships',
            'foreshadowing_ledger',
            'character_states',
            'chapters',
            'system_config',
            'run_logs'
        ]
        
        return {
            "expected": expected_tables,
            "actual": tables,
            "all_created": all(t in tables for t in expected_tables)
        }
    
    def insert_default_config(self):
        """插入默认配置"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        defaults = {
            "project_name": "神工系统",
            "project_version": "3.1",
            "auto_run_enabled": "false",
            "max_chapters_per_run": "3",
            "risk_threshold": "0.7"
        }
        
        for key, value in defaults.items():
            cursor.execute(
                "INSERT OR REPLACE INTO system_config (key, value, updated_at) VALUES (?, ?, ?)",
                (key, value, datetime.now().isoformat())
            )
        
        conn.commit()
        conn.close()


def main():
    """主函数"""
    print("=" * 50)
    print("神工系统 V3.1 - 数据库初始化")
    print("=" * 50)
    
    initializer = DatabaseInitializer()
    
    # 初始化
    print("\n[1/3] 初始化数据库表...")
    if initializer.init_database():
        print("  ✅ 数据库表创建成功")
    else:
        print("  ❌ 数据库表创建失败")
        return
    
    # 验证
    print("\n[2/3] 验证数据库表...")
    result = initializer.verify_tables()
    if result["all_created"]:
        print("  ✅ 所有表创建成功")
        print(f"  创建的表: {', '.join(result['actual'])}")
    else:
        missing = set(result["expected"]) - set(result["actual"])
        print(f"  ❌ 缺失的表: {missing}")
    
    # 插入默认配置
    print("\n[3/3] 插入默认配置...")
    initializer.insert_default_config()
    print("  ✅ 默认配置已插入")
    
    print("\n" + "=" * 50)
    print("数据库初始化完成!")
    print("=" * 50)


if __name__ == "__main__":
    main()
