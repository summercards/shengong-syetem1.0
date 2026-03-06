# -*- coding: utf-8 -*-
"""
Foreshadow Tracker - 伏笔追踪器
负责管理和追踪故事中的伏笔线索
"""

import os
import sqlite3
import json
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class ClueStatus(Enum):
    """线索状态"""
    ACTIVE = "active"           # 伏笔埋下
    HINTED = "hinted"          # 暗示出现
    RESOLVED = "resolved"      # 线索回收
    FAILED = "failed"          # 未能回收
    IRRELEVANT = "irrelevant"  # 无关线索


class ClueType(Enum):
    """线索类型"""
    OBJECT = "object"           # 物品
    CHARACTER = "character"     # 人物
    DIALOGUE = "dialogue"       # 对话
    ACTION = "action"           # 行动
    ENVIRONMENT = "environment" # 环境
    PROPHECY = "prophecy"       # 预言
    MYSTERY = "mystery"         # 悬念


@dataclass
class ForeshadowClue:
    """伏笔线索"""
    clue_id: str
    description: str
    clue_type: str
    chapter_id: str              # 埋下伏笔的章节
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    status: str = "active"
    hint_chapter: Optional[str] = None  # 暗示出现的章节
    resolved_chapter: Optional[str] = None  # 回收的章节
    importance: int = 5         # 重要性 1-10
    metadata: Dict = field(default_factory=dict)


