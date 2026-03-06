# -*- coding: utf-8 -*-
"""
Writer Agent - 写作智能体
负责生成小说章节内容
"""

import os
import json
import yaml
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class WritingStyle(Enum):
    """写作风格"""
    NARRATIVE = "narrative"      # 叙述式
    DIALOGUE = "dialogue"        # 对话式
    MIXED = "mixed"              # 混合式


@dataclass
class ChapterContext:
    """章节上下文"""
    chapter_id: str
    chapter_number: int
    title: str
    logline: str                          # 世界观一句话
    genre_rules: str                      # 类型规则
    previous_summary: str                 # 前章摘要
    character_states: List[Dict]           # 角色状态列表
    beat_type: str = "normal"              # Beat类型: hook, normal, climax, etc.
    target_length: int = 2000             # 目标字数


@dataclass
class WritingResult:
    """写作结果"""
    chapter_id: str
    content: str
    word_count: int
    characters_mentioned: List[str] = field(default_factory=list)
    events: List[str] = field(default_factory=list)
    metadata: Dict = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


class WriterAgent:
    """
    Writer Agent - 负责生成小说章节内容
    
    功能：
    1. 根据 Prompt 模板生成章节内容
    2. 整合 Logline、前章摘要、角色状态等信息
    3. 控制输出长度和风格
    """
    
    def __init__(
        self,
        config_path: str = None,
        prompt_template_path: str = None,
        max_tokens: int = 4000
    ):
        """
        初始化 Writer Agent
        
        Args:
            config_path: 配置文件路径
            prompt_template_path: Prompt 模板路径
            max_tokens: 最大 token 数
        """
        self.base_dir = r"I:\项目\神工系统"
        self.config_path = config_path or os.path.join(self.base_dir, "config", "world_setting.yaml")
        self.prompt_template_path = prompt_template_path
        
        # 加载配置
        self.config = self._load_config()
        self.max_tokens = max_tokens
        
        # 角色状态缓存
        self._character_cache = {}
    
    def _load_config(self) -> Dict:
        """加载配置"""
        if os.path.exists(self.config_path):
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f) or {}
        return {}
    
    def _load_character_states(self, characters: List[str]) -> List[Dict]:
        """
        加载角色状态
        
        Args:
            characters: 角色ID列表
            
        Returns:
            List[Dict]: 角色状态列表
        """
        characters_data = []
        chars_dir = os.path.join(self.base_dir, "data", "characters")
        
        if not os.path.exists(chars_dir):
            return []
        
        for char_id in characters:
            char_file = os.path.join(chars_dir, f"{char_id}.yaml")
            if os.path.exists(char_file):
                with open(char_file, 'r', encoding='utf-8') as f:
                    characters_data.append(yaml.safe_load(f))
            else:
                # 尝试从数据库加载
                characters_data.append({"char_id": char_id, "status": "unknown"})
        
        return characters_data
    
    def build_prompt(self, context: ChapterContext) -> str:
        """
        构建写作 Prompt
        
        Args:
            context: 章节上下文
            
        Returns:
            str: 完整的 Prompt
        """
        # 加载角色状态
        character_info = ""
        if context.character_states:
            for char in context.character_states:
                character_info += f"\n角色: {char.get('name', '未知')}"
                character_info += f"\n  - 当前位置: {char.get('location', '未知')}"
                character_info += f"\n  - 心理状态: {char.get('mental_state', '未知')}"
                character_info += f"\n  - 物理状态: {char.get('physical_health', '未知')}"
        
        # 构建 Prompt
        prompt = f"""你是小说作家 Agent，负责根据以下信息创作章节。

## 世界观 (Logline)
{context.logline}

## 类型规则 (Genre Rules)
{context.genre_rules}

## 章节信息
- 章节ID: {context.chapter_id}
- 章节序号: {context.chapter_number}
- 章节标题: {context.title}
- Beat类型: {context.beat_type}

## 前章摘要
{context.previous_summary}

## 当前角色状态
{character_info}

## 写作要求
1. 字数要求: 约 {context.target_length} 字
2. 必须遵守类型规则
3. 角色行为必须符合其性格和当前状态
4. 必须推进剧情发展
5. 注意伏笔和线索的铺设

请开始创作章节内容：
"""
        return prompt
    
    def generate(self, context: ChapterContext) -> WritingResult:
        """
        生成章节内容
        
        Args:
            context: 章节上下文
            
        Returns:
            WritingResult: 写作结果
        """
        # 构建 Prompt
        prompt = self.build_prompt(context)
        
        # TODO: 调用 LLM API 生成内容
        # 这里返回模拟结果
        # 生成模拟内容
        content = self._generate_mock_content(context)
        
        #角色和事件
        characters = self._extract_characters(content)
        events = self._extract_events(content)
        
        return WritingResult(
            chapter_id=context.chapter_id,
            content=content,
            word_count=len(content),
            characters_mentioned=characters,
            events=events,
            metadata={
                "chapter_number": context.chapter_number,
                "beat_type": context.beat_type,
                "target_length": context.target_length
            }
        )
    
    def _generate_mock_content(self, context: ChapterContext) -> str:
        """生成模拟内容（TODO: 替换为真实 LLM 调用）"""
        return f"""第{context.chapter_number}章 {context.title}

（此内容由 Writer Agent 自动生成）

故事在前一章的基础上继续发展...
{context.previous_summary}

在本章中，角色们将面对新的挑战和机遇...

（字数: 约 {context.target_length} 字）
"""
    
    def _extract_characters(self, content: str) -> List[str]:
        """提取内容中提到的角色"""
        # TODO: 实现角色提取逻辑
        # 可以使用 NER 或关键词匹配
        return []
    
    def _extract_events(self, content: str) -> List[str]:
        """提取内容中的事件"""
        # TODO: 实现事件提取逻辑
        return []
    
    def validate_content(self, content: str, genre_rules: str) -> Dict[str, Any]:
        """
        验证内容（基本检查）
        
        Args:
            content: 待验证内容
            genre_rules: 类型规则
            
        Returns:
            Dict: 验证结果
        """
        issues = []
        
        # 检查长度
        if len(content) < 500:
            issues.append("内容过短")
        
        # TODO: 添加更多验证规则
        
        return {
            "valid": len(issues) == 0,
            "issues": issues
        }
    
    def save_output(self, result: WritingResult, output_dir: str = None) -> str:
        """
        保存输出
        
        Args:
            result: 写作结果
            output_dir: 输出目录
            
        Returns:
            str: 输出文件路径
        """
        output_dir = output_dir or os.path.join(self.base_dir, "output")
        os.makedirs(output_dir, exist_ok=True)
        
        output_path = os.path.join(output_dir, f"{result.chapter_id}.md")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(result.content)
        
        return output_path
    
    def get_status(self) -> Dict[str, Any]:
        """获取状态"""
        return {
            "max_tokens": self.max_tokens,
            "config_loaded": bool(self.config),
            "character_cache_size": len(self._character_cache)
        }


