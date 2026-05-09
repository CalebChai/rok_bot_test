"""
core/coordinate_mapper.py

坐标转换模块。
识别层输出模拟器客户区坐标，pyautogui 需要 Windows 屏幕坐标。
"""


class CoordinateMapper:
    def __init__(self, region: tuple[int, int, int, int]):
        self.region = region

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

    def client_to_screen(self, x: int | float, y: int | float) -> tuple[int, int]:
        return int(self.left + x), int(self.top + y)

    def ratio_to_client(self, x_ratio: float, y_ratio: float) -> tuple[int, int]:
        return int(x_ratio * self.width), int(y_ratio * self.height)

    def ratio_to_screen(self, x_ratio: float, y_ratio: float) -> tuple[int, int]:
        x, y = self.ratio_to_client(x_ratio, y_ratio)
        return self.client_to_screen(x, y)

    def inside_client(self, x: int | float, y: int | float) -> bool:
        return 0 <= x < self.width and 0 <= y < self.height
