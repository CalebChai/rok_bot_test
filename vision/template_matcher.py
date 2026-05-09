"""
vision/template_matcher.py

OpenCV 模板匹配模块。
支持：
1. 单模板最佳匹配
2. ROI 限制
3. 多尺度匹配
4. 返回 Detection
5. 保存 overlay 调试图
"""

from __future__ import annotations

import os
from dataclasses import dataclass

import cv2
import numpy as np

from core.models import Detection


@dataclass
class TemplateSpec:
    name: str
    path: str
    threshold: float = 0.8
    roi: tuple[float, float, float, float] = (0.0, 0.0, 1.0, 1.0)
    scales: tuple[float, ...] = (1.0,)


class TemplateMatcher:
    def __init__(self, template_specs: list[TemplateSpec], overlay_dir: str = "logs/overlays", logger=None):
        self.template_specs = template_specs
        self.overlay_dir = overlay_dir
        self.logger = logger
        self.templates: dict[str, np.ndarray] = {}
        os.makedirs(self.overlay_dir, exist_ok=True)
        self._load_templates()

    def _load_templates(self):
        for spec in self.template_specs:
            if not os.path.exists(spec.path):
                raise FileNotFoundError(f"模板不存在：{spec.path}")
            img = cv2.imread(spec.path, cv2.IMREAD_COLOR)
            if img is None:
                raise RuntimeError(f"模板读取失败：{spec.path}")
            self.templates[spec.name] = img
            if self.logger:
                self.logger.info(f"[TEMPLATE] loaded {spec.name}: {spec.path}")

    @staticmethod
    def from_config(config: dict, base_dir: str, logger=None):
        specs = []
        for name, item in config.get("templates", {}).items():
            rel_path = item["path"]
            path = rel_path if os.path.isabs(rel_path) else os.path.join(base_dir, rel_path)
            specs.append(
                TemplateSpec(
                    name=name,
                    path=path,
                    threshold=float(item.get("threshold", 0.8)),
                    roi=tuple(item.get("roi", [0.0, 0.0, 1.0, 1.0])),
                    scales=tuple(item.get("scales", [1.0])),
                )
            )
        return TemplateMatcher(specs, overlay_dir=config.get("overlay_dir", "logs/overlays"), logger=logger)

    def detect_all(self, frame) -> list[Detection]:
        detections: list[Detection] = []
        if frame is None:
            return detections
        for spec in self.template_specs:
            detection = self.match_one(frame, spec)
            if detection:
                detections.append(detection)
        return detections

    def match_one(self, frame, spec: TemplateSpec) -> Detection | None:
        template = self.templates[spec.name]
        h, w = frame.shape[:2]

        rx1, ry1, rx2, ry2 = spec.roi
        x1 = max(0, min(w - 1, int(rx1 * w)))
        y1 = max(0, min(h - 1, int(ry1 * h)))
        x2 = max(x1 + 1, min(w, int(rx2 * w)))
        y2 = max(y1 + 1, min(h, int(ry2 * h)))

        crop = frame[y1:y2, x1:x2]
        if crop.size == 0:
            return None

        crop_gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)

        best_score = -1.0
        best_box = None

        for scale in spec.scales:
            tpl = template
            if abs(scale - 1.0) > 1e-6:
                tpl = cv2.resize(template, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)

            tpl_gray = cv2.cvtColor(tpl, cv2.COLOR_BGR2GRAY)
            th, tw = tpl_gray.shape[:2]
            ch, cw = crop_gray.shape[:2]
            if tw > cw or th > ch:
                continue

            result = cv2.matchTemplate(crop_gray, tpl_gray, cv2.TM_CCOEFF_NORMED)
            _, max_val, _, max_loc = cv2.minMaxLoc(result)

            if max_val > best_score:
                bx1, by1 = max_loc
                bx2, by2 = bx1 + tw, by1 + th
                best_score = float(max_val)
                best_box = (bx1 + x1, by1 + y1, bx2 + x1, by2 + y1)

        if best_box is None:
            if self.logger:
                self.logger.info(f"[TEMPLATE] {spec.name} no valid scale")
            return None

        if self.logger:
            self.logger.info(f"[TEMPLATE] {spec.name} best_score={best_score:.3f}, threshold={spec.threshold:.3f}")

        if best_score < spec.threshold:
            return None

        bx1, by1, bx2, by2 = best_box
        cx = (bx1 + bx2) // 2
        cy = (by1 + by2) // 2
        return Detection(
            name=spec.name,
            method="template",
            confidence=best_score,
            bbox=(bx1, by1, bx2, by2),
            center=(cx, cy),
        )

    def save_overlay(self, frame, detections: list[Detection], filename: str):
        if frame is None:
            return None
        output = frame.copy()
        for det in detections:
            x1, y1, x2, y2 = det.bbox
            cv2.rectangle(output, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(
                output,
                f"{det.name}:{det.confidence:.2f}",
                (x1, max(0, y1 - 8)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2,
            )
        path = os.path.join(self.overlay_dir, filename)
        cv2.imwrite(path, output)
        return path
