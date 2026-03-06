# -*- coding: utf-8 -*-
"""
Relationship Graph Manager - 关系图谱管理器
负责构建和管理角色关系图谱
"""

import os
import sqlite3
import json
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class RelationType(Enum):
    """关系类型"""
    FAMILY = "family"           # 家人
    FRIEND = "friend"           # 朋友
    ENEMY = "enemy"             # 敌人
    RIVAL = "rival"             # 对手
    LOVER = "lover"             # 恋人
    MENTOR = "mentor"           # 导师
    STUDENT = "student"         # 学生
    ALLY = "ally"               # 盟友
    STRANGER = "stranger"        # 陌生人
    COLLEAGUE = "colleague"     # 同事


@dataclass
class GraphEdge:
    """图谱边"""
    source_node: str
    target_node: str
    relation_type: str
    weight: float = 1.0
    chapter_id: str = ""
    metadata: Dict = field(default_factory=dict)


class RelationshipGraphManager:
    """
    关系图谱管理器
    
    功能：
    1. 构建角色关系图谱
    2. 查询关系路径
    3. 计算关系权重
    """
    
    def __init__(self, db_path: str = None):
        """
        初始化
        
        Args:
            db_path: 数据库路径
        """
        self.base_dir = r"I:\项目\神工系统"
        self.db_path = db_path or os.path.join(self.base_dir, "data", "story.db")
        
        # 确保目录存在
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        # 初始化数据库
        self._init_database()
    
    def _init_database(self):
        """初始化数据库"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 关系图谱边表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS world_graph_edges (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_node TEXT NOT NULL,
                target_node TEXT NOT NULL,
                relation_type TEXT NOT NULL,
                weight REAL DEFAULT 1.0,
                chapter_id TEXT,
                metadata TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(source_node, target_node, relation_type)
            )
        ''')
        
        # 创建索引
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_graph_source 
            ON world_graph_edges(source_node)
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_graph_target 
            ON world_graph_edges(target_node)
        ''')
        
        conn.commit()
        conn.close()
    
    def add_edge(
        self,
        source_node: str,
        target_node: str,
        relation_type: str,
        weight: float = 1.0,
        chapter_id: str = "",
        metadata: Dict = None
    ) -> bool:
        """
        添加关系边
        
        Args:
            source_node: 源节点（角色ID）
            target_node: 目标节点（角色ID）
            relation_type: 关系类型
            weight: 权重
            chapter_id: 章节ID
            metadata: 附加信息
            
        Returns:
            bool: 是否成功
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO world_graph_edges 
                (source_node, target_node, relation_type, weight, chapter_id, metadata)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                source_node,
                target_node,
                relation_type,
                weight,
                chapter_id,
                json.dumps(metadata or {})
            ))
            
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            print(f"添加关系边失败: {e}")
            return False
    
    def update_edge_weight(
        self,
        source_node: str,
        target_node: str,
        weight_delta: float
    ) -> bool:
        """
        更新关系权重
        
        Args:
            source_node: 源节点
            target_node: 目标节点
            weight_delta: 权重变化量
            
        Returns:
            bool: 是否成功
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE world_graph_edges 
                SET weight = weight + ?
                WHERE source_node = ? AND target_node = ?
            ''', (weight_delta, source_node, target_node))
            
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            print(f"更新关系权重失败: {e}")
            return False
    
    def get_relationships(self, char_id: str) -> List[Dict]:
        """
        获取角色的所有关系
        
        Args:
            char_id: 角色ID
            
        Returns:
            List[Dict]: 关系列表
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT source_node, target_node, relation_type, weight, chapter_id, metadata
            FROM world_graph_edges
            WHERE source_node = ? OR target_node = ?
        ''', (char_id, char_id))
        
        rows = cursor.fetchall()
        conn.close()
        
        relationships = []
        for row in rows:
            # 确定关系方向
            if row[0] == char_id:
                other = row[1]
                direction = "outgoing"
            else:
                other = row[0]
                direction = "incoming"
            
            relationships.append({
                "character_id": other,
                "relation_type": row[2],
                "weight": row[3],
                "chapter_id": row[4],
                "metadata": json.loads(row[5]) if row[5] else {},
                "direction": direction
            })
        
        return relationships
    
    def get_character_network(
        self,
        char_id: str,
        depth: int = 2
    ) -> Dict:
        """
        获取角色关系网络
        
        Args:
            char_id: 角色ID
            depth: 搜索深度
            
        Returns:
            Dict: 关系网络
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 广度优先搜索获取网络
        visited = set()
        visited.add(char_id)
        
        network = {
            "center": char_id,
            "nodes": [char_id],
            "edges": []
        }
        
        current_level = {char_id}
        
        for d in range(depth):
            next_level = set()
            
            for node in current_level:
                cursor.execute('''
                    SELECT source_node, target_node, relation_type, weight
                    FROM world_graph_edges
                    WHERE source_node = ? OR target_node = ?
                ''', (node, node))
                
                rows = cursor.fetchall()
                
                for row in rows:
                    source = row[0]
                    target = row[1]
                    relation = row[2]
                    weight = row[3]
                    
                    # 添加边
                    network["edges"].append({
                        "source": source,
                        "target": target,
                        "relation": relation,
                        "weight": weight
                    })
                    
                    # 确定邻居
                    neighbor = target if source == node else source
                    if neighbor not in visited:
                        visited.add(neighbor)
                        next_level.add(neighbor)
                        network["nodes"].append(neighbor)
            
            current_level = next_level
            if not current_level:
                break
        
        conn.close()
        
        return network
    
    def find_path(
        self,
        start_char: str,
        end_char: str,
        max_depth: int = 5
    ) -> Optional[List[str]]:
        """
        查找两个角色之间的路径
        
        Args:
            start_char: 起始角色
            end_char: 目标角色
            max_depth: 最大深度
            
        Returns:
            Optional[List[str]]: 路径列表，无则返回None
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # BFS 查找路径
        queue = [(start_char, [start_char])]
        visited = {start_char}
        
        while queue:
            current, path = queue.pop(0)
            
            if current == end_char:
                conn.close()
                return path
            
            if len(path) >= max_depth:
                continue
            
            # 获取邻居
            cursor.execute('''
                SELECT source_node, target_node
                FROM world_graph_edges
                WHERE source_node = ? OR target_node = ?
            ''', (current, current))
            
            rows = cursor.fetchall()
            
            for row in rows:
                neighbor = row[1] if row[0] == current else row[0]
                
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))
        
        conn.close()
        return None
    
    def get_relation_summary(self) -> str:
        """
        获取关系图谱摘要
        
        Returns:
            str: 摘要文本
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 统计
        cursor.execute('SELECT COUNT(*) FROM world_graph_edges')
        total_edges = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(DISTINCT source_node) FROM world_graph_edges')
        total_nodes = cursor.fetchone()[0]
        
        cursor.execute('''
            SELECT relation_type, COUNT(*) as cnt
            FROM world_graph_edges
            GROUP BY relation_type
            ORDER BY cnt DESC
        ''')
        relation_counts = cursor.fetchall()
        
        conn.close()
        
        summary = f"关系图谱: {total_nodes} 个角色, {total_edges} 条关系\n"
        summary += "关系类型分布:\n"
        for rel_type, cnt in relation_counts:
            summary += f"  - {rel_type}: {cnt}\n"
        
        return summary


if __name__ == "__main__":
    manager = RelationshipGraphManager()
    
    # 测试添加关系
    print("测试关系图谱...")
    
    manager.add_edge("char_001", "char_002", "friend", weight=0.8, chapter_id="ch_001")
    manager.add_edge("char_001", "char_003", "enemy", weight=0.9, chapter_id="ch_001")
    manager.add_edge("char_002", "char_003", "stranger", weight=0.3, chapter_id="ch_001")
    
    # 查询关系
    print("\nchar_001 的关系:")
    rels = manager.get_relationships("char_001")
    for r in rels:
        print(f"  - {r['character_id']}: {r['relation_type']} (权重: {r['weight']})")
    
    # 查询网络
    print("\nchar_001 的关系网络:")
    network = manager.get_character_network("char_001", depth=2)
    print(f"  节点: {network['nodes']}")
    print(f"  边数: {len(network['edges'])}")
    
    # 查找路径
    print("\n查找 char_001 到 char_003 的路径:")
    path = manager.find_path("char_001", "char_003")
    print(f"  路径: {path}")
    
    # 摘要
    print("\n关系图谱摘要:")
    print(manager.get_relation_summary())
