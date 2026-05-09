"""
vision/recognizer.py

识别层入口。
从 Capture 获取 frame，调用 TemplateMatcher，输出 ScreenState。
"""

from core.enums import Scene
from core.models import ScreenState


class ScreenRecognizer:
    def __init__(self, capture, template_engine=None, ocr_engine=None, yolo_engine=None, logger=None):
        self.capture = capture
        self.template_engine = template_engine
        self.ocr_engine = ocr_engine
        self.yolo_engine = yolo_engine
        self.logger = logger

    def analyze(self) -> ScreenState:
        frame = self.capture.get_frame()
        elements = []
        ocr_results = []

        if frame is None:
            return ScreenState(scene=Scene.UNKNOWN, scene_confidence=0.0, elements=[], raw_frame=None)

        if self.template_engine:
            elements.extend(self.template_engine.detect_all(frame))

        if self.yolo_engine:
            elements.extend(self.yolo_engine.detect(frame))

        if self.ocr_engine:
            ocr_results.extend(self.ocr_engine.read_rois(frame))

        scene, confidence = self.detect_scene(elements)

        state = ScreenState(
            scene=scene,
            scene_confidence=confidence,
            elements=elements,
            ocr_results=ocr_results,
            raw_frame=frame,
            screenshot_path=self.capture.last_path,
        )
        if self.logger:
            self.logger.info(
                f"[RECOGNIZER] scene={scene.name}, conf={confidence:.3f}, "
                f"elements={[f'{e.name}:{e.confidence:.2f}' for e in elements]}"
            )
        return state

    def detect_scene(self, elements):
        names = {e.name: e.confidence for e in elements}

        # 这个最小闭环只判断两类：桌面和微信已打开。
        # 后面接 ROK 时，在这里增加 city_anchor / map_anchor / popup_panel 等证据。
        if "wechat_inside" in names:
            return Scene.APP_OPEN, names["wechat_inside"]

        if "wechat_icon" in names:
            return Scene.HOME_SCREEN, names["wechat_icon"]

        if "popup_panel" in names:
            return Scene.POPUP, names["popup_panel"]

        return Scene.UNKNOWN, 0.0
