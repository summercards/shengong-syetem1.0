# -*- coding: utf-8 -*-
"""
Beat Visualizer - 情节点可视化组件
用于展示和管理情节点序列
"""

import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional, Any


class BeatVisualizer:
    """情节点可视化器"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
    
    def _get_connection(self):
        return sqlite3.connect(self.db_path)
    
    def get_sequence_summary(self, sequence_id: str) -> Dict:
        """获取序列摘要"""
        conn = self._get_connection()
        cur = conn.cursor()
        
        # 获取序列信息
        cur.execute("""
            SELECT id, name, description, act_count, genre, target_length, created_at
            FROM beat_sequences WHERE id = ?
        """, (sequence_id,))
        row = cur.fetchone()
        
        if not row:
            conn.close()
            return {}
        
        sequence = {
            'id': row[0],
            'name': row[1],
            'description': row[2],
            'act_count': row[3],
            'genre': row[4],
            'target_length': row[5],
            'created_at': row[6]
        }
        
        # 获取情节点统计
        cur.execute("""
            SELECT status, COUNT(*) FROM beats 
            WHERE sequence_id = ? GROUP BY status
        """, (sequence_id,))
        
        stats = {row[0]: row[1] for row in cur.fetchall()}
        sequence['stats'] = stats
        
        conn.close()
        return sequence
    
    def get_beats_by_chapter(self, sequence_id: str) -> Dict[str, List[Dict]]:
        """按章节获取情节点"""
        conn = self._get_connection()
        cur = conn.cursor()
        
        cur.execute("""
            SELECT id, name, type, chapter_id, sequence_order, status, description
            FROM beats WHERE sequence_id = ?
            ORDER BY sequence_order
        """, (sequence_id,))
        
        by_chapter = {}
        for row in cur.fetchall():
            chapter = row[3] or 'unassigned'
            if chapter not in by_chapter:
                by_chapter[chapter] = []
            by_chapter[chapter].append({
                'id': row[0],
                'name': row[1],
                'type': row[2],
                'chapter_id': row[3],
                'order': row[4],
                'status': row[5],
                'description': row[6]
            })
        
        conn.close()
        return by_chapter
    
    def get_tension_curve(self, sequence_id: str) -> List[Dict]:
        """获取节奏曲线数据"""
        conn = self._get_connection()
        cur = conn.cursor()
        
        # 按顺序获取所有情节点
        cur.execute("""
            SELECT id, name, type, sequence_order, status
            FROM beats WHERE sequence_id = ?
            ORDER BY sequence_order
        """, (sequence_id,))
        
        beats = cur.fetchall()
        curve = []
        
        # 定义每种类型的紧张度权重
        tension_weights = {
            'opening_hook': 0.3,
            'inciting_incident': 0.6,
            'rising_action': 0.7,
            'climax': 1.0,
            'falling_action': 0.4,
            'resolution': 0.2,
            'tension_build': 0.8,
            'tension_release': 0.3,
            'character_moment': 0.4,
            'world_building': 0.2,
            'dialogue_heavy': 0.3,
            'action_sequence': 0.7,
            'plot_point': 0.6,
            'twist': 0.9,
            'reveal': 0.7,
            'stakes_raise': 0.85
        }
        
        for i, beat in enumerate(beats):
            tension = tension_weights.get(beat[2], 0.5)
            if beat[4] == 'completed':
                tension = 1.0  # 已完成的节点视为满值
            
            curve.append({
                'position': i + 1,
                'beat_id': beat[0],
                'beat_name': beat[1],
                'type': beat[2],
                'tension': tension,
                'status': beat[4]
            })
        
        conn.close()
        return curve
    
    def export_to_json(self, sequence_id: str) -> str:
        """导出序列为JSON"""
        data = {
            'sequence': self.get_sequence_summary(sequence_id),
            'beats_by_chapter': self.get_beats_by_chapter(sequence_id),
            'tension_curve': self.get_tension_curve(sequence_id)
        }
        return json.dumps(data, ensure_ascii=False, indent=2)


class CharacterVisualizer:
    """角色状态可视化"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
    
    def _get_connection(self):
        return sqlite3.connect(self.db_path)
    
    def get_characters(self) -> List[Dict]:
        """获取所有角色"""
        conn = self._get_connection()
        cur = conn.cursor()
        
        cur.execute("SELECT char_id, name, archetype, location, physical_health, mental_state, emotional_state FROM character_states")
        rows = cur.fetchall()
        
        characters = []
        for row in rows:
            characters.append({
                'id': row[0],
                'name': row[1],
                'archetype': row[2],
                'location': row[3],
                'physical_health': row[4],
                'mental_state': row[5],
                'emotional_state': row[6]
            })
        
        conn.close()
        return characters
    
    def get_relationships(self, char_id: str) -> List[Dict]:
        """获取角色关系"""
        conn = self._get_connection()
        cur = conn.cursor()
        
        cur.execute("""
            SELECT cr.char_id_b, cr.trust_delta, cr.hostility_delta, cs.name
            FROM character_relationships cr
            JOIN character_states cs ON cr.char_id_b = cs.char_id
            WHERE cr.char_id_a = ?
        """, (char_id,))
        
        relationships = []
        for row in cur.fetchall():
            relationships.append({
                'target_id': row[0],
                'target_name': row[3],
                'trust_delta': row[1],
                'hostility_delta': row[2]
            })
        
        conn.close()
        return relationships
    
    def get_evolution_timeline(self, char_id: str) -> List[Dict]:
        """获取角色演变时间线"""
        conn = self._get_connection()
        cur = conn.cursor()
        
        # 获取角色相关事件
        cur.execute("""
            SELECT chapter_id, event_type, description, timestamp
            FROM events_log
            WHERE involved_characters LIKE ?
            ORDER BY timestamp
        """, (f'%{char_id}%',))
        
        events = []
        for row in cur.fetchall():
            events.append({
                'chapter': row[0],
                'type': row[1],
                'description': row[2],
                'timestamp': row[3]
            })
        
        conn.close()
        return events


