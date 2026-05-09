"""
core/window_locator.py

Windows 模拟器窗口定位模块。
负责找到 BlueStacks 窗口、激活窗口、获取客户区截图区域。
"""

import ctypes
import time
from dataclasses import dataclass

import win32con
import win32gui


# 防止 Windows DPI 缩放导致截图坐标和鼠标坐标偏移。
try:
    ctypes.windll.user32.SetProcessDPIAware()
except Exception:
    pass


@dataclass
class WindowInfo:
    hwnd: int
    title: str
    region: tuple[int, int, int, int]

    @property
    def left(self) -> int:
        return self.region[0]

    @property
    def top(self) -> int:
        return self.region[1]

    @property
    def right(self) -> int:
        return self.region[2]

    @property
    def bottom(self) -> int:
        return self.region[3]

    @property
    def width(self) -> int:
        return self.right - self.left

    @property
    def height(self) -> int:
        return self.bottom - self.top


class WindowLocator:
    def __init__(self, title_exact: str, logger=None):
        self.title_exact = title_exact
        self.logger = logger
        self.hwnd: int | None = None
        self.title: str | None = None
        self.region: tuple[int, int, int, int] | None = None

    def find(self) -> int:
        matched: list[tuple[int, str]] = []

        def callback(hwnd, _):
            if win32gui.IsWindowVisible(hwnd):
                title = win32gui.GetWindowText(hwnd)
                if title.strip() == self.title_exact:
                    matched.append((hwnd, title))

        win32gui.EnumWindows(callback, None)

        if not matched:
            raise RuntimeError(f"找不到窗口：{self.title_exact}")

        self.hwnd, self.title = matched[0]
        if self.logger:
            self.logger.info(f"[WINDOW] found hwnd={self.hwnd}, title={self.title}")
        return self.hwnd

    def activate(self):
        if self.hwnd is None:
            self.find()

        if win32gui.IsIconic(self.hwnd):
            win32gui.ShowWindow(self.hwnd, win32con.SW_RESTORE)
            time.sleep(0.5)

        try:
            win32gui.SetForegroundWindow(self.hwnd)
        except Exception as exc:
            if self.logger:
                self.logger.warning(f"[WINDOW] SetForegroundWindow failed: {exc}")

        time.sleep(0.5)

    def toggle_fullscreen_f11(self):
        import pyautogui
        self.activate()
        pyautogui.press("f11")
        time.sleep(1.0)

    def get_client_region(self) -> tuple[int, int, int, int]:
        if self.hwnd is None:
            self.find()

        left, top, right, bottom = win32gui.GetClientRect(self.hwnd)
        screen_left, screen_top = win32gui.ClientToScreen(self.hwnd, (left, top))
        screen_right, screen_bottom = win32gui.ClientToScreen(self.hwnd, (right, bottom))

        self.region = (screen_left, screen_top, screen_right, screen_bottom)
        if self.logger:
            self.logger.info(
                f"[WINDOW] client region={self.region}, "
                f"size={screen_right - screen_left}x{screen_bottom - screen_top}"
            )
        return self.region

    def locate(self, activate: bool = True, make_fullscreen_by_f11: bool = False) -> WindowInfo:
        self.find()
        if activate:
            self.activate()
        if make_fullscreen_by_f11:
            self.toggle_fullscreen_f11()
        region = self.get_client_region()
        return WindowInfo(hwnd=self.hwnd, title=self.title or "", region=region)
