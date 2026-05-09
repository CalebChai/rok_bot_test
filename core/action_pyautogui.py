"""
core/action_pyautogui.py

Windows 输入动作层。
负责 pyautogui 点击、按键、滑动，并做坐标映射。
任务层不要直接调用 pyautogui。
"""

import time

import pyautogui

from core.enums import Scene
from core.models import ActionResult


class PyAutoGUIActionExecutor:
    def __init__(self, mapper, recognizer, logger=None):
        self.mapper = mapper
        self.recognizer = recognizer
        self.logger = logger
        pyautogui.PAUSE = 0.03

    def _log(self, message: str):
        if self.logger:
            self.logger.info(message)
        else:
            print(message)

    def wait(self, seconds: float, reason: str = ""):
        self._log(f"[ACTION] wait {seconds:.2f}s reason={reason}")
        time.sleep(seconds)

    def tap_client(self, x: int | float, y: int | float, reason: str = "") -> ActionResult:
        if not self.mapper.inside_client(x, y):
            msg = f"client point out of region: ({x}, {y})"
            self._log(f"[ACTION] {msg}")
            return ActionResult(success=False, message=msg)

        sx, sy = self.mapper.client_to_screen(x, y)
        self._log(f"[ACTION] tap client=({int(x)},{int(y)}) screen=({sx},{sy}) reason={reason}")
        pyautogui.click(sx, sy)
        return ActionResult(success=True, message="tap success", data={"client": (x, y), "screen": (sx, sy)})

    def tap_detection(self, detection, reason: str = "") -> ActionResult:
        if detection is None:
            return ActionResult(success=False, message="detection is None")
        x, y = detection.center
        self._log(
            f"[ACTION] tap_detection name={detection.name}, conf={detection.confidence:.3f}, "
            f"center=({x},{y}), reason={reason}"
        )
        return self.tap_client(x, y, reason=reason or f"tap {detection.name}")

    def press(self, key: str, times: int = 1, interval: float = 0.3, reason: str = "") -> ActionResult:
        self._log(f"[ACTION] press key={key}, times={times}, reason={reason}")
        for _ in range(times):
            pyautogui.press(key)
            time.sleep(interval)
        return ActionResult(success=True, message=f"press {key} success")

    def swipe_client(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        duration: float = 0.3,
        reason: str = "",
    ) -> ActionResult:
        sx1, sy1 = self.mapper.client_to_screen(x1, y1)
        sx2, sy2 = self.mapper.client_to_screen(x2, y2)
        self._log(
            f"[ACTION] swipe client=({x1},{y1})->({x2},{y2}) "
            f"screen=({sx1},{sy1})->({sx2},{sy2}) reason={reason}"
        )
        pyautogui.moveTo(sx1, sy1, duration=0.05)
        pyautogui.dragTo(sx2, sy2, duration=duration, button="left")
        return ActionResult(success=True, message="swipe success")

    def analyze(self):
        return self.recognizer.analyze()

    def wait_until_element(self, element_name: str, min_conf: float = 0.75, timeout: float = 5.0) -> ActionResult:
        start = time.time()
        while time.time() - start < timeout:
            screen = self.analyze()
            target = screen.find(element_name, min_conf=min_conf)
            if target:
                return ActionResult(success=True, message=f"element found: {element_name}", data={"detection": target})
            time.sleep(0.4)
        return ActionResult(success=False, message=f"wait element timeout: {element_name}")

    def wait_until_scene(self, expected_scene: Scene, timeout: float = 5.0) -> ActionResult:
        start = time.time()
        while time.time() - start < timeout:
            screen = self.analyze()
            self._log(
                f"[ACTION] wait scene current={screen.scene.name}, "
                f"expected={expected_scene.name}, conf={screen.scene_confidence:.3f}"
            )
            if screen.scene == expected_scene:
                return ActionResult(success=True, message=f"scene reached: {expected_scene.name}")
            time.sleep(0.4)
        return ActionResult(success=False, message=f"wait scene timeout: {expected_scene.name}")

    def tap_and_wait_element(
        self,
        detection,
        expected_element: str,
        min_conf: float = 0.75,
        timeout: float = 5.0,
        reason: str = "",
    ) -> ActionResult:
        tap_result = self.tap_detection(detection, reason=reason)
        if not tap_result.success:
            return tap_result
        self.wait(0.3, reason="after tap before element verification")
        return self.wait_until_element(expected_element, min_conf=min_conf, timeout=timeout)

    def close_by_escape(self, esc_times: int = 3, use_home: bool = True) -> ActionResult:
        self.press("esc", times=esc_times, interval=0.5, reason="close app by ESC")
        if use_home:
            self.press("home", times=1, interval=0.3, reason="return home")
        self.wait(1.2, reason="after close_by_escape")
        return ActionResult(success=True, message="close_by_escape done")

    def close_common_popup(self) -> ActionResult:
        screen = self.analyze()
        if screen.scene != Scene.POPUP:
            return ActionResult(success=True, message="no popup")

        for name in ("close_button", "confirm_button", "reward_confirm_button"):
            btn = screen.find(name, min_conf=0.75)
            if btn:
                result = self.tap_detection(btn, reason=f"close popup by {name}")
                self.wait(0.8, reason="after popup close")
                return result

        return ActionResult(success=False, message="unknown popup")
