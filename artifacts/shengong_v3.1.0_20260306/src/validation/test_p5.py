# -*- coding: utf-8 -*-
"""P5-1 单元测试: Writer & Critic Agent"""

import sys
import os
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from agents.writer import WriterAgent, ChapterContext
from agents.critic import CriticAgent


def test_writer_basic():
    """测试 Writer Agent 基础功能"""
    writer = WriterAgent()
    context = ChapterContext(
        chapter_id='test_001',
        chapter_number=1,
        title='测试章节',
        logline='测试世界观',
        genre_rules='测试规则',
        previous_summary='无',
        character_states=[],
        beat_type='normal',
        target_length=500
    )
    result = writer.generate(context)
    assert result.chapter_id == 'test_001'
    assert result.word_count > 0
    print(f'✅ Writer基础测试通过: {result.chapter_id}, {result.word_count}字')
    return True


def test_critic_review():
    """测试 Critic Agent 审查功能"""
    critic = CriticAgent()
    review = critic.review(
        content='这是测试内容，章节开始...主角走在街道上...',
        genre_rules='测试规则',
        beat_type='normal'
    )
    assert review.risk_score >= 0
    assert review.risk_score <= 1
    print(f'✅ Critic审查测试通过: approved={review.approved}, risk={review.risk_score}')
    return True


def test_writer_climax():
    """测试高潮章节生成"""
    writer = WriterAgent()
    context = ChapterContext(
        chapter_id='test_002',
        chapter_number=5,
        title='高潮章节',
        logline='测试世界观',
        genre_rules='测试规则',
        previous_summary='上一章说到...',
        character_states=[],
        beat_type='climax',
        target_length=2000
    )
    result = writer.generate(context)
    assert result.word_count > 0
    print(f'✅ 高潮章节测试通过: {result.chapter_id}, {result.word_count}字')
    return True


def test_critic_quality():
    """测试质量检查"""
    critic = CriticAgent()
    
    # 短内容测试
    short_review = critic.review(
        content='短',
        genre_rules='测试规则',
        beat_type='normal'
    )
    assert len(short_review.issues) > 0  # 应该发现问题
    
    # 正常内容测试
    normal_content = '第一章 开始\n\n清晨的阳光洒进房间，他睁开了眼睛。'
    normal_review = critic.review(
        content=normal_content,
        genre_rules='测试规则禁止抄袭',
        beat_type='normal'
    )
    print(f'✅ 质量检查测试通过: issues={len(normal_review.issues)}')
    return True


if __name__ == '__main__':
    print('='*50)
    print('P5-1 单元测试开始')
    print('='*50)
    
    tests = [
        ('Writer基础功能', test_writer_basic),
        ('Critic审查功能', test_critic_review),
        ('高潮章节生成', test_writer_climax),
        ('质量检查', test_critic_quality),
    ]
    
    passed = 0
    for name, test_fn in tests:
        try:
            if test_fn():
                passed += 1
        except Exception as e:
            print(f'❌ {name} 失败: {e}')
    
    print('='*50)
    print(f'测试结果: {passed}/{len(tests)} 通过')
    print('='*50)
