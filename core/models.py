"""
core/models.py

定义识别结果、屏幕状态、任务步骤结果、动作结果。
任务层只读取 ScreenState，不直接读 OpenCV 原始结果。
"""

from dataclasses import dataclass, field
from typing import Any, Optional

from core.enums import Scene, StepStatus, TaskState


@dataclass
class Detection:
    """单个识别目标。坐标为模拟器客户区坐标，不是 Windows 屏幕坐标。"""
    name: str
    method: str
    confidence: float
    bbox: tuple[int, int, int, int]
    center: tuple[int, int]

    def valid(self, min_conf: float = 0.75) -> bool:
        return self.confidence >= min_conf


@dataclass
class OCRResult:
    """OCR 结果。当前 MVP 暂时不用，后面接 OCR 时使用。"""
    roi_name: str
    text: str
    confidence: float


@dataclass
class ScreenState:
    """当前屏幕的结构化识别结果。"""
    scene: Scene
    scene_confidence: float
    elements: list[Detection] = field(default_factory=list)
    ocr_results: list[OCRResult] = field(default_factory=list)
    screenshot_path: Optional[str] = None
    raw_frame: Any = None

    def find(self, name: str, min_conf: float = 0.75) -> Optional[Detection]:
        candidates = [
            item for item in self.elements
            if item.name == name and item.confidence >= min_conf
        ]
        if not candidates:
            return None
        return max(candidates, key=lambda x: x.confidence)

    def find_all(self, name: str, min_conf: float = 0.75) -> list[Detection]:
        candidates = [
            item for item in self.elements
            if item.name == name and item.confidence >= min_conf
        ]
        candidates.sort(key=lambda x: x.confidence, reverse=True)
        return candidates

    def has(self, name: str, min_conf: float = 0.75) -> bool:
        return self.find(name, min_conf=min_conf) is not None


@dataclass
class StepResult:
    """任务步骤返回值。不要只返回 True/False。"""
    status: StepStatus
    message: str = ""
    next_state: Optional[TaskState] = None
    data: dict[str, Any] = field(default_factory=dict)


@dataclass
class ActionResult:
    """动作执行结果。"""
    success: bool
    message: str = ""
    data: dict[str, Any] = field(default_factory=dict)
