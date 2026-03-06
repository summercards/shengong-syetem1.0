# -*- coding: utf-8 -*-
"""
Event Logger - 事件日志记录器
负责记录章节生成过程中的事件
"""

import os
import sqlite3
import json
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum


class EventType(Enum):
    """事件类型"""
    CHAPTER_START = "chapter_start"
    CHAPTER_COMPLETE = "chapter_complete"
    CHARACTER_MOVE = "character_move"
    CHARACTER_ACTION = "character_action"
    RELATIONSHIP_CHANGE = "relationship_change"
    ITEM_ACQUIRED = "item_acquired"
    LOCATION_CHANGE = "location_change"
    FORESHADOW = "foreshadow"
    CLUE_RESOLVED = "clue_resolved"
    SYSTEM_EVENT = "system_event"


@dataclass
class StoryEvent:
    """故事事件"""
    event_id: str
    chapter_id: str
    event_type: str
    description: str
    involved_characters: List[str] = field(default_factory=list)
    location: Optional[str] = None
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    metadata: Dict = field(default_factory=dict)


class EventLogger:
    """
    事件日志记录器
    
    功能：
    1. 记录章节事件到 events_log 表
    2. 查询历史事件记录
    3. 关联角色和关系变化
    """
    
    def __init__(self, db_path: str = None):
        """
        初始化
        
        Args:
            db_path: 数据库路径
        """
        self.base_dir = r"I:\项目\神工系统"
        self.db_path = db_path or os.path.join(self.base_dir, "data", "story.db")
        
        # 确保目录存在
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        # 初始化数据库
        self._init_database()
    
    def _init_database(self):
        """初始化数据库"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 事件日志表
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
        
        # 创建索引
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_events_chapter 
            ON events_log(chapter_id)
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_events_type 
            ON events_log(event_type)
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_events_timestamp 
            ON events_log(timestamp)
        ''')
        
        conn.commit()
        conn.close()
    
    def insert_event(self, event: StoryEvent) -> bool:
        """
        插入事件
        
        Args:
            event: 事件对象
            
        Returns:
            bool: 是否成功
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO events_log 
                (event_id, chapter_id, event_type, description, involved_characters, 
                 location, timestamp, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                event.event_id,
                event.chapter_id,
                event.event_type,
                event.description,
                json.dumps(event.involved_characters),
                event.location,
                event.timestamp,
                json.dumps(event.metadata)
            ))
            
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            print(f"插入事件失败: {e}")
            return False
    
    def log_chapter_start(self, chapter_id: str, title: str = "") -> bool:
        """记录章节开始"""
        event = StoryEvent(
            event_id=f"{chapter_id}_start",
            chapter_id=chapter_id,
            event_type=EventType.CHAPTER_START.value,
            description=f"开始生成章节: {title}",
            metadata={"title": title}
        )
        return self.insert_event(event)
    
    def log_chapter_complete(self, chapter_id: str, word_count: int = 0) -> bool:
        """记录章节完成"""
        event = StoryEvent(
            event_id=f"{chapter_id}_complete",
            chapter_id=chapter_id,
            event_type=EventType.CHAPTER_COMPLETE.value,
            description=f"章节生成完成，字数: {word_count}",
            metadata={"word_count": word_count}
        )
        return self.insert_event(event)
    
    def log_character_action(
        self,
        chapter_id: str,
        char_id: str,
        action: str,
        location: str = None
    ) -> bool:
        """记录角色动作"""
        event = StoryEvent(
            event_id=f"{chapter_id}_{char_id}_{datetime.now().timestamp()}",
            chapter_id=chapter_id,
            event_type=EventType.CHARACTER_ACTION.value,
            description=f"角色 {char_id} 进行了 {action}",
            involved_characters=[char_id],
            location=location,
            metadata={"action": action}
        )
        return self.insert_event(event)
    
    def log_relationship_change(
        self,
        chapter_id: str,
        char_id_a: str,
        char_id_b: str,
        trust_delta: int,
        hostility_delta: int
    ) -> bool:
        """记录关系变化"""
        event = StoryEvent(
            event_id=f"{chapter_id}_rel_{char_id_a}_{char_id_b}",
            chapter_id=chapter_id,
            event_type=EventType.RELATIONSHIP_CHANGE.value,
            description=f"{char_id_a} 与 {char_id_b} 关系变化: 信任 {trust_delta}, 敌意 {hostility_delta}",
            involved_characters=[char_id_a, char_id_b],
            metadata={
                "char_a": char_id_a,
                "char_b": char_id_b,
                "trust_delta": trust_delta,
                "hostility_delta": hostility_delta
            }
        )
        return self.insert_event(event)
    
    def log_foreshadow(
        self,
        chapter_id: str,
        clue_id: str,
        description: str
    ) -> bool:
        """记录伏笔"""
        event = StoryEvent(
            event_id=f"{chapter_id}_foreshadow_{clue_id}",
            chapter_id=chapter_id,
            event_type=EventType.FORESHADOW.value,
            description=f"伏笔: {description}",
            metadata={"clue_id": clue_id}
        )
        return self.insert_event(event)
    
    def query_events(
        self,
        chapter_id: str = None,
        event_type: str = None,
        char_id: str = None,
        limit: int = 100
    ) -> List[Dict]:
        """
        查询事件
        
        Args:
            chapter_id: 章节ID
            event_type: 事件类型
            char_id: 角色ID
            limit: 返回数量限制
            
        Returns:
            List[Dict]: 事件列表
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = "SELECT * FROM events_log WHERE 1=1"
        params = []
        
        if chapter_id:
            query += " AND chapter_id = ?"
            params.append(chapter_id)
        
        if event_type:
            query += " AND event_type = ?"
            params.append(event_type)
        
        if char_id:
            query += " AND involved_characters LIKE ?"
            params.append(f'%{char_id}%')
        
        query += " ORDER BY timestamp DESC LIMIT ?"
        params.append(limit)
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        events = []
        for row in rows:
            events.append({
                "event_id": row[1],
                "chapter_id": row[2],
                "event_type": row[3],
                "description": row[4],
                "involved_characters": json.loads(row[5]),
                "location": row[6],
                "timestamp": row[7],
                "metadata": json.loads(row[8]) if row[8] else {}
            })
        
        return events
    
    def get_chapter_events(self, chapter_id: str) -> List[Dict]:
        """获取章节所有事件"""
        return self.query_events(chapter_id=chapter_id)
    
    def get_character_events(self, char_id: str, limit: int = 50) -> List[Dict]:
        """获取角色相关事件"""
        return self.query_events(char_id=char_id, limit=limit)
    
    def get_recent_events(self, limit: int = 20) -> List[Dict]:
        """获取最近事件"""
        return self.query_events(limit=limit)
    
    def generate_summary(self, chapter_id: str) -> str:
        """
        生成章节摘要
        
        Args:
            chapter_id: 章节ID
            
        Returns:
            str: 摘要文本
        """
        events = self.get_chapter_events(chapter_id)
        
        if not events:
            return "无事件记录"
        
        summary_parts = []
        
        # 章节开始/完成
        for event in events:
            if event["event_type"] == EventType.CHAPTER_START.value:
                summary_parts.append(f"章节开始")
            elif event["event_type"] == EventType.CHAPTER_COMPLETE.value:
                summary_parts.append(f"章节完成 ({event['metadata'].get('word_count', 0)} 字)")
        
        # 关系变化
        rel_changes = [e for e in events if e["event_type"] == EventType.RELATIONSHIP_CHANGE.value]
        if rel_changes:
            for rc in rel_changes[:3]:
                meta = rc["metadata"]
                summary_parts.append(
                    f"关系变化: {meta['char_a']} <-> {meta['char_b']} "
                    f"(信任:{meta['trust_delta']}, 敌意:{meta['hostility_delta']})"
                )
        
        return "; ".join(summary_parts)


if __name__ == "__main__":
    logger = EventLogger()
    
    # 测试记录
    print("测试事件日志...")
    
    logger.log_chapter_start("ch_001", "第一章 测试")
    logger.log_character_action("ch_001", "char_001", "离开房间", "房间")
    logger.log_relationship_change("ch_001", "char_001", "char_002", trust_delta=1, hostility_delta=0)
    logger.log_chapter_complete("ch_001", word_count=1500)
    
    # 查询
    print("\n章节事件:")
    events = logger.get_chapter_events("ch_001")
    for e in events:
        print(f"  - [{e['event_type']}] {e['description']}")
    
    # 摘要
    print("\n章节摘要:")
    print(logger.generate_summary("ch_001"))
