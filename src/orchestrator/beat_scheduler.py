# -*- coding: utf-8 -*-
"""
Beat Scheduler - 情节点调度器
负责管理故事的关键情节点（Beats）和调度节奏

Beat是故事中的关键情节点，用于：
1. 标记故事的关键转折点
2. 管理章节间的节奏
3. 追踪故事弧线的进度
"""

import json
import sqlite3
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field, asdict
from enum import Enum
import os


class BeatType(Enum):
    """情节点类型"""
    # 幕结构 (Act Structure)
    OPENING_HOOK = "opening_hook"        # 开场钩子
    INCITING_INCIDENT = "inciting_incident"  # 激励事件
    RISING_ACTION = "rising_action"       # 上升动作
    CLIMAX = "climax"                     # 高潮
    FALLING_ACTION = "falling_action"     # 下降动作
    RESOLUTION = "resolution"             # 结局
    
    # 节奏类型 (Pacing)
    TENSION_BUILD = "tension_build"       # 紧张感建立
    TENSION_RELEASE = "tension_release"   # 紧张感释放
    CHARACTER_MOMENT = "character_moment" # 角色时刻
    WORLD_BUILDING = "world_building"     # 世界观展示
    DIALOGUE_HEAVY = "dialogue_heavy"     # 对话密集
    ACTION_SEQUENCE = "action_sequence"   # 动作场景
    
    # 特殊类型
    PLOT_POINT = "plot_point"            # 情节点
    TWIST = "twist"                        # 转折
    REVEAL = "reveal"                     # 揭示
    STAKES_RAISE = "stakes_raise"         #  stakes提升


class BeatStatus(Enum):
    """情节点状态"""
    PENDING = "pending"        # 待执行
    IN_PROGRESS = "in_progress"  # 进行中
    COMPLETED = "completed"    # 已完成
    SKIPPED = "skipped"        # 已跳过
    DELAYED = "delayed"        # 已延迟


@dataclass
class Beat:
    """情节点"""
    id: str
    name: str
    type: str
    description: str
    chapter_id: Optional[str] = None
    sequence_order: int = 0
    
    # 时间/节奏控制
    target_timing: Optional[str] = None  # 目标时机（如"第3章"）
    estimated_length: int = 1000  # 估计字数
    
    # 状态
    status: str = BeatStatus.PENDING.value
    completed_at: Optional[str] = None
    
    # 关联
    prerequisites: List[str] = field(default_factory=list)  # 前置情节点ID
    triggers: List[str] = field(default_factory=list)  # 触发的事件
    
    # 内容
    summary: Optional[str] = None
    notes: Optional[str] = None
    
    # 元数据
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class BeatSequence:
    """情节点序列（Beat Sheet）"""
    id: str
    name: str
    description: str
    
    # 整体结构
    act_count: int = 3  # 幕数
    beats: List[Beat] = field(default_factory=list)
    
    # 元数据
    genre: Optional[str] = None
    target_length: int = 50000  # 目标字数
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class ScheduleConfig:
    """调度配置"""
    beats_per_chapter: int = 3  # 每章的情节点数
    min_chapter_length: int = 1500  # 最小章节字数
    max_chapter_length: int = 3000  # 最大章节字数
    
    # 节奏配置
    tension_curve: str = "standard"  # standard, slow_burn, fast_paced
    pacing_template: str = "three_act"  # three_act, hero_journey, save_the_cat
    
    # 自动调度
    auto_distribute: bool = True  # 自动分配情节点到章节
    allow_skip: bool = True  # 允许跳过情节点


