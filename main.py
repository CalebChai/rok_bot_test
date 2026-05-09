"""
main.py

Windows 模拟器视觉自动化最小闭环入口。
当前版本执行：打开微信 -> 验证打开 -> 关闭微信 -> 验证回桌面。

你需要先准备模板：
assets/templates/wechat_icon.png
assets/templates/wechat_inside.png
"""

from __future__ import annotations

import json
from pathlib import Path

from core.action_pyautogui import PyAutoGUIActionExecutor
from core.capture_dxcam import DxcamCapture
from core.context import BotContext
from core.coordinate_mapper import CoordinateMapper
from core.global_fsm import GlobalFSM
from core.logger import create_logger
from core.scheduler import TaskScheduler
from core.window_locator import WindowLocator
from handlers.popup_handler import PopupHandler
from tasks.open_close_test_task import OpenCloseTestTask
from vision.recognizer import ScreenRecognizer
from vision.template_matcher import TemplateMatcher


ROOT_DIR = Path(__file__).resolve().parent


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def main():
    logger = create_logger(str(ROOT_DIR / "logs"))

    window_config = load_json(ROOT_DIR / "config" / "window.json")
    templates_config = load_json(ROOT_DIR / "config" / "templates.json")
    tasks_config = load_json(ROOT_DIR / "config" / "tasks.json")
    buildings_config = load_json(ROOT_DIR / "config" / "buildings.json")

    locator = WindowLocator(window_config["window_title_exact"], logger=logger)
    window_info = locator.locate(
        activate=True,
        make_fullscreen_by_f11=window_config.get("make_fullscreen_by_f11", False),
    )

    mapper = CoordinateMapper(window_info.region)

    capture = DxcamCapture(
        region=window_info.region,
        output_idx=window_config.get("output_idx", 0),
        target_fps=window_config.get("target_fps", 30),
        save_dir=str(ROOT_DIR / "logs" / "screenshots"),
        logger=logger,
    )

    matcher = TemplateMatcher.from_config(
        config=templates_config,
        base_dir=str(ROOT_DIR),
        logger=logger,
    )

    recognizer = ScreenRecognizer(
        capture=capture,
        template_engine=matcher,
        ocr_engine=None,
        yolo_engine=None,
        logger=logger,
    )

    action = PyAutoGUIActionExecutor(
        mapper=mapper,
        recognizer=recognizer,
        logger=logger,
    )

    runtime_config = {
        "window": window_config,
        "tasks": tasks_config,
        "buildings": buildings_config,
        "templates_threshold": {
            name: item.get("threshold", 0.75)
            for name, item in templates_config.get("templates", {}).items()
        },
    }

    ctx = BotContext(
        window_locator=locator,
        capture=capture,
        recognizer=recognizer,
        action=action,
        logger=logger,
        config=runtime_config,
        memory={},
    )

    open_close_cfg = tasks_config.get("open_close_test", {})
    tasks = [
        OpenCloseTestTask(
            max_retry=open_close_cfg.get("max_retry", 1),
            cooldown_sec=open_close_cfg.get("cooldown_sec", 3),
            open_wait_sec=open_close_cfg.get("open_wait_sec", 3.0),
            esc_close_times=open_close_cfg.get("esc_close_times", 3),
            use_home=open_close_cfg.get("use_home", True),
        )
    ]

    scheduler = TaskScheduler(tasks=tasks, task_config=tasks_config, logger=logger)
    popup_handler = PopupHandler(logger=logger)

    fsm = GlobalFSM(
        ctx=ctx,
        scheduler=scheduler,
        popup_handler=popup_handler,
        stop_after_task=window_config.get("stop_after_task", True),
    )
    fsm.run()


if __name__ == "__main__":
    main()