class LogVisualizer:
    """日志可视化"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
    
    def _get_connection(self):
        return sqlite3.connect(self.db_path)
    
    def get_recent_events(self, limit: int = 20) -> List[Dict]:
        """获取最近事件"""
        conn = self._get_connection()
        cur = conn.cursor()
        
        cur.execute("""
            SELECT event_id, chapter_id, event_type, description, 
                   involved_characters, location, timestamp
            FROM events_log
            ORDER BY timestamp DESC
            LIMIT ?
        """, (limit,))
        
        events = []
        for row in cur.fetchall():
            events.append({
                'event_id': row[0],
                'chapter': row[1],
                'type': row[2],
                'description': row[3],
                'characters': row[4],
                'location': row[5],
                'timestamp': row[6]
            })
        
        conn.close()
        return events
    
    def get_events_by_chapter(self, chapter_id: str) -> List[Dict]:
        """获取指定章节的事件"""
        conn = self._get_connection()
        cur = conn.cursor()
        
        cur.execute("""
            SELECT event_id, event_type, description, involved_characters, location, timestamp
            FROM events_log
            WHERE chapter_id = ?
            ORDER BY timestamp
        """, (chapter_id,))
        
        events = []
        for row in cur.fetchall():
            events.append({
                'event_id': row[0],
                'type': row[1],
                'description': row[2],
                'characters': row[3],
                'location': row[4],
                'timestamp': row[5]
            })
        
        conn.close()
        return events
    
    def get_event_summary(self) -> Dict:
        """获取事件统计摘要"""
        conn = self._get_connection()
        cur = conn.cursor()
        
        # 总事件数
        cur.execute("SELECT COUNT(*) FROM events_log")
        total = cur.fetchone()[0]
        
        # 按类型统计
        cur.execute("SELECT event_type, COUNT(*) FROM events_log GROUP BY event_type")
        by_type = {row[0]: row[1] for row in cur.fetchall()}
        
        # 按章节统计
        cur.execute("SELECT chapter_id, COUNT(*) FROM events_log GROUP BY chapter_id")
        by_chapter = {row[0]: row[1] for row in cur.fetchall() if row[0]}
        
        conn.close()
        return {
            'total': total,
            'by_type': by_type,
            'by_chapter': by_chapter
        }


class BatchWriter:
    """批量写作控制器"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.writer_agent = None  # 将在集成时设置
    
    def _get_connection(self):
        return sqlite3.connect(self.db_path)
    
    def prepare_batch(self, chapter_count: int) -> List[Dict]:
        """准备批量写作任务"""
        conn = self._get_connection()
        cur = conn.cursor()
        
        # 获取当前章节数
        cur.execute("SELECT COUNT(*) FROM chapters")
        current_count = cur.fetchone()[0]
        
        # 生成待写作的章节列表
        tasks = []
        for i in range(chapter_count):
            chapter_num = current_count + i + 1
            tasks.append({
                'chapter_number': chapter_num,
                'chapter_id': f'ch_{chapter_num:03d}',
                'status': 'pending'
            })
        
        conn.close()
        return tasks
    
    def get_pending_beats(self) -> List[Dict]:
        """获取待处理的情节点"""
        conn = self._get_connection()
        cur = conn.cursor()
        
        cur.execute("""
            SELECT id, name, type, description, chapter_id, sequence_order
            FROM beats
            WHERE status = 'pending'
            ORDER BY sequence_order
            LIMIT 10
        """)
        
        beats = []
        for row in cur.fetchall():
            beats.append({
                'id': row[0],
                'name': row[1],
                'type': row[2],
                'description': row[3],
                'chapter_id': row[4],
                'order': row[5]
            })
        
        conn.close()
        return beats
    
    def assign_beats_to_chapter(self, chapter_id: str, beat_ids: List[str]) -> bool:
        """分配情节点到章节"""
        conn = self._get_connection()
        cur = conn.cursor()
        
        try:
            for beat_id in beat_ids:
                cur.execute("""
                    UPDATE beats 
                    SET chapter_id = ?, status = 'in_progress', updated_at = ?
                    WHERE id = ?
                """, (chapter_id, datetime.now().isoformat(), beat_id))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            conn.rollback()
            conn.close()
            return False


