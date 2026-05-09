"""
core/enums.py

集中定义全局状态、任务状态、识别场景、步骤结果。
不要在工程里到处使用字符串硬编码状态名。
"""

from enum import Enum, auto


class Scene(Enum):
    """识别层输出的当前画面场景。"""
    HOME_SCREEN = auto()       # 安卓桌面/模拟器桌面，例如能看到微信图标
    APP_OPEN = auto()          # 测试 App 已打开，例如微信内部界面
    CITY = auto()              # ROK 城市界面，后续接 ROK 时使用
    WORLD_MAP = auto()         # ROK 世界地图，后续接 ROK 时使用
    TRAINING = auto()          # ROK 训练界面，后续接 ROK 时使用
    QUEST = auto()             # ROK 任务/奖励界面，后续接 ROK 时使用
    POPUP = auto()             # 通用弹窗
    LOADING = auto()           # 加载中
    UNKNOWN = auto()           # 未知画面


class GlobalState(Enum):
    """全局状态机状态。"""
    INIT = auto()
    FIND_WINDOW = auto()
    START_CAPTURE = auto()
    CAPTURE_SCREEN = auto()
    DETECT_SCENE = auto()
    HANDLE_POPUP = auto()
    RECOVER_HOME = auto()
    SELECT_TASK = auto()
    RUN_TASK = auto()
    IDLE = auto()
    ERROR = auto()
    STOPPED = auto()


class TaskState(Enum):
    """单个任务内部状态。"""
    PENDING = auto()
    PRECHECK = auto()
    NAVIGATE = auto()
    EXECUTE = auto()
    VERIFY = auto()
    SUCCESS = auto()
    FAILED = auto()
    RETRY = auto()
    SKIPPED = auto()
    COOLDOWN = auto()


class StepStatus(Enum):
    """任务中每一步的执行结果。"""
    SUCCESS = auto()
    FAILED = auto()
    RETRY = auto()
    SKIP = auto()
    FATAL = auto()
