# -*- coding: utf-8 -*-
"""P5-3 压测优化 - 并发处理能力测试"""

import os
import sys
import time
import concurrent.futures
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from agents.writer import WriterAgent, ChapterContext
from agents.critic import CriticAgent


def generate_chapter_task(task_id):
    """单章节生成任务"""
    writer = WriterAgent()
    context = ChapterContext(
        chapter_id=f'stress_test_{task_id}',
        chapter_number=task_id,
        title=f'测试章节{task_id}',
        logline='测试世界观',
        genre_rules='测试规则',
        previous_summary='无',
        character_states=[],
        beat_type='normal',
        target_length=500
    )
    
    start = time.time()
    result = writer.generate(context)
    elapsed = time.time() - start
    
    return {
        'task_id': task_id,
        'success': True,
        'elapsed': elapsed,
        'word_count': result.word_count
    }


def review_task(task_id):
    """单章节审查任务"""
    critic = CriticAgent()
    content = f"测试内容 {task_id}，" * 20
    
    start = time.time()
    result = critic.review(content, "测试规则", "normal")
    elapsed = time.time() - start
    
    return {
        'task_id': task_id,
        'success': result.approved is not None,
        'elapsed': elapsed
    }


def stress_test_concurrency(max_workers=5, tasks=10):
    """并发压力测试"""
    print(f"\n=== 压测: {tasks}个任务, {max_workers}并发 ===")
    
    start_time = time.time()
    
    # 使用线程池并发执行
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        # 提交写作任务
        futures = [executor.submit(generate_chapter_task, i) for i in range(tasks)]
        
        results = []
        for future in concurrent.futures.as_completed(futures):
            try:
                result = future.result()
                results.append(result)
            except Exception as e:
                results.append({'success': False, 'error': str(e)})
    
    total_time = time.time() - start_time
    success_count = sum(1 for r in results if r.get('success'))
    
    print(f"总耗时: {total_time:.2f}秒")
    print(f"成功: {success_count}/{tasks}")
    print(f"成功率: {success_count/tasks*100:.1f}%")
    print(f"平均耗时: {total_time/tasks:.3f}秒/任务")
    
    return {
        'total_time': total_time,
        'success': success_count,
        'total': tasks,
        'avg_time': total_time/tasks
    }


def test_batch_processing():
    """批量处理测试"""
    print("\n=== 批量处理测试 ===")
    
    writer = WriterAgent()
    contexts = [
        ChapterContext(
            chapter_id=f'batch_{i}',
            chapter_number=i,
            title=f'批量章节{i}',
            logline='测试',
            genre_rules='测试',
            previous_summary='',
            character_states=[],
            beat_type='normal',
            target_length=300
        ) for i in range(5)
    ]
    
    start = time.time()
    results = [writer.generate(ctx) for ctx in contexts]
    elapsed = time.time() - start
    
    print(f"批量生成5章: {elapsed:.3f}秒")
    print(f"平均: {elapsed/5:.3f}秒/章")
    
    return {'elapsed': elapsed, 'count': len(results)}


def performance_benchmark():
    """性能基准测试"""
    print("\n=== 性能基准 ===")
    
    # 测试不同规模
    for scale in [1, 5, 10]:
        writer = WriterAgent()
        
        start = time.time()
        for i in range(scale):
            ctx = ChapterContext(
                chapter_id=f'bench_{i}', chapter_number=i,
                title='test', logline='test', genre_rules='test',
                previous_summary='', character_states=[],
                beat_type='normal', target_length=500
            )
            writer.generate(ctx)
        elapsed = time.time() - start
        
        print(f"生成{scale}章: {elapsed:.3f}秒 ({elapsed/scale:.3f}秒/章)")


if __name__ == '__main__':
    print("="*50)
    print("P5-3 压测优化测试")
    print("="*50)
    
    # 运行测试
    stress_test_concurrency(max_workers=5, tasks=10)
    test_batch_processing()
    performance_benchmark()
    
    print("\n" + "="*50)
    print("P5-3 压测完成")
    print("="*50)