# 测试代码
if __name__ == "__main__":
    db_path = r'I:\项目\神工系统\data\story.db'
    
    print("=== Beat Visualizer Test ===")
    bv = BeatVisualizer(db_path)
    seq = bv.get_sequence_summary('test_sequence_001')
    print(f"Sequence: {seq.get('name')}")
    print(f"Stats: {seq.get('stats')}")
    
    curve = bv.get_tension_curve('test_sequence_001')
    print(f"\nTension Curve ({len(curve)} points):")
    for point in curve[:5]:
        print(f"  {point['position']}: {point['beat_name']} ({point['type']}) - {point['tension']}")
    
    print("\n=== Character Visualizer Test ===")
    cv = CharacterVisualizer(db_path)
    chars = cv.get_characters()
    print(f"Characters: {len(chars)}")
    
    print("\n=== Log Visualizer Test ===")
    lv = LogVisualizer(db_path)
    summary = lv.get_event_summary()
    print(f"Total Events: {summary['total']}")
    print(f"By Type: {summary['by_type']}")
    
    print("\n=== Batch Writer Test ===")
    bw = BatchWriter(db_path)
    tasks = bw.prepare_batch(5)
    print(f"Prepared {len(tasks)} tasks")
    
    pending_beats = bw.get_pending_beats()
    print(f"Pending beats: {len(pending_beats)}")
