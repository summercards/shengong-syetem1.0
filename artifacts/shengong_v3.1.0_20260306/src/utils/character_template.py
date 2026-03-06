# -*- coding: utf-8 -*-
"""
P0-2: 角色模板生成器
生成角色 YAML 模板（static_profile + dynamic_state）
"""

import os
import yaml
from typing import Dict, List, Any
from dataclasses import dataclass, field
from datetime import datetime


# 角色原型模板
ARCHETYPE_TEMPLATES = {
    "hero": {
        "name": "英雄",
        "core_motive": "拯救/保护",
        "strengths": ["勇敢", "正直", "坚持"],
        "weaknesses": ["过度责任感", "忽视自身"],
        "arc": "从自我怀疑到自我认同"
    },
    "mentor": {
        "name": "导师",
        "core_motive": "传承/指导",
        "strengths": ["智慧", "耐心", "经验"],
        "weaknesses": ["过度保护", "难以放手"],
        "arc": "从掌控到信任"
    },
    "trickster": {
        "name": "骗子/ joker",
        "core_motive": "自由/娱乐",
        "strengths": ["机智", "灵活", "创意"],
        "weaknesses": ["不可靠", "逃避责任"],
        "arc": "从自私到责任"
    },
    "shadow": {
        "name": "反派",
        "core_motive": "权力/复仇",
        "strengths": ["决心", "资源", "魅力"],
        "weaknesses": ["执念", "孤独"],
        "arc": "从毁灭到救赎"
    },
    "lover": {
        "name": "爱人",
        "core_motive": "连接/被爱",
        "strengths": ["热情", "忠诚", "牺牲"],
        "weaknesses": ["依赖", "嫉妒"],
        "arc": "从依赖到独立"
    }
}


@dataclass
class CharacterTemplate:
    """角色模板"""
    char_id: str = ""
    name: str = ""
    archetype: str = ""
    core_motive: str = ""
    
    # 静态档案 (static_profile)
    age: int = 0
    gender: str = ""
    appearance: str = ""
    personality: str = ""
    background: str = ""
    strengths: List[str] = field(default_factory=list)
    weaknesses: List[str] = field(default_factory=list)
    
    # 动态状态 (dynamic_state)
    location: str = "unknown"
    physical_health: int = 100
    mental_state: str = "stable"
    emotional_state: Dict = field(default_factory=dict)
    relationships: Dict = field(default_factory=dict)
    inventory: List[str] = field(default_factory=list)
    knowledge: List[str] = field(default_factory=list)  # 已知线索
    
    # 故事相关
    role_in_story: str = ""
    character_arc: str = ""
    first_appearance: str = ""


class CharacterTemplateGenerator:
    """
    角色模板生成器
    
    生成符合系统要求的角色 YAML 文件
    """
    
    def __init__(self, output_dir: str = None):
        self.base_dir = r"I:\项目\神工系统"
        self.output_dir = output_dir or os.path.join(self.base_dir, "data", "characters")
        os.makedirs(self.output_dir, exist_ok=True)
    
    def generate_template(self, name: str, archetype: str) -> Dict:
        """
        生成角色模板
        
        Args:
            name: 角色名
            archetype: 原型
            
        Returns:
            Dict: 角色数据
        """
        archetype_info = ARCHETYPE_TEMPLATES.get(archetype, {})
        
        now = datetime.now().isoformat()
        
        char_data = {
            # 基本信息
            "char_id": "",
            "name": name,
            "archetype": archetype,
            "core_motive": archetype_info.get("core_motive", ""),
            
            # 静态档案
            "static_profile": {
                "age": 0,
                "gender": "",
                "appearance": "",
                "personality": "",
                "background": "",
                "strengths": archetype_info.get("strengths", []),
                "weaknesses": archetype_info.get("weaknesses", []),
                "character_arc": archetype_info.get("arc", "")
            },
            
            # 动态状态
            "dynamic_state": {
                "location": "unknown",
                "physical_health": 100,
                "mental_state": "stable",
                "emotional_state": {},
                "relationships": {},
                "inventory": [],
                "knowledge": []
            },
            
            # 元数据
            "created_at": now,
            "updated_at": now
        }
        
        return char_data
    
    def create_character_file(self, char_id: str, name: str, archetype: str) -> str:
        """
        创建角色文件
        
        Args:
            char_id: 角色ID
            name: 角色名
            archetype: 原型
            
        Returns:
            str: 文件路径
        """
        char_data = self.generate_template(name, archetype)
        char_data["char_id"] = char_id
        
        # 保存
        output_path = os.path.join(self.output_dir, f"{char_id}.yaml")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            yaml.dump(char_data, f, allow_unicode=True, default_flow_style=False)
        
        return output_path
    
    def list_archetypes(self) -> List[str]:
        """列出可用原型"""
        return list(ARCHETYPE_TEMPLATES.keys())
    
    def load_character(self, char_id: str) -> Dict:
        """加载角色"""
        path = os.path.join(self.output_dir, f"{char_id}.yaml")
        
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        return {}


# 默认角色模板
DEFAULT_CHARACTER_TEMPLATE = {
    "char_id": "",
    "name": "",
    "archetype": "",
    "core_motive": "",
    
    "static_profile": {
        "age": 0,
        "gender": "",
        "appearance": "",
        "personality": "",
        "background": "",
        "strengths": [],
        "weaknesses": [],
        "character_arc": ""
    },
    
    "dynamic_state": {
        "location": "unknown",
        "physical_health": 100,
        "mental_state": "stable",
        "emotional_state": {},
        "relationships": {},
        "inventory": [],
        "knowledge": []
    },
    
    "created_at": "",
    "updated_at": ""
}


if __name__ == "__main__":
    generator = CharacterTemplateGenerator()
    
    # 列出可用原型
    print("可用角色原型:")
    for arch in generator.list_archetypes():
        print(f"  - {arch}")
    
    # 创建测试角色
    print("\n创建测试角色...")
    path = generator.create_character_file("char_hero", "英雄主角", "hero")
    print(f"已创建: {path}")
    
    # 加载验证
    char = generator.load_character("char_hero")
    print(f"角色名: {char.get('name')}")
    print(f"原型: {char.get('archetype')}")
    print(f"动机: {char.get('core_motive')}")
