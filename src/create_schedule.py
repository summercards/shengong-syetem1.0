# -*- coding: utf-8 -*-
"""
定时任务调度器 - 自动执行开发计划
"""

import json
from datetime import datetime, timedelta

# 配置
base_time = datetime(2026, 3, 5, 18, 0, 0)  # 从18:00开始
interval_minutes = 30

phases = [
    {'phase': 'P0', 'name': '项目初始化', 'tasks': ['P0-1', 'P0-2', 'P0-3']},
    {'phase': 'P1', 'name': '核心功能构建', 'tasks': ['P1-1', 'P1-1A', 'P1-2', 'P1-3', 'P1-4']},
    {'phase': 'P2', 'name': '角色状态管理', 'tasks': ['P2-1', 'P2-2', 'P2-3', 'P2-4']},
    {'phase': 'P3', 'name': '规划调度细化', 'tasks': ['P3-1', 'P3-2', 'P3-3']},
    {'phase': 'P4', 'name': '前端展示细化', 'tasks': ['P4-1', 'P4-2', 'P4-3', 'P4-4']}
]

schedule = []
idx = 0

for phase_idx, phase in enumerate(phases):
    for loop_num in [1, 2, 3]:
        start_time = base_time + idx * timedelta(minutes=interval_minutes)
        
        # 描述
        if loop_num == 1:
            desc = f"开发{phase['name']}功能"
        elif loop_num == 2:
            desc = f"检验{phase['name']}功能代码"
        else:
            next_phase = phases[phase_idx + 1]['phase'] if phase_idx < 4 else '完成'
            desc = f"更新日志+验收+推进{next_phase}"
        
        # 状态
        if idx < 5:
            status = "completed"
        elif idx == 5:
            status = "in_progress"
        else:
            status = "pending"
        
        schedule.append({
            "id": idx + 1,
            "phase": phase['phase'],
            "loop": loop_num,
            "name": f"{phase['phase']}-Loop-{loop_num}",
            "description": desc,
            "tasks": phase['tasks'] if loop_num == 1 else [],
            "start_time": start_time.strftime('%Y-%m-%d %H:%M'),
            "status": status
        })
        
        idx += 1

output = {
    "schedule": schedule,
    "total_loops": 15,
    "interval_minutes": interval_minutes,
    "start_time": base_time.strftime('%Y-%m-%d %H:%M'),
    "end_time": (base_time + (15 - 1) * timedelta(minutes=interval_minutes)).strftime('%Y-%m-%d %H:%M')
}

# 保存
output_path = r"I:\项目\神工系统\config\cron_schedule.json"
with open(output_path, 'w', encoding='utf-8') as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print("定时计划已创建!")
print(f"总任务数: {len(schedule)}")
print(f"开始时间: {output['start_time']}")
print(f"结束时间: {output['end_time']}")
print("\n计划表:")
for s in schedule:
    print(f"  {s['name']}: {s['description']} - {s['status']}")
