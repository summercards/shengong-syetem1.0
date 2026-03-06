# -*- coding: utf-8 -*-
"""
P0-1: 世界观设定生成器
根据 Logline 和 Genre Rules 生成世界设置
"""

import os
import yaml
from typing import Dict, Any, List
from dataclasses import dataclass, field


@dataclass
class WorldSetting:
    """世界观设置"""
    logline: str                          # 一句话世界观
    genre_rules: str                      # 类型规则
    allowed_genres: List[str] = field(default_factory=list)  # 允许的类型
    prohibited_elements: List[str] = field(default_factory=list)  # 禁止元素
    tone: str = "neutral"               # 基调
    themes: List[str] = field(default_factory=list)  # 主题
    
    # 世界设定
    setting_name: str = ""               # 世界名称
    time_period: str = ""                # 时间设定
    location: str = ""                  # 地点设定
    technology_level: str = ""           # 科技水平
    magic_system: str = ""               # 魔法/超自然系统
    
    # 社会设定
    major_factions: List[Dict] = field(default_factory=list)  # 主要势力
    social_structure: str = ""           # 社会结构
    conflicts: List[str] = field(default_factory=list)  # 主要冲突


class WorldSettingGenerator:
    """
    世界观设定生成器
    
    根据 Logline 和 Genre Rules 生成完整的 world_setting.yaml
    """
    
    def __init__(self, output_dir: str = None):
        self.base_dir = r"I:\项目\神工系统"
        self.output_dir = output_dir or os.path.join(self.base_dir, "config")
        os.makedirs(self.output_dir, exist_ok=True)
    
    def generate(self, logline: str, genre_rules: str) -> Dict[str, Any]:
        """
        生成世界观设定
        
        Args:
            logline: 一句话世界观
            genre_rules: 类型规则
            
        Returns:
            Dict: 世界观设定字典
        """
        # TODO: 使用 LLM 生成真实内容
        # 这里基于输入生成基础结构
        
        setting = {
            "logline": logline,
            "genre_rules": genre_rules,
            "project": {
                "name": "神工系统",
                "version": "3.1"
            },
            "world": {
                "setting_name": "待生成",
                "time_period": "待确定",
                "location": "待确定",
                "technology_level": "待确定",
                "magic_system": "待确定"
            },
            "genre": {
                "allowed_genres": ["fantasy", "sci-fi", "mystery"],
                "prohibited_elements": ["抄袭", "融梗"],
                "tone": "待确定",
                "themes": []
            },
            "factions": [],
            "conflicts": [],
            "auto_run": {
                "enabled": False,
                "max_chapters_per_run": 3,
                "pause_on_high_risk": True,
                "risk_threshold": 0.7
            },
            "beat_scheduler": {
                "story_beats": {
                    "hook": {"type": "fixed", "value": 1},
                    "first_payoff": {"type": "range", "min": 2, "max": 4},
                    "mini_climax": {"type": "range", "min": 8, "max": 12},
                    "arc_climax": {"type": "range", "min": 25, "max": 35}
                }
            }
        }
        
        return setting
    
    def save(self, setting: Dict, filename: str = "world_setting.yaml") -> str:
        """保存到文件"""
        output_path = os.path.join(self.output_dir, filename)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            yaml.dump(setting, f, allow_unicode=True, default_flow_style=False)
        
        return output_path
    
    def load(self, filename: str = "world_setting.yaml") -> Dict:
        """加载现有配置"""
        path = os.path.join(self.output_dir, filename)
        
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        return {}


# 默认世界观模板
DEFAULT_WORLD_SETTING = {
    "logline": "",
    "genre_rules": "",
    "project": {
        "name": "神工系统",
        "version": "3.1"
    },
    "world": {
        "setting_name": "",
        "time_period": "",
        "location": "",
        "technology_level": "",
        "magic_system": ""
    },
    "genre": {
        "allowed_genres": [],
        "prohibited_elements": [],
        "tone": "neutral",
        "themes": []
    },
    "factions": [],
    "conflicts": [],
    "auto_run": {
        "enabled": False,
        "max_chapters_per_run": 3,
        "pause_on_high_risk": True,
        "risk_threshold": 0.7
    },
    "beat_scheduler": {
        "story_beats": {
            "hook": {"type": "fixed", "value": 1},
            "first_payoff": {"type": "range", "min": 2, "max": 4},
            "mini_climax": {"type": "range", "min": 8, "max": 12},
            "arc_climax": {"type": "range", "min": 25, "max": 35}
        }
    }
}


if __name__ == "__main__":
    generator = WorldSettingGenerator()
    
    # 测试生成
    logline = "一个AI创造世界的故事"
    genre_rules = "科幻/奇幻混合，禁止抄袭"
    
    setting = generator.generate(logline, genre_rules)
    print("生成的世界观设定:")
    print(yaml.dump(setting, allow_unicode=True, default_flow_style=False))
    
    # 保存
    path = generator.save(setting)
    print(f"\n已保存到: {path}")
