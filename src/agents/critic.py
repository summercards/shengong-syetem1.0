# -*- coding: utf-8 -*-
"""
Critic Agent - 批评智能体
负责审查和评估生成的内容
"""

import os
import re
import yaml
import json
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class IssueSeverity(Enum):
    """问题严重程度"""
    CRITICAL = "critical"     # 严重，必须修复
    MAJOR = "major"           # 重要，建议修复
    MINOR = "minor"          # 次要，可选修复
    SUGGESTION = "suggestion" # 建议


@dataclass
class Issue:
    """问题"""
    id: str
    severity: IssueSeverity
    category: str              # genre_violation, ooc, pacing, etc.
    description: str
    location: Optional[str] = None  # 位置描述
    fix_suggestion: Optional[str] = None


@dataclass
class CriticResult:
    """审查结果"""
    approved: bool
    risk_score: float          # 0-1, 越高风险越大
    issues: List[Issue] = field(default_factory=list)
    summary: str = ""
    details: Dict = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


class CriticAgent:
    """
    Critic Agent - 负责审查生成的内容
    
    功能：
    1. 检查是否违背类型规则
    2. 检查角色是否 OOC (Out of Character)
    3. 检查是否符合 Beat 节奏要求
    4. 评估内容质量
    """
    
    def __init__(
        self,
        config_path: str = None,
        genre_rules_path: str = None
    ):
        """
        初始化 Critic Agent
        
        Args:
            config_path: 配置文件路径
            genre_rules_path: 类型规则文件路径
        """
        self.base_dir = r"I:\项目\神工系统"
        self.config_path = config_path or os.path.join(self.base_dir, "config", "world_setting.yaml")
        self.genre_rules_path = genre_rules_path
        
        # 加载配置
        self.config = self._load_config()
        self.genre_rules = self._load_genre_rules()
        
        # 问题模式
        self._init_issue_patterns()
    
    def _load_config(self) -> Dict:
        """加载配置"""
        if os.path.exists(self.config_path):
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f) or {}
        return {}
    
    def _load_genre_rules(self) -> Dict:
        """加载类型规则"""
        if self.genre_rules_path and os.path.exists(self.genre_rules_path):
            with open(self.genre_rules_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f) or {}
        
        # 从配置中获取
        return self.config.get('genre_rules', {})
    
    def _init_issue_patterns(self):
        """初始化问题模式"""
        # 这里定义一些常见的问题模式
        self.ooc_patterns = [
            r"角色行为与性格不符",
            r"突然改变立场",
        ]
        
        self.pacing_patterns = [
            r"节奏过于拖沓",
            r"情节发展过快",
        ]
    
    def review(
        self,
        content: str,
        genre_rules: str,
        character_profiles: List[Dict] = None,
        beat_type: str = "normal",
        previous_summary: str = ""
    ) -> CriticResult:
        """
        审查内容
        
        Args:
            content: 待审查内容
            genre_rules: 类型规则
            character_profiles: 角色档案列表
            beat_type: Beat 类型
            previous_summary: 前章摘要
            
        Returns:
            CriticResult: 审查结果
        """
        issues = []
        
        # 1. 检查类型规则违背
        genre_issues = self._check_genre_violations(content, genre_rules)
        issues.extend(genre_issues)
        
        # 2. 检查角色 OOC
        ooc_issues = self._check_character_ooc(content, character_profiles or [])
        issues.extend(ooc_issues)
        
        # 3. 检查节奏
        pacing_issues = self._check_pacing(content, beat_type, previous_summary)
        issues.extend(pacing_issues)
        
        # 4. 检查基本质量
        quality_issues = self._check_quality(content)
        issues.extend(quality_issues)
        
        # 计算风险评分
        risk_score = self._calculate_risk_score(issues)
        
        # 判断是否通过
        # - 没有 CRITICAL 问题
        # - 风险评分 < 0.7
        approved = not any(i.severity == IssueSeverity.CRITICAL for i in issues) and risk_score < 0.7
        
        # 生成摘要
        summary = self._generate_summary(issues, approved, risk_score)
        
        return CriticResult(
            approved=approved,
            risk_score=risk_score,
            issues=issues,
            summary=summary,
            details={
                "word_count": len(content),
                "beat_type": beat_type,
                "issues_count": len(issues),
                "critical_count": sum(1 for i in issues if i.severity == IssueSeverity.CRITICAL)
            }
        )
    
    def _check_genre_violations(self, content: str, genre_rules: str) -> List[Issue]:
        """检查类型规则违背"""
        issues = []
        
        # 检查禁止元素
        prohibited = self.genre_rules.get('prohibited_elements', [])
        for item in prohibited:
            if item in content:
                issues.append(Issue(
                    id=f"genre_violation_{len(issues)}",
                    severity=IssueSeverity.CRITICAL,
                    category="genre_violation",
                    description=f"内容包含禁止元素: {item}",
                    fix_suggestion=f"移除或替换 '{item}'"
                ))
        
        return issues
    
    def _check_character_ooc(self, content: str, character_profiles: List[Dict]) -> List[Issue]:
        """检查角色 OOC"""
        issues = []
        
        for profile in character_profiles:
            char_name = profile.get('name', '')
            archetype = profile.get('archetype', '')
            core_motive = profile.get('core_motive', '')
            
            # TODO: 实际实现需要分析内容中的角色行为
            # 这里做简单的占位检查
            
            if not char_name:
                continue
            
            # 检查示例（实际应该用 NLP 分析）
            # 如果角色做了与其性格不符的事情
            
            pass
        
        return issues
    
    def _check_pacing(
        self,
        content: str,
        beat_type: str,
        previous_summary: str
    ) -> List[Issue]:
        """检查节奏"""
        issues = []
        
        word_count = len(content)
        
        # 根据 Beat 类型检查长度
        beat_requirements = {
            "hook": (500, 1500),      # 引子，较短
            "normal": (1500, 3000),  # 正常章节
            "climax": (2000, 4000),  # 高潮章节
            "finale": (3000, 5000)   # 结局
        }
        
        min_words, max_words = beat_requirements.get(beat_type, (1500, 3000))
        
        if word_count < min_words:
            issues.append(Issue(
                id=f"pacing_{len(issues)}",
                severity=IssueSeverity.MAJOR,
                category="pacing",
                description=f"章节过短 ({word_count} 字)，{beat_type} 类型建议至少 {min_words} 字",
                fix_suggestion="增加内容以符合节奏要求"
            ))
        elif word_count > max_words:
            issues.append(Issue(
                id=f"pacing_{len(issues)}",
                severity=IssueSeverity.MINOR,
                category="pacing",
                description=f"章节过长 ({word_count} 字)，{beat_type} 类型建议最多 {max_words} 字",
                fix_suggestion="适当精简内容"
            ))
        
        return issues
    
    def _check_quality(self, content: str) -> List[Issue]:
        """检查基本质量"""
        issues = []
        
        # 检查是否为空
        if not content or len(content.strip()) < 100:
            issues.append(Issue(
                id="quality_empty",
                severity=IssueSeverity.CRITICAL,
                category="quality",
                description="内容过短或为空",
                fix_suggestion="补充内容"
            ))
        
        # 检查重复
        lines = content.split('\n')
        if len(lines) > 5:
            # 简单检查连续重复行
            for i in range(len(lines) - 3):
                if lines[i] == lines[i+1] == lines[i+2]:
                    issues.append(Issue(
                        id="quality_repetition",
                        severity=IssueSeverity.MAJOR,
                        category="quality",
                        description="检测到重复内容",
                        fix_suggestion="移除重复内容"
                    ))
                    break
        
        return issues
    
    def _calculate_risk_score(self, issues: List[Issue]) -> float:
        """计算风险评分"""
        if not issues:
            return 0.0
        
        # 加权计算
        weights = {
            IssueSeverity.CRITICAL: 1.0,
            IssueSeverity.MAJOR: 0.6,
            IssueSeverity.MINOR: 0.3,
            IssueSeverity.SUGGESTION: 0.1
        }
        
        total_score = sum(weights.get(i.severity, 0) for i in issues)
        
        # 归一化到 0-1
        return min(total_score, 1.0)
    
    def _generate_summary(self, issues: List[Issue], approved: bool, risk_score: float) -> str:
        """生成摘要"""
        critical = sum(1 for i in issues if i.severity == IssueSeverity.CRITICAL)
        major = sum(1 for i in issues if i.severity == IssueSeverity.MAJOR)
        
        if approved:
            return f"通过审查。发现 {len(issues)} 个问题 ({critical} 个严重，{major} 个重要)。风险评分: {risk_score:.2f}"
        else:
            return f"未通过审查。发现 {len(issues)} 个问题 ({critical} 个严重，{major} 个重要)。风险评分: {risk_score:.2f}"
    
    def can_publish(self, result: CriticResult) -> Tuple[bool, str]:
        """
        判断是否可出版
        
        Args:
            result: 审查结果
            
        Returns:
            Tuple[bool, str]: (是否可以出版, 原因)
        """
        if result.approved:
            if result.risk_score < 0.5:
                return True, "内容质量良好，可以出版"
            elif result.risk_score < 0.7:
                return True, "内容可以出版，但建议查看以下问题"
            else:
                return False, "风险评分过高，需要修改"
        else:
            return False, "存在严重问题，需要修改"
    
    def get_status(self) -> Dict[str, Any]:
        """获取状态"""
        return {
            "config_loaded": bool(self.config),
            "genre_rules_loaded": bool(self.genre_rules),
            "issue_patterns_count": len(self.ooc_patterns) + len(self.pacing_patterns)
        }


if __name__ == "__main__":
    # 测试
    critic = CriticAgent()
    
    # 测试内容
    test_content = """
    第一章 新的开始
    
    清晨的阳光洒进房间，主人公睁开了眼睛。他回忆起昨天发生的事情...
    
    "今天又会是新的一天，"他想到，"必须继续前进。"
    
    突然，电话铃声响起...
    """
    
    result = critic.review(
        content=test_content,
        genre_rules="奇幻/科幻混合，禁止抄袭",
        beat_type="normal"
    )
    
    print(f"通过: {result.approved}")
    print(f"风险评分: {result.risk_score}")
    print(f"摘要: {result.summary}")
    print(f"问题数: {len(result.issues)}")
    
    for issue in result.issues:
        print(f"  - [{issue.severity.value}] {issue.description}")