# Prompt 模板示例
WRITER_PROMPT_TEMPLATE = """你是小说作家 Agent，负责根据以下信息创作章节。

## 世界观 (Logline)
{logline}

## 类型规则 (Genre Rules)
{genre_rules}

## 章节信息
- 章节ID: {chapter_id}
- 章节序号: {chapter_number}
- 章节标题: {chapter_title}
- Beat类型: {beat_type}

## 前章摘要
{previous_summary}

## 当前角色状态
{character_states}

## 写作要求
1. 字数要求: 约 {target_length} 字
2. 必须遵守类型规则
3. 角色行为必须符合其性格和当前状态
4. 必须推进剧情发展
5. 注意伏笔和线索的铺设

请开始创作章节内容：
"""


if __name__ == "__main__":
    # 测试
    writer = WriterAgent()
    
    # 创建测试上下文
    context = ChapterContext(
        chapter_id="ch_001",
        chapter_number=1,
        title="序章",
        logline="一个关于AI创造世界的故事",
        genre_rules="科幻/奇幻混合",
        previous_summary="暂无",
        character_states=[],
        beat_type="hook",
        target_length=2000
    )
    
    # 生成内容
    result = writer.generate(context)
    
    print(f"章节ID: {result.chapter_id}")
    print(f"字数: {result.word_count}")
    print(f"内容预览: {result.content[:200]}...")
