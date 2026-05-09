"""
handlers/popup_handler.py

通用弹窗处理器。
当前 MVP 基本不会用到；后续接 ROK 弹窗时继续扩展。
"""

from core.enums import Scene


class PopupHandler:
    def __init__(self, logger=None):
        self.logger = logger

    def handle(self, ctx) -> bool:
        screen = ctx.refresh_screen()
        if screen.scene != Scene.POPUP:
            return True

        for name in ("close_button", "confirm_button", "reward_confirm_button"):
            btn = screen.find(name, min_conf=0.75)
            if btn:
                ctx.action.tap_detection(btn, reason=f"popup handler tap {name}")
                ctx.action.wait(0.8, reason="after popup handler")
                return True

        path = ctx.save_debug("unknown_popup")
        if self.logger:
            self.logger.warning(f"[POPUP] unknown popup saved={path}")
        return False
