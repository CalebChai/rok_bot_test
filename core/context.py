"""
core/context.py

全局上下文。任务只接收 ctx，不到处传窗口、截图、识别器、动作器等对象。
"""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class BotContext:
    window_locator: object
    capture: object
    recognizer: object
    action: object
    logger: object
    config: dict[str, Any]
    memory: dict[str, Any] = field(default_factory=dict)
    current_screen: object = None

    def refresh_screen(self):
        self.current_screen = self.recognizer.analyze()
        return self.current_screen

    def save_debug(self, reason: str):
        if self.capture:
            return self.capture.save_debug_frame(reason)
        return None
