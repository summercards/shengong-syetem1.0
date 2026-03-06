# -*- coding: utf-8 -*-
"""
Character State Manager - 角色状态管理器
负责读写角色状态（YAML + SQLite）
"""

import os
import yaml
import sqlite3
import json
import tempfile
import shutil
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path


@dataclass
class CharacterState:
    """角色状态"""
    char_id: str
    name: str
    archetype: str = ""
    core_motive: str = ""
    
    # 静态信息
    static_profile: Dict = field(default_factory=dict)
    
    # 动态状态
    location: str = "unknown"
    physical_health: int = 100      # 0-100
    mental_state: str = "stable"    # stable, anxious, depressed, excited, etc.
    emotional_state: Dict = field(default_factory=dict)
    
    # 关系
    relationships: Dict = field(default_factory=dict)  # {char_id: {trust: 0, hostility: 0}}
    
    # 元数据
    created_at: str = ""
    updated_at: str = ""


class CharacterStateManager:
    """
    角色状态管理器
    
    功能：
    1. 读取/更新角色 YAML 文件
    2. 与 SQLite 数据库同步
    3. 原子写入（防止文件损坏）
    """
    
    def __init__(self, base_dir: str = None):
        """
        初始化
        
        Args:
            base_dir: 项目根目录
        """
        self.base_dir = base_dir or r"I:\项目\神工系统"
        self.characters_dir = os.path.join(self.base_dir, "data", "characters")
        self.db_path = os.path.join(self.base_dir, "data", "story.db")
        
        # 确保目录存在
        os.makedirs(self.characters_dir, exist_ok=True)
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        # 初始化数据库
        self._init_database()
    
    def _init_database(self):
        """初始化数据库"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 角色状态表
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
        
        conn.commit()
        conn.close()
    
    def _get_yaml_path(self, char_id: str) -> str:
        """获取角色 YAML 文件路径"""
        return os.path.join(self.characters_dir, f"{char_id}.yaml")
    
    def atomic_write_yaml(self, path: str, data: Dict) -> bool:
        """
        原子写入 YAML
        
        Args:
            path: 文件路径
            data: 数据
            
        Returns:
            bool: 是否成功
        """
        try:
            dirn = os.path.dirname(path)
            fd, tmp = tempfile.mkstemp(dir=dirn, prefix=".tmp_", suffix=".yaml")
            os.close(fd)
            
            with open(tmp, 'w', encoding='utf-8') as f:
                yaml.dump(data, f, allow_unicode=True, default_flow_style=False)
            
            shutil.move(tmp, path)
            return True
            
        except Exception as e:
            # 清理临时文件
            if 'tmp' in locals() and os.path.exists(tmp):
                os.remove(tmp)
            
            # 回滚数据库
            print(f"原子写入失败: {e}")
            return False
    
    def create_character(self, char_id: str, name: str, archetype: str = "", 
                        core_motive: str = "", static_profile: Dict = None) -> bool:
        """
        创建角色
        
        Args:
            char_id: 角色ID
            name: 角色名
            archetype: 原型
            core_motive: 核心动机
            static_profile: 静态档案
            
        Returns:
            bool: 是否成功
        """
        now = datetime.now().isoformat()
        
        state = {
            "char_id": char_id,
            "name": name,
            "archetype": archetype,
            "core_motive": core_motive,
            "static_profile": static_profile or {},
            "location": "unknown",
            "physical_health": 100,
            "mental_state": "stable",
            "emotional_state": {},
            "relationships": {},
            "created_at": now,
            "updated_at": now
        }
        
        # 写入 YAML
        yaml_path = self._get_yaml_path(char_id)
        if not self.atomic_write_yaml(yaml_path, state):
            return False
        
        # 写入数据库
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO character_states 
            (char_id, name, archetype, core_motive, static_profile, location, 
             physical_health, mental_state, emotional_state, relationships, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            char_id, name, archetype, core_motive,
            json.dumps(state["static_profile"]),
            state["location"], state["physical_health"], state["mental_state"],
            json.dumps(state["emotional_state"]),
            json.dumps(state["relationships"]),
            state["created_at"], state["updated_at"]
        ))
        
        conn.commit()
        conn.close()
        
        return True
    
    def read_character(self, char_id: str) -> Optional[Dict]:
        """
        读取角色状态
        
        Args:
            char_id: 角色ID
            
        Returns:
            Optional[Dict]: 角色状态
        """
        # 优先从 YAML 读取
        yaml_path = self._get_yaml_path(char_id)
        
        if os.path.exists(yaml_path):
            with open(yaml_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        
        # 回退到数据库
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM character_states WHERE char_id = ?', (char_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                "char_id": row[0],
                "name": row[1],
                "archetype": row[2],
                "core_motive": row[3],
                "static_profile": json.loads(row[4]),
                "location": row[5],
                "physical_health": row[6],
                "mental_state": row[7],
                "emotional_state": json.loads(row[8]),
                "relationships": json.loads(row[9]),
                "created_at": row[10],
                "updated_at": row[11]
            }
        
        return None
    
    def update_character(self, char_id: str, updates: Dict) -> bool:
        """
        更新角色状态
        
        Args:
            char_id: 角色ID
            updates: 更新内容
            
        Returns:
            bool: 是否成功
        """
        # 读取当前状态
        state = self.read_character(char_id)
        if not state:
            return False
        
        # 更新
        state.update(updates)
        state["updated_at"] = datetime.now().isoformat()
        
        # 写入 YAML
        yaml_path = self._get_yaml_path(char_id)
        if not self.atomic_write_yaml(yaml_path, state):
            return False
        
        # 更新数据库
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE character_states SET
                location = ?,
                physical_health = ?,
                mental_state = ?,
                emotional_state = ?,
                relationships = ?,
                updated_at = ?
            WHERE char_id = ?
        ''', (
            state["location"],
            state["physical_health"],
            state["mental_state"],
            json.dumps(state["emotional_state"]),
            json.dumps(state["relationships"]),
            state["updated_at"],
            char_id
        ))
        
        conn.commit()
        conn.close()
        
        return True
    
    def update_location(self, char_id: str, location: str) -> bool:
        """更新位置"""
        return self.update_character(char_id, {"location": location})
    
    def update_health(self, char_id: str, health_delta: int) -> bool:
        """更新健康值"""
        state = self.read_character(char_id)
        if not state:
            return False
        
        new_health = max(0, min(100, state["physical_health"] + health_delta))
        return self.update_character(char_id, {"physical_health": new_health})
    
    def update_mental_state(self, char_id: str, mental_state: str) -> bool:
        """更新心理状态"""
        return self.update_character(char_id, {"mental_state": mental_state})
    
    def update_relationship(self, char_id_a: str, char_id_b: str, 
                          trust_delta: int = 0, hostility_delta: int = 0) -> bool:
        """
        更新角色关系
        
        Args:
            char_id_a: 角色A
            char_id_b: 角色B
            trust_delta: 信任变化
            hostility_delta: 敌意变化
            
        Returns:
            bool: 是否成功
        """
        state_a = self.read_character(char_id_a)
        state_b = self.read_character(char_id_b)
        
        if not state_a or not state_b:
            return False
        
        # 更新 A 对 B 的关系
        if char_id_b not in state_a["relationships"]:
            state_a["relationships"][char_id_b] = {"trust": 0, "hostility": 0}
        
        state_a["relationships"][char_id_b]["trust"] += trust_delta
        state_a["relationships"][char_id_b]["hostility"] += hostility_delta
        
        # 更新 B 对 A 的关系（对称）
        if char_id_a not in state_b["relationships"]:
            state_b["relationships"][char_id_a] = {"trust": 0, "hostility": 0}
        
        state_b["relationships"][char_id_a]["trust"] += trust_delta
        state_b["relationships"][char_id_a]["hostility"] += hostility_delta
        
        # 保存
        self.update_character(char_id_a, {"relationships": state_a["relationships"]})
        self.update_character(char_id_b, {"relationships": state_b["relationships"]})
        
        return True
    
    def list_characters(self) -> List[str]:
        """列出所有角色"""
        if os.path.exists(self.characters_dir):
            files = os.listdir(self.characters_dir)
            return [f.replace('.yaml', '') for f in files if f.endswith('.yaml')]
        return []


if __name__ == "__main__":
    manager = CharacterStateManager()
    
    # 测试创建角色
    print("创建测试角色...")
    success = manager.create_character(
        char_id="char_001",
        name="测试角色",
        archetype="英雄",
        core_motive="拯救世界"
    )
    print(f"创建结果: {success}")
    
    # 读取
    char = manager.read_character("char_001")
    print(f"角色状态: {char}")
    
    # 更新
    manager.update_location("char_001", "王宫")
    manager.update_health("char_001", -10)
    
    # 再次读取
    char = manager.read_character("char_001")
    print(f"更新后: {char}")
