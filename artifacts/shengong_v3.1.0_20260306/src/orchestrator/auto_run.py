# -*- coding: utf-8 -*-
"""
Auto Run Controller - 自动运行控制器
负责管理系统自动生成章节的流程
"""

import time
import threading
from datetime import datetime
from typing import Callable, Optional, List, Dict, Any
from dataclasses import dataclass, field
from enum import Enum
import json


class AutoRunState(Enum):
    """自动运行状态"""
    STOPPED = "stopped"
    RUNNING = "running"
    PAUSED = "paused"
    WAITING_APPROVAL = "waiting_approval"
    COMPLETED = "completed"
    ERROR = "error"


@dataclass
class RunProgress:
    """运行进度"""
    chapters_completed: int = 0
    chapters_failed: int = 0
    total_chapters: int = 0
    current_chapter: Optional[str] = None
    started_at: Optional[datetime] = None
    last_chapter_at: Optional[datetime] = None
    errors: List[str] = field(default_factory=list)


@dataclass
class RiskAssessment:
    """风险评估"""
    score: float  # 0-1, 越高风险越大
    reasons: List[str] = field(default_factory=list)
    recommended_action: str = "continue"  # continue, pause, stop
    reviewed_by: Optional[str] = None


class AutoRunController:
    """
    自动运行控制器
    
    功能：
    1. 控制单次运行的章节数量
    2. 根据风险评估暂停/恢复运行
    3. 管理运行状态和进度
    """
    
    def __init__(
        self,
        max_chapters_per_run: int = 3,
        pause_on_high_risk: bool = True,
        risk_threshold: float = 0.7,
        on_chapter_complete: Optional[Callable] = None,
        on_risk_detected: Optional[Callable] = None
    ):
        """
        初始化自动运行控制器
        
        Args:
            max_chapters_per_run: 每次运行的最大章节数
            pause_on_high_risk: 高风险时是否暂停
            risk_threshold: 风险阈值
            on_chapter_complete: 章节完成回调
            on_risk_detected: 风险检测回调
        """
        self.max_chapters_per_run = max_chapters_per_run
        self.pause_on_high_risk = pause_on_high_risk
        self.risk_threshold = risk_threshold
        
        self._state = AutoRunState.STOPPED
        self._progress = RunProgress()
        self._lock = threading.Lock()
        
        # 回调函数
        self.on_chapter_complete = on_chapter_complete
        self.on_risk_detected = on_risk_detected
        
        # 配置
        self.config = {
            "max_chapters_per_run": max_chapters_per_run,
            "pause_on_high_risk": pause_on_high_risk,
            "risk_threshold": risk_threshold
        }
    
    @property
    def state(self) -> AutoRunState:
        """获取当前状态"""
        return self._state
    
    @property
    def progress(self) -> RunProgress:
        """获取运行进度"""
        return self._progress
    
    def can_start(self) -> bool:
        """检查是否可以开始运行"""
        return self._state in [AutoRunState.STOPPED, AutoRunState.COMPLETED, AutoRunState.ERROR]
    
    def can_pause(self) -> bool:
        """检查是否可以暂停"""
        return self._state == AutoRunState.RUNNING
    
    def can_resume(self) -> bool:
        """检查是否可以恢复"""
        return self._state == AutoRunState.PAUSED
    
    def can_stop(self) -> bool:
        """检查是否可以停止"""
        return self._state in [AutoRunState.RUNNING, AutoRunState.PAUSED, AutoRunState.WAITING_APPROVAL]
    
    def start(self, total_chapters: int = None) -> bool:
        """
        开始自动运行
        
        Args:
            total_chapters: 总章节数（可选）
            
        Returns:
            bool: 是否成功开始
        """
        with self._lock:
            if not self.can_start():
                return False
            
            self._state = AutoRunState.RUNNING
            self._progress = RunProgress(
                total_chapters=total_chapters or self.max_chapters_per_run,
                started_at=datetime.now()
            )
            return True
    
    def pause(self) -> bool:
        """暂停运行"""
        with self._lock:
            if not self.can_pause():
                return False
            
            self._state = AutoRunState.PAUSED
            return True
    
    def resume(self) -> bool:
        """恢复运行"""
        with self._lock:
            if not self.can_resume():
                return False
            
            self._state = AutoRunState.RUNNING
            return True
    
    def stop(self) -> bool:
        """停止运行"""
        with self._lock:
            if not self.can_stop():
                return False
            
            self._state = AutoRunState.STOPPED
            return True
    
    def wait_for_approval(self) -> bool:
        """等待审批"""
        with self._lock:
            self._state = AutoRunState.WAITING_APPROVAL
            return True
    
    def approve_continuation(self) -> bool:
        """批准继续"""
        with self._lock:
            if self._state != AutoRunState.WAITING_APPROVAL:
                return False
            
            self._state = AutoRunState.RUNNING
            return True
    
    def check_risk(self, risk_score: float) -> RiskAssessment:
        """
        检查风险
        
        Args:
            risk_score: 风险评分 (0-1)
            
        Returns:
            RiskAssessment: 风险评估结果
        """
        assessment = RiskAssessment(
            score=risk_score,
            reasons=[]
        )
        
        if risk_score > self.risk_threshold:
            assessment.reasons.append(f"风险评分 {risk_score} 超过阈值 {self.risk_threshold}")
            assessment.recommended_action = "pause" if self.pause_on_high_risk else "continue"
        else:
            assessment.recommended_action = "continue"
        
        # 触发回调
        if self.on_risk_detected and risk_score > self.risk_threshold:
            self.on_risk_detected(assessment)
        
        return assessment
    
    def on_chapter_completed(self, chapter_id: str, success: bool = True, error: str = None):
        """
        章节完成回调
        
        Args:
            chapter_id: 章节ID
            success: 是否成功
            error: 错误信息（如果失败）
        """
        with self._lock:
            self._progress.last_chapter_at = datetime.now()
            self._progress.current_chapter = None
            
            if success:
                self._progress.chapters_completed += 1
            else:
                self._progress.chapters_failed += 1
                if error:
                    self._progress.errors.append(error)
            
            # 检查是否完成
            if self._progress.chapters_completed >= self.max_chapters_per_run:
                self._state = AutoRunState.COMPLETED
        
        # 触发回调
        if self.on_chapter_complete:
            self.on_chapter_complete(chapter_id, success)
    
    def start_chapter(self, chapter_id: str) -> bool:
        """
        开始新章节
        
        Args:
            chapter_id: 章节ID
            
        Returns:
            bool: 是否可以开始
        """
        with self._lock:
            if self._state != AutoRunState.RUNNING:
                return False
            
            if self._progress.chapters_completed >= self.max_chapters_per_run:
                self._state = AutoRunState.COMPLETED
                return False
            
            self._progress.current_chapter = chapter_id
            return True
    
    def get_status(self) -> Dict[str, Any]:
        """获取状态"""
        return {
            "state": self._state.value,
            "progress": {
                "chapters_completed": self._progress.chapters_completed,
                "chapters_failed": self._progress.chapters_failed,
                "total_chapters": self._progress.total_chapters,
                "current_chapter": self._progress.current_chapter,
                "started_at": self._progress.started_at.isoformat() if self._progress.started_at else None
            },
            "config": self.config,
            "can_continue": self._state == AutoRunState.RUNNING and self._progress.chapters_completed < self.max_chapters_per_run
        }
    
    def to_json(self) -> str:
        """导出为JSON"""
        return json.dumps(self.get_status(), ensure_ascii=False, indent=2)
    
    @classmethod
    def from_config(cls, config: Dict) -> 'AutoRunController':
        """从配置创建"""
        auto_run = config.get('auto_run', {})
        return cls(
            max_chapters_per_run=auto_run.get('max_chapters_per_run', 3),
            pause_on_high_risk=auto_run.get('pause_on_high_risk', True),
            risk_threshold=auto_run.get('risk_threshold', 0.7)
        )


# 使用示例
if __name__ == "__main__":
    # 创建控制器
    controller = AutoRunController(
        max_chapters_per_run=3,
        pause_on_high_risk=True,
        risk_threshold=0.7
    )
    
    # 模拟运行
    print("自动运行控制器初始化完成")
    print(controller.get_status())
