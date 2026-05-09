"""
core/capture_dxcam.py

DXcam 截图模块。
只截 BlueStacks 客户区，不截整个桌面。
"""

import os
import time

import cv2
import dxcam


class DxcamCapture:
    def __init__(
        self,
        region: tuple[int, int, int, int],
        output_idx: int = 0,
        target_fps: int = 30,
        save_dir: str = "logs/screenshots",
        logger=None,
    ):
        self.region = region
        self.output_idx = output_idx
        self.target_fps = target_fps
        self.save_dir = save_dir
        self.logger = logger
        self.camera = None
        self.last_frame = None
        self.last_path = None
        os.makedirs(self.save_dir, exist_ok=True)

    def start(self):
        if self.camera is not None:
            return
        self.camera = dxcam.create(output_idx=self.output_idx, output_color="BGR", backend="dxgi")
        self.camera.start(region=self.region, target_fps=self.target_fps, video_mode=True)
        if self.logger:
            self.logger.info(f"[CAPTURE] dxcam started region={self.region}, fps={self.target_fps}")

    def get_frame(self, wait_timeout: float = 2.0):
        if self.camera is None:
            self.start()

        start = time.time()
        while time.time() - start < wait_timeout:
            frame = self.camera.get_latest_frame()
            if frame is not None:
                self.last_frame = frame
                return frame
            time.sleep(0.02)
        return None

    def save_debug_frame(self, reason: str = "debug"):
        if self.last_frame is None:
            self.get_frame()
        if self.last_frame is None:
            return None

        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{reason}.png"
        path = os.path.join(self.save_dir, filename)
        cv2.imwrite(path, self.last_frame)
        self.last_path = path
        if self.logger:
            self.logger.info(f"[CAPTURE] debug frame saved={path}")
        return path

    def stop(self):
        if self.camera is not None:
            self.camera.stop()
            self.camera.release()
            self.camera = None
            if self.logger:
                self.logger.info("[CAPTURE] dxcam stopped")
