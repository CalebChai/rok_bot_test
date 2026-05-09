"""
core/logger.py

创建日志。所有状态、识别、点击、失败都应该写日志。
"""

import logging
import os
import time


def create_logger(log_dir: str = "logs"):
    os.makedirs(log_dir, exist_ok=True)
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    log_path = os.path.join(log_dir, f"runtime_{timestamp}.log")

    logger = logging.getLogger("rok_auto_v2")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")

    if logger.handlers:
        logger.handlers.clear()

    file_handler = logging.FileHandler(log_path, encoding="utf-8")
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    logger.info(f"logger initialized: {log_path}")
    return logger
