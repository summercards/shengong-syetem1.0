# -*- coding: utf-8 -*-
"""
Orchestrator - 核心编排器
负责协调 Writer、Critic、LoreKeeper 等 Agent 的工作流程
"""

import os
import yaml
import sqlite3
import json
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum


class RunState(Enum):
    """运行状态"""
    IDLE = "idle"
    RUNNING = "running"
    PAUSED = "paused"
    BLOCKED = "blocked"
    COMPLETED = "completed"


@dataclass
class AutoRunConfig:
    """自动运行配置"""
    enabled: bool = False
    max_chapters_per_run: int = 3
    pause_on_high_risk: bool = True
    risk_threshold: float = 0.7


@dataclass
class OrchestratorState:
    """编排器状态"""
    state: RunState = RunState.IDLE
    current_chapter: int = 0
    total_chapters: int = 0
    chapters_completed: int = 0
    last_error: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class Orchestrator:
    """
    核心编排器 - 负责协调整个小说生成流程
    """
    
    def __init__(self, config_path: str = None, db_path: str = None):
        """
        初始化 Orchestrator
        
        Args:
            config_path: 配置文件路径
            db_path: 数据库路径
        """
        self.base_dir = r"I:\项目\神工系统"
        self.config_path = config_path or os.path.join(self.base_dir, "config", "world_setting.yaml")
        self.db_path = db_path or os.path.join(self.base_dir, "data", "story.db")
        
        # 加载配置
        self.config = self._load_config()
        self.auto_run_config = self._load_auto_run_config()
        
        # 状态
        self.state = OrchestratorState()
        
        # Agent 引用
        self.writer = None
        self.critic = None
        self.lore_keeper = None
    
    def _load_config(self) -> Dict:
        """加载配置文件"""
        if os.path.exists(self.config_path):
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f) or {}
        return {}
    
    def _load_auto_run_config(self) -> AutoRunConfig:
        """加载自动运行配置"""
        auto_run = self.config.get('auto_run', {})
        return AutoRunConfig(
            enabled=auto_run.get('enabled', False),
            max_chapters_per_run=auto_run.get('max_chapters_per_run', 3),
            pause_on_high_risk=auto_run.get('pause_on_high_risk', True),
            risk_threshold=auto_run.get('risk_threshold', 0.7)
        )
    
    def initialize(self) -> bool:
        """
        初始化系统
        
        Returns:
            bool: 初始化是否成功
        """
        try:
            # 确保目录存在
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
            
            # 初始化数据库
            self._init_database()
            
            self.state.state = RunState.IDLE
            return True
            
        except Exception as e:
            self.state.last_error = str(e)
            return False
    
    def _init_database(self):
        """初始化数据库"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 创建必要的表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS events_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chapter_id TEXT,
                summary TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS world_graph_edges (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_node TEXT,
                target_node TEXT,
                relation_type TEXT,
                weight REAL DEFAULT 1.0,
                chapter_id TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS character_relationships (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                char_id_a TEXT,
                char_id_b TEXT,
                trust_delta INTEGER DEFAULT 0,
                hostility_delta INTEGER DEFAULT 0,
                chapter_id TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS foreshadowing_ledger (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                clue_id TEXT UNIQUE,
                description TEXT,
                status TEXT DEFAULT 'active',
                created_chapter TEXT,
                resolved_chapter TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def check_should_pause(self, risk_score: float) -> bool:
        """
        检查是否应该暂停
        
        Args:
            risk_score: 风险评分 (0-1)
            
        Returns:
            bool: 是否应该暂停
        """
        if not self.auto_run_config.pause_on_high_risk:
            return False
        
        return risk_score > self.auto_run_config.risk_threshold
    
    def can_continue(self) -> bool:
        """
        检查是否可以继续执行
        
        Returns:
            bool: 是否可以继续
        """
        if self.state.state == RunState.BLOCKED:
            return False
        
        if self.state.chapters_completed >= self.auto_run_config.max_chapters_per_run:
            return False
        
        return True
    
    def start_chapter(self, chapter_id: str, chapter_context: Dict) -> Dict:
        """
        开始生成章节
        
        Args:
            chapter_id: 章节ID
            chapter_context: 章节上下文
            
        Returns:
            Dict: 执行结果
        """
        self.state.state = RunState.RUNNING
        self.state.current_chapter += 1
        
        if not self.state.started_at:
            self.state.started_at = datetime.now()
        
        result = {
            "chapter_id": chapter_id,
            "status": "started",
            "timestamp": datetime.now().isoformat()
        }
        
        return result
    
    def run_writer(self, prompt: str) -> str:
        """
        运行 Writer Agent 生成内容
        
        Args:
            prompt: 写作提示
            
        Returns:
            str: 生成的内容
        """
        # TODO: 实现 Writer Agent 调用
        return ""
    
    def run_critic(self, content: str, genre_rules: str) -> Dict:
        """
        运行 Critic Agent 审查内容
        
        Args:
            content: 待审查内容
            genre_rules: 类型规则
            
        Returns:
            Dict: 审查结果
        """
        # TODO: 实现 Critic Agent 调用
        return {
            "approved": True,
            "risk_score": 0.0,
            "issues": []
        }
    
    def save_to_lore_keeper(self, chapter_data: Dict) -> bool:
        """
        保存到 LoreKeeper
        
        Args:
            chapter_data: 章节数据
            
        Returns:
            bool: 保存是否成功
        """
        # TODO: 实现 LoreKeeper 保存
        return True
    
    def complete_chapter(self, chapter_id: str) -> bool:
        """
        完成章节
        
        Args:
            chapter_id: 章节ID
            
        Returns:
            bool: 是否成功
        """
        self.state.chapters_completed += 1
        
        if self.state.chapters_completed >= self.auto_run_config.max_chapters_per_run:
            self.state.state = RunState.COMPLETED
            self.state.completed_at = datetime.now()
        
        return True
    
    def get_status(self) -> Dict:
        """
        获取当前状态
        
        Returns:
            Dict: 状态信息
        """
        return {
            "state": self.state.state.value,
            "current_chapter": self.state.current_chapter,
            "chapters_completed": self.state.chapters_completed,
            "max_chapters": self.auto_run_config.max_chapters_per_run,
            "auto_run_enabled": self.auto_run_config.enabled,
            "can_continue": self.can_continue(),
            "last_error": self.state.last_error
        }


# 配置示例
CONFIG_EXAMPLE = {
    "project": "神工系统",
    "version": "3.1",
    "auto_run": {
        "enabled": False,
        "max_chapters_per_run": 3,
        "pause_on_high_risk": True,
        "risk_threshold": 0.7
    },
    "logline": "一句话世界观",
    "genre_rules": "类型规则"
}


if __name__ == "__main__":
    # 测试
    orchestrator = Orchestrator()
    if orchestrator.initialize():
        print("Orchestrator 初始化成功")
        print(f"状态: {orchestrator.get_status()}")
    else:
        print(f"初始化失败: {orchestrator.state.last_error}")
