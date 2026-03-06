# 神工系统 V3.1

> AI自动写小说系统 - 基于OpenClaw平台

## 项目简介

神工系统是一个AI驱动的自动小说创作系统，能够自主生成连贯的故事剧情、塑造角色、管理角色关系和伏笔。

## 功能特性

- 🎭 **角色管理** - 动态角色状态、关系图谱、伏笔追踪
- 📖 **剧情生成** - 基于Beat Scheduler的节奏控制
- ✍️ **写作Agent** - Writer/Critic双Agent协作
- 📊 **可视化** - 剧幕编辑器、日志可视化
- ⚡ **性能优化** - 压测优化、模型效率分析

## 快速开始

### 1. 安装

运行 `setup.bat` 即可自动完成环境配置：

```bash
setup.bat
```

### 2. 运行

```bash
# 激活虚拟环境
call venv\Scripts\activate.bat

# 运行系统
python src\orchestrator\auto_run.py
```

## 项目结构

```
神工系统/
├── src/                  # 源代码
│   ├── agents/           # Agent实现
│   ├── orchestrator/     # 核心调度
│   ├── utils/            # 工具模块
│   └── validation/       # 测试验证
├── config/               # 配置文件
├── data/                 # 数据存储
├── docs/                 # 文档
├── artifacts/            # 发布产物
└── version.py            # 版本信息
```

## 版本

当前版本: **3.1.0** (2026-03-06)

## 技术栈

- Python 3.8+
- OpenAI API
- SQLite
- OpenClaw
