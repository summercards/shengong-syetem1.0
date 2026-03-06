# -*- coding: utf-8 -*-
"""
Small Scale Validation - 小规模验证
测试 Writer + Critic 协同工作
"""

import os
import sys
import json
import yaml
from typing import Dict, List, Any
from datetime import datetime

# 添加 src 路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from agents.writer import WriterAgent, ChapterContext
from agents.critic import CriticAgent


class SmallScaleValidator:
    """
    小规模验证器
    
    测试流程：
    1. Writer 生成章节
    2. Critic 审查章节
    3. 验证整体流程
    """
    
    def __init__(self):
        self.base_dir = r"I:\项目\神工系统"
        
        # 初始化 Agent
        self.writer = WriterAgent()
        self.critic = CriticAgent()
        
        # 测试结果
        self.test_results = []
    
    def run_validation(self) -> Dict[str, Any]:
        """
        运行验证
        
        Returns:
            Dict: 验证结果
        """
        test_cases = self._get_test_cases()
        
        results = {
            "total_tests": len(test_cases),
            "passed": 0,
            "failed": 0,
            "test_details": []
        }
        
        for test_case in test_cases:
            result = self._run_test_case(test_case)
            results["test_details"].append(result)
            
            if result["passed"]:
                results["passed"] += 1
            else:
                results["failed"] += 1
        
        results["success_rate"] = results["passed"] / results["total_tests"] * 100
        
        return results
    
    def _get_test_cases(self) -> List[Dict]:
        """获取测试用例"""
        return [
            {
                "name": "基础章节生成",
                "chapter_id": "test_ch_001",
                "chapter_number": 1,
                "title": "测试章节",
                "logline": "测试世界观",
                "genre_rules": "测试类型规则",
                "previous_summary": "无",
                "character_states": [],
                "beat_type": "hook",
                "target_length": 500
            },
            {
                "name": "Normal Beat 章节",
                "chapter_id": "test_ch_002", 
                "chapter_number": 2,
                "title": "正常章节",
                "logline": "测试世界观",
                "genre_rules": "测试类型规则",
                "previous_summary": "第一章测试",
                "character_states": [],
                "beat_type": "normal",
                "target_length": 1000
            },
            {
                "name": "高潮章节",
                "chapter_id": "test_ch_003",
                "chapter_number": 3,
                "title": "高潮章节",
                "logline": "测试世界观",
                "genre_rules": "测试类型规则",
                "previous_summary": "第二章测试",
                "character_states": [],
                "beat_type": "climax",
                "target_length": 1500
            }
        ]
    
    def _run_test_case(self, test_case: Dict) -> Dict:
        """运行单个测试用例"""
        result = {
            "name": test_case["name"],
            "chapter_id": test_case["chapter_id"],
            "passed": False,
            "writer_result": None,
            "critic_result": None,
            "error": None
        }
        
        try:
            # 1. Writer 生成
            context = ChapterContext(
                chapter_id=test_case["chapter_id"],
                chapter_number=test_case["chapter_number"],
                title=test_case["title"],
                logline=test_case["logline"],
                genre_rules=test_case["genre_rules"],
                previous_summary=test_case["previous_summary"],
                character_states=test_case["character_states"],
                beat_type=test_case["beat_type"],
                target_length=test_case["target_length"]
            )
            
            writer_result = self.writer.generate(context)
            result["writer_result"] = {
                "chapter_id": writer_result.chapter_id,
                "word_count": writer_result.word_count
            }
            
            # 2. Critic 审查
            critic_result = self.critic.review(
                content=writer_result.content,
                genre_rules=test_case["genre_rules"],
                beat_type=test_case["beat_type"],
                previous_summary=test_case["previous_summary"]
            )
            
            result["critic_result"] = {
                "approved": critic_result.approved,
                "risk_score": critic_result.risk_score,
                "issues_count": len(critic_result.issues)
            }
            
            # 3. 验证
            # - Writer 成功生成内容
            # - Critic 能审查
            # - 结果合理
            passed = (
                writer_result.word_count > 0 and
                critic_result.risk_score >= 0 and
                critic_result.risk_score <= 1
            )
            
            result["passed"] = passed
            
        except Exception as e:
            result["error"] = str(e)
        
        return result
    
    def save_results(self, results: Dict, output_path: str = None):
        """保存结果"""
        output_path = output_path or os.path.join(
            self.base_dir, "artifacts", "validation_results.json"
        )
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        return output_path
    
    def print_summary(self, results: Dict):
        """打印摘要"""
        print("\n" + "="*50)
        print("小规模验证结果")
        print("="*50)
        print(f"总测试数: {results['total_tests']}")
        print(f"通过: {results['passed']}")
        print(f"失败: {results['failed']}")
        print(f"成功率: {results['success_rate']:.1f}%")
        print("="*50)
        
        for detail in results["test_details"]:
            status = "✅ 通过" if detail["passed"] else "❌ 失败"
            print(f"\n{detail['name']}: {status}")
            if detail.get("error"):
                print(f"  错误: {detail['error']}")


if __name__ == "__main__":
    validator = SmallScaleValidator()
    
    print("开始小规模验证...")
    results = validator.run_validation()
    
    validator.print_summary(results)
    
    # 保存结果
    output_path = validator.save_results(results)
    print(f"\n结果已保存到: {output_path}")