class BeatScheduler:
    """
    情节点调度器
    
    负责：
    1. 创建和管理情节点序列
    2. 将情节点分配到章节
    3. 追踪情节点的执行状态
    4. 提供节奏分析和优化建议
    """
    
    def __init__(
        self,
        db_path: str = None,
        base_dir: str = r"I:\项目\神工系统"
    ):
        """
        初始化Beat Scheduler
        
        Args:
            db_path: 数据库路径
            base_dir: 基础目录
        """
        self.base_dir = base_dir
        self.db_path = db_path or os.path.join(base_dir, "data", "story.db")
        
        # 内存缓存
        self.current_sequence: Optional[BeatSequence] = None
        self.schedule_config = ScheduleConfig()
        
        # 初始化数据库表
        self._init_tables()
    
    def _init_tables(self):
        """初始化数据库表"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 情节点表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS beats (
                id TEXT PRIMARY KEY,
                sequence_id TEXT,
                name TEXT NOT NULL,
                type TEXT NOT NULL,
                description TEXT,
                chapter_id TEXT,
                sequence_order INTEGER,
                target_timing TEXT,
                estimated_length INTEGER,
                status TEXT DEFAULT 'pending',
                completed_at TEXT,
                prerequisites TEXT,
                triggers TEXT,
                summary TEXT,
                notes TEXT,
                created_at TEXT,
                updated_at TEXT
            )
        ''')
        
        # 情节点序列表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS beat_sequences (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT,
                act_count INTEGER DEFAULT 3,
                genre TEXT,
                target_length INTEGER DEFAULT 50000,
                created_at TEXT,
                updated_at TEXT
            )
        ''')
        
        # 调度配置表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS schedule_config (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    # ==================== 序列管理 ====================
    
    def create_sequence(
        self,
        sequence_id: str,
        name: str,
        description: str = "",
        act_count: int = 3,
        genre: str = None,
        target_length: int = 50000
    ) -> BeatSequence:
        """
        创建情节点序列
        
        Args:
            sequence_id: 序列ID
            name: 序列名称
            description: 描述
            act_count: 幕数
            genre: 类型
            target_length: 目标字数
            
        Returns:
            BeatSequence: 创建的序列
        """
        sequence = BeatSequence(
            id=sequence_id,
            name=name,
            description=description,
            act_count=act_count,
            genre=genre,
            target_length=target_length
        )
        
        # 保存到数据库
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO beat_sequences (id, name, description, act_count, genre, target_length, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            sequence.id,
            sequence.name,
            sequence.description,
            sequence.act_count,
            sequence.genre,
            sequence.target_length,
            sequence.created_at,
            sequence.updated_at
        ))
        
        conn.commit()
        conn.close()
        
        self.current_sequence = sequence
        return sequence
    
    def load_sequence(self, sequence_id: str) -> Optional[BeatSequence]:
        """
        加载情节点序列
        
        Args:
            sequence_id: 序列ID
            
        Returns:
            BeatSequence: 序列（如果存在）
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 加载序列
        cursor.execute('SELECT * FROM beat_sequences WHERE id = ?', (sequence_id,))
        row = cursor.fetchone()
        
        if not row:
            conn.close()
            return None
        
        sequence = BeatSequence(
            id=row[0],
            name=row[1],
            description=row[2] or "",
            act_count=row[3] or 3,
            genre=row[4],
            target_length=row[5] or 50000,
            created_at=row[6],
            updated_at=row[7]
        )
        
        # 加载情节点
        cursor.execute(
            'SELECT * FROM beats WHERE sequence_id = ? ORDER BY sequence_order',
            (sequence_id,)
        )
        
        beats = []
        for beat_row in cursor.fetchall():
            beat = Beat(
                id=beat_row[0],
                name=beat_row[2],
                type=beat_row[3],
                description=beat_row[4] or "",
                chapter_id=beat_row[5],
                sequence_order=beat_row[6] or 0,
                target_timing=beat_row[7],
                estimated_length=beat_row[8] or 1000,
                status=beat_row[9] or BeatStatus.PENDING.value,
                completed_at=beat_row[10],
                prerequisites=json.loads(beat_row[11]) if beat_row[11] else [],
                triggers=json.loads(beat_row[12]) if beat_row[12] else [],
                summary=beat_row[13],
                notes=beat_row[14],
                created_at=beat_row[15],
                updated_at=beat_row[16]
            )
            beats.append(beat)
        
        sequence.beats = beats
        conn.close()
        
        self.current_sequence = sequence
        return sequence
    
    # ==================== 情节点管理 ====================
    
    def add_beat(
        self,
        beat_id: str,
        name: str,
        beat_type: str,
        description: str = "",
        chapter_id: str = None,
        sequence_order: int = 0,
        target_timing: str = None,
        estimated_length: int = 1000,
        prerequisites: List[str] = None,
        triggers: List[str] = None
    ) -> Beat:
        """
        添加情节点
        
        Args:
            beat_id: 情节点ID
            name: 名称
            beat_type: 类型
            description: 描述
            chapter_id: 章节ID
            sequence_order: 顺序
            target_timing: 目标时机
            estimated_length: 估计字数
            prerequisites: 前置情节点
            triggers: 触发的事件
            
        Returns:
            Beat: 创建的情节点
        """
        if not self.current_sequence:
            raise ValueError("No active sequence. Create or load a sequence first.")
        
        beat = Beat(
            id=beat_id,
            name=name,
            type=beat_type,
            description=description,
            chapter_id=chapter_id,
            sequence_order=sequence_order,
            target_timing=target_timing,
            estimated_length=estimated_length,
            prerequisites=prerequisites or [],
            triggers=triggers or []
        )
        
        # 保存到数据库
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO beats (
                id, sequence_id, name, type, description, chapter_id, sequence_order,
                target_timing, estimated_length, status, prerequisites, triggers,
                created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            beat.id,
            self.current_sequence.id,
            beat.name,
            beat.type,
            beat.description,
            beat.chapter_id,
            beat.sequence_order,
            beat.target_timing,
            beat.estimated_length,
            beat.status,
            json.dumps(beat.prerequisites),
            json.dumps(beat.triggers),
            beat.created_at,
            beat.updated_at
        ))
        
        conn.commit()
        conn.close()
        
        self.current_sequence.beats.append(beat)
        return beat
    
    def update_beat_status(
        self,
        beat_id: str,
        status: str,
        chapter_id: str = None,
        summary: str = None
    ) -> bool:
        """
        更新情节点状态
        
        Args:
            beat_id: 情节点ID
            status: 新状态
            chapter_id: 章节ID
            summary: 总结
            
        Returns:
            bool: 是否成功
        """
        if not self.current_sequence:
            return False
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        completed_at = datetime.now().isoformat() if status == BeatStatus.COMPLETED.value else None
        
        cursor.execute('''
            UPDATE beats 
            SET status = ?, chapter_id = ?, summary = ?, completed_at = ?, updated_at = ?
            WHERE id = ? AND sequence_id = ?
        ''', (
            status,
            chapter_id,
            summary,
            completed_at,
            datetime.now().isoformat(),
            beat_id,
            self.current_sequence.id
        ))
        
        conn.commit()
        conn.close()
        
        # 更新内存
        for beat in self.current_sequence.beats:
            if beat.id == beat_id:
                beat.status = status
                if chapter_id:
                    beat.chapter_id = chapter_id
                if summary:
                    beat.summary = summary
                if completed_at:
                    beat.completed_at = completed_at
                beat.updated_at = datetime.now().isoformat()
                break
        
        return True
    
    # ==================== 自动调度 ====================
    
    def auto_distribute_beats(self, chapter_count: int) -> Dict[str, List[str]]:
        """
        自动将情节点分配到章节
        
        Args:
            chapter_count: 章节数量
            
        Returns:
            Dict[str, List[str]]: 章节ID到情节点ID列表的映射
        """
        if not self.current_sequence:
            return {}
        
        # 按类型分组
        beats_by_type = {}
        for beat in self.current_sequence.beats:
            if beat.type not in beats_by_type:
                beats_by_type[beat.type] = []
            beats_by_type[beat.type].append(beat)
        
        # 三幕结构分配
        distribution = {}
        
        # Act 1 (0-33%): 开场钩子、激励事件
        act1_chapters = int(chapter_count * 0.33)
        
        # Act 2 (33-66%): 上升动作
        act2_chapters = int(chapter_count * 0.33)
        
        # Act 3 (66-100%): 高潮、结局
        act3_chapters = chapter_count - act1_chapters - act2_chapters
        
        # 按顺序分配
        chapter_assignment = {}
        current_chapter = 1
        
        for beat in self.current_sequence.beats:
            # 根据类型决定分配到哪一幕
            if beat.type in [BeatType.OPENING_HOOK.value, BeatType.INCITING_INCIDENT.value]:
                target_act = 1
            elif beat.type in [BeatType.CLIMAX.value, BeatType.TWIST.value, BeatType.STAKES_RAISE.value]:
                target_act = 3
            else:
                target_act = 2
            
            # 映射到具体章节
            if target_act == 1:
                chapter = min(current_chapter, act1_chapters)
            elif target_act == 2:
                chapter = act1_chapters + min(current_chapter - act1_chapters, act2_chapters)
            else:
                chapter = act1_chapters + act2_chapters + min(current_chapter - act1_chapters - act2_chapters, act3_chapters)
            
            chapter_key = f"chapter_{chapter}"
            if chapter_key not in chapter_assignment:
                chapter_assignment[chapter_key] = []
            chapter_assignment[chapter_key].append(beat.id)
            
            current_chapter += 1
        
        return chapter_assignment
    
    # ==================== 节奏分析 ====================
    
    def analyze_pacing(self) -> Dict[str, Any]:
        """
        分析当前节奏
        
        Returns:
            Dict: 节奏分析结果
        """
        if not self.current_sequence:
            return {"error": "No active sequence"}
        
        beats = self.current_sequence.beats
        
        # 按类型统计
        type_counts = {}
        for beat in beats:
            type_counts[beat.type] = type_counts.get(beat.type, 0) + 1
        
        # 按状态统计
        status_counts = {}
        for beat in beats:
            status_counts[beat.status] = status_counts.get(beat.status, 0) + 1
        
        # 计算完成进度
        completed = sum(1 for b in beats if b.status == BeatStatus.COMPLETED.value)
        total = len(beats)
        progress = (completed / total * 100) if total > 0 else 0
        
        # 预估总字数
        total_estimated = sum(b.estimated_length for b in beats)
        
        return {
            "sequence_id": self.current_sequence.id,
            "sequence_name": self.current_sequence.name,
            "total_beats": total,
            "completed_beats": completed,
            "progress_percent": round(progress, 1),
            "type_distribution": type_counts,
            "status_distribution": status_counts,
            "estimated_total_length": total_estimated,
            "target_length": self.current_sequence.target_length,
            "length_ratio": round(total_estimated / self.current_sequence.target_length, 2) if self.current_sequence.target_length > 0 else 0
        }
    
    def get_pending_beats(self, chapter_id: str = None) -> List[Beat]:
        """
        获取待执行的情节点
        
        Args:
            chapter_id: 章节ID（可选）
            
        Returns:
            List[Beat]: 待执行的情节点列表
        """
        if not self.current_sequence:
            return []
        
        pending = []
        for beat in self.current_sequence.beats:
            if beat.status == BeatStatus.PENDING.value:
                # 检查前置条件是否满足
                prereqs_met = all(
                    prereq_id in [b.id for b in self.current_sequence.beats 
                                 if b.status == BeatStatus.COMPLETED.value]
                    for prereq_id in beat.prerequisites
                )
                
                if prereqs_met:
                    if chapter_id is None or beat.chapter_id == chapter_id:
                        pending.append(beat)
        
        return pending
    
    def get_next_beat(self) -> Optional[Beat]:
        """
        获取下一个应该执行的情节点
        
        Returns:
            Beat: 下一个情节点（如果有）
        """
        pending = self.get_pending_beats()
        
        # 按顺序排序后返回第一个
        pending.sort(key=lambda b: b.sequence_order)
        
        return pending[0] if pending else None
    
    # ==================== 预设模板 ====================
    
    @staticmethod
    def generate_standard_beat_sheet() -> List[Dict]:
        """
        生成标准三幕情节点模板
        
        Returns:
            List[Dict]: 情节点列表
        """
        return [
            {
                "type": BeatType.OPENING_HOOK.value,
                "name": "开场钩子",
                "description": "以一个引人入胜的场景或问题开场，吸引读者"
            },
            {
                "type": BeatType.INCITING_INCIDENT.value,
                "name": "激励事件",
                "description": "打破主角平凡生活的关键事件"
            },
            {
                "type": BeatType.RISING_ACTION.value,
                "name": "上升动作1",
                "description": "主角开始面对挑战"
            },
            {
                "type": BeatType.TENSION_BUILD.value,
                "name": "紧张感建立",
                "description": " stakes升高，冲突加剧"
            },
            {
                "type": BeatType.MIDPOINT.value if hasattr(BeatType, 'MIDPOINT') else BeatType.PLOT_POINT.value,
                "name": "中点",
                "description": "故事进入新阶段，揭示更多信息"
            },
            {
                "type": BeatType.TENSION_BUILD.value,
                "name": "紧张感建立2",
                "description": "危机逼近"
            },
            {
                "type": BeatType.TWIST.value,
                "name": "重大转折",
                "description": "计划失败或真相揭露"
            },
            {
                "type": BeatType.CLIMAX.value,
                "name": "高潮",
                "description": "故事最高潮时刻"
            },
            {
                "type": BeatType.FALLING_ACTION.value,
                "name": "下降动作",
                "description": "高潮后的解决"
            },
            {
                "type": BeatType.RESOLUTION.value,
                "name": "结局",
                "description": "故事结束，交代后续"
            }
        ]


# 使用示例
if __name__ == "__main__":
    # 创建调度器
    scheduler = BeatScheduler()
    
    # 创建情节点序列
    sequence = scheduler.create_sequence(
        sequence_id="story_001",
        name="我的小说情节点序列",
        description="测试用序列",
        act_count=3,
        target_length=50000
    )
    
    # 使用模板添加情节点
    template = BeatScheduler.generate_standard_beat_sheet()
    for i, beat_template in enumerate(template):
        scheduler.add_beat(
            beat_id=f"beat_{i+1}",
            name=beat_template["name"],
            beat_type=beat_template["type"],
            description=beat_template["description"],
            sequence_order=i + 1,
            estimated_length=1500
        )
    
    # 分析节奏
    analysis = scheduler.analyze_pacing()
    print("节奏分析:", json.dumps(analysis, ensure_ascii=False, indent=2))
    
    # 获取下一个情节点
    next_beat = scheduler.get_next_beat()
    if next_beat:
        print(f"下一个情节点: {next_beat.name}")
    
    # 自动分配到章节
    distribution = scheduler.auto_distribute_beats(10)
    print("章节分配:", json.dumps(distribution, ensure_ascii=False, indent=2))