class ForeshadowTracker:
    """
    伏笔追踪器
    
    功能：
    1. 记录伏笔线索
    2. 追踪线索状态变化
    3. 查询未回收的伏笔
    4. 生成伏笔摘要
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
        
        # 伏笔追踪表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS foreshadowing_ledger (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                clue_id TEXT UNIQUE NOT NULL,
                description TEXT NOT NULL,
                clue_type TEXT NOT NULL,
                chapter_id TEXT NOT NULL,
                created_at TEXT NOT NULL,
                status TEXT DEFAULT 'active',
                hint_chapter TEXT,
                resolved_chapter TEXT,
                importance INTEGER DEFAULT 5,
                metadata TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 创建索引
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_clue_status 
            ON foreshadowing_ledger(status)
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_clue_chapter 
            ON foreshadowing_ledger(chapter_id)
        ''')
        
        conn.commit()
        conn.close()
    
    def create_clue(
        self,
        clue_id: str,
        description: str,
        clue_type: str,
        chapter_id: str,
        importance: int = 5,
        metadata: Dict = None
    ) -> bool:
        """
        创建伏笔线索
        
        Args:
            clue_id: 线索ID
            description: 线索描述
            clue_type: 线索类型
            chapter_id: 章节ID
            importance: 重要性 1-10
            metadata: 附加信息
            
        Returns:
            bool: 是否成功
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO foreshadowing_ledger 
                (clue_id, description, clue_type, chapter_id, created_at, status, importance, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                clue_id,
                description,
                clue_type,
                chapter_id,
                datetime.now().isoformat(),
                ClueStatus.ACTIVE.value,
                importance,
                json.dumps(metadata or {})
            ))
            
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            print(f"创建伏笔线索失败: {e}")
            return False
    
    def update_status(
        self,
        clue_id: str,
        new_status: str,
        chapter_id: str = ""
    ) -> bool:
        """
        更新线索状态
        
        Args:
            clue_id: 线索ID
            new_status: 新状态
            chapter_id: 章节ID（用于记录回收章节）
            
        Returns:
            bool: 是否成功
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 构建更新语句
            if new_status == ClueStatus.HINTED.value:
                cursor.execute('''
                    UPDATE foreshadowing_ledger 
                    SET status = ?, hint_chapter = ?
                    WHERE clue_id = ?
                ''', (new_status, chapter_id, clue_id))
                
            elif new_status == ClueStatus.RESOLVED.value:
                cursor.execute('''
                    UPDATE foreshadowing_ledger 
                    SET status = ?, resolved_chapter = ?
                    WHERE clue_id = ?
                ''', (new_status, chapter_id, clue_id))
                
            else:
                cursor.execute('''
                    UPDATE foreshadowing_ledger 
                    SET status = ?
                    WHERE clue_id = ?
                ''', (new_status, clue_id))
            
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            print(f"更新线索状态失败: {e}")
            return False
    
    def mark_as_hinted(self, clue_id: str, chapter_id: str) -> bool:
        """标记为暗示出现"""
        return self.update_status(clue_id, ClueStatus.HINTED.value, chapter_id)
    
    def mark_as_resolved(self, clue_id: str, chapter_id: str) -> bool:
        """标记为已回收"""
        return self.update_status(clue_id, ClueStatus.RESOLVED.value, chapter_id)
    
    def mark_as_failed(self, clue_id: str) -> bool:
        """标记为未能回收"""
        return self.update_status(clue_id, ClueStatus.FAILED.value)
    
    def get_clue(self, clue_id: str) -> Optional[Dict]:
        """
        获取线索详情
        
        Args:
            clue_id: 线索ID
            
        Returns:
            Optional[Dict]: 线索详情
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM foreshadowing_ledger WHERE clue_id = ?
        ''', (clue_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                "clue_id": row[1],
                "description": row[2],
                "clue_type": row[3],
                "chapter_id": row[4],
                "created_at": row[5],
                "status": row[6],
                "hint_chapter": row[7],
                "resolved_chapter": row[8],
                "importance": row[9],
                "metadata": json.loads(row[10]) if row[10] else {}
            }
        
        return None
    
    def get_active_clues(
        self,
        chapter_id: str = None,
        min_importance: int = 1
    ) -> List[Dict]:
        """
        获取未回收的伏笔
        
        Args:
            chapter_id: 章节ID（可选）
            min_importance: 最低重要性
            
        Returns:
            List[Dict]: 伏笔列表
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = '''
            SELECT * FROM foreshadowing_ledger 
            WHERE status IN ('active', 'hinted') AND importance >= ?
        '''
        params = [min_importance]
        
        if chapter_id:
            query += ' AND chapter_id = ?'
            params.append(chapter_id)
        
        query += ' ORDER BY importance DESC, created_at DESC'
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()

        clues = []
        for row in rows:
            try:
                metadata = json.loads(row[10]) if row[10] else {}
            except (json.JSONDecodeError, TypeError):
                metadata = {}
            clues.append({
                "clue_id": row[1],
                "description": row[2],
                "clue_type": row[3],
                "chapter_id": row[4],
                "created_at": row[5],
                "status": row[6],
                "hint_chapter": row[7],
                "resolved_chapter": row[8],
                "importance": row[9],
                "metadata": metadata
            })

        return clues
    
    def get_chapter_clues(self, chapter_id: str) -> List[Dict]:
        """
        获取章节相关的伏笔
        
        Args:
            chapter_id: 章节ID
            
        Returns:
            List[Dict]: 伏笔列表
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM foreshadowing_ledger 
            WHERE chapter_id = ? OR hint_chapter = ? OR resolved_chapter = ?
            ORDER BY created_at
        ''', (chapter_id, chapter_id, chapter_id))
        
        rows = cursor.fetchall()
        conn.close()

        clues = []
        for row in rows:
            try:
                metadata = json.loads(row[10]) if row[10] else {}
            except (json.JSONDecodeError, TypeError):
                metadata = {}
            clues.append({
                "clue_id": row[1],
                "description": row[2],
                "clue_type": row[3],
                "chapter_id": row[4],
                "created_at": row[5],
                "status": row[6],
                "hint_chapter": row[7],
                "resolved_chapter": row[8],
                "importance": row[9],
                "metadata": metadata
            })

        return clues

    def get_statistics(self) -> Dict:
        """
        获取伏笔统计
        
        Returns:
            Dict: 统计信息
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 总数
        cursor.execute('SELECT COUNT(*) FROM foreshadowing_ledger')
        total = cursor.fetchone()[0]
        
        # 按状态统计
        cursor.execute('''
            SELECT status, COUNT(*) as cnt
            FROM foreshadowing_ledger
            GROUP BY status
        ''')
        status_counts = dict(cursor.fetchall())
        
        # 按类型统计
        cursor.execute('''
            SELECT clue_type, COUNT(*) as cnt
            FROM foreshadowing_ledger
            GROUP BY clue_type
        ''')
        type_counts = dict(cursor.fetchall())
        
        # 回收率
        resolved = status_counts.get('resolved', 0)
        failed = status_counts.get('failed', 0)
        resolution_rate = (resolved / total * 100) if total > 0 else 0
        
        conn.close()
        
        return {
            "total": total,
            "active": status_counts.get('active', 0),
            "hinted": status_counts.get('hinted', 0),
            "resolved": resolved,
            "failed": failed,
            "resolution_rate": round(resolution_rate, 1),
            "type_distribution": type_counts
        }
    
    def generate_report(self) -> str:
        """
        生成伏笔追踪报告
        
        Returns:
            str: 报告文本
        """
        stats = self.get_statistics()
        
        report = "=== 伏笔追踪报告 ===\n\n"
        report += f"总伏笔数: {stats['total']}\n"
        report += f"未回收: {stats['active'] + stats['hinted']}\n"
        report += f"已回收: {stats['resolved']}\n"
        report += f"回收率: {stats['resolution_rate']}%\n\n"
        
        # 重要伏笔
        important_clues = self.get_active_clues(min_importance=7)
        
        if important_clues:
            report += "=== 重要伏笔（重要性≥7）===\n"
            for clue in important_clues[:5]:
                report += f"- [{clue['clue_type']}] {clue['description']}\n"
                report += f"  章节: {clue['chapter_id']}, 状态: {clue['status']}\n"
        
        return report


if __name__ == "__main__":
    tracker = ForeshadowTracker()
    
    # 测试创建伏笔
    print("测试伏笔追踪...")
    
    tracker.create_clue(
        clue_id="clue_001",
        description="神秘的老钟表",
        clue_type="object",
        chapter_id="ch_001",
        importance=8,
        metadata={"location": "起居室"}
    )
    
    tracker.create_clue(
        clue_id="clue_002",
        description="老人的奇怪梦话",
        clue_type="dialogue",
        chapter_id="ch_002",
        importance=6
    )
    
    # 查询未回收伏笔
    print("\n未回收伏笔:")
    active = tracker.get_active_clues()
    for c in active:
        print(f"  - [{c['clue_type']}] {c['description']} (重要性: {c['importance']})")
    
    # 标记为暗示
    print("\n标记线索为暗示出现...")
    tracker.mark_as_hinted("clue_001", "ch_003")
    
    # 标记为回收
    print("标记线索为已回收...")
    tracker.mark_as_resolved("clue_001", "ch_005")
    
    # 统计
    print("\n伏笔统计:")
    stats = tracker.get_statistics()
    print(f"  总数: {stats['total']}")
    print(f"  回收率: {stats['resolution_rate']}%")
    
    # 报告
    print("\n伏笔追踪报告:")
    print(tracker.generate_report())
