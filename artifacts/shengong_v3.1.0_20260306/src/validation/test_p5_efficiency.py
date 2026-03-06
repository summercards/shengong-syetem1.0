# -*- coding: utf-8 -*-
"""P5-2 模型效率测试"""

import os
import sys
import time
import re
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def analyze_efficiency():
    """分析代码效率"""
    base_dir = r"I:\项目\神工系统"
    
    files_to_check = [
        "src/orchestrator/beat_scheduler.py",
        "src/agents/writer.py",
        "src/agents/critic.py",
        "src/utils/character_manager.py",
        "src/utils/event_logger.py",
    ]
    
    results = []
    
    for file_path in files_to_check:
        full_path = os.path.join(base_dir, file_path)
        if not os.path.exists(full_path):
            continue
            
        with open(full_path, 'r', encoding='utf-8') as f:
            content = f.read()
            lines = content.split('\n')
            
        code_lines = sum(1 for l in lines if l.strip() and not l.strip().startswith("#"))
        db_calls = len(re.findall(r'sqlite3\.|execute\(|fetchall|fetchone', content))
        loops = len(re.findall(r'\bfor\b.*\bin\b', content))
        functions = len(re.findall(r'def\s+\w+', content))
        
        results.append({
            'file': file_path,
            'lines': code_lines,
            'db_calls': db_calls,
            'loops': loops,
            'functions': functions
        })
        
        print(f"分析: {file_path}")
        print(f"  代码行数: {code_lines}, 函数: {functions}, 循环: {loops}, DB操作: {db_calls}")
    
    # 检查缓存
    print("\n=== 效率建议 ===")
    for r in results:
        if r['db_calls'] > 10:
            print(f"[!] {r['file']}: 数据库操作较多，考虑添加缓存")
        if r['loops'] > 5:
            print(f"[*] {r['file']}: 循环较多，注意性能")
    
    return results


def test_caching():
    """测试缓存机制"""
    from agents.writer import WriterAgent
    
    writer = WriterAgent()
    
    # 第一次加载配置
    start1 = time.time()
    config1 = writer._load_config()
    time1 = time.time() - start1
    
    # 第二次使用缓存
    start2 = time.time()
    config2 = writer._load_config()
    time2 = time.time() - start2
    
    print(f"\n=== 缓存测试 ===")
    print(f"首次加载: {time1*1000:.2f}ms")
    print(f"缓存读取: {time2*1000:.2f}ms")
    print(f"缓存有效: {time2 < time1}")


if __name__ == '__main__':
    print("="*50)
    print("P5-2 模型效率分析")
    print("="*50)
    
    results = analyze_efficiency()
    test_caching()
    
    print("\n" + "="*50)
    print("P5-2 效率分析完成")
    print("="*50)
