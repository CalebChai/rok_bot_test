"""
tasks/open_close_test_task.py

最小闭环任务：打开微信并关闭微信。
这是把你原来的单文件脚本拆成任务状态机后的版本。

流程：
1. PRECHECK：检查当前不在 cooldown。
2. NAVIGATE：查找 wechat_icon。
3. EXECUTE：点击 wechat_icon。
4. VERIFY phase=VERIFY_OPENED：验证 wechat_inside 出现。
5. VERIFY phase=VERIFY_CLOSED：按 ESC/HOME 关闭后，验证 wechat_icon 重新出现。
"""

from core.enums import Scene, StepStatus, TaskState
from core.models import StepResult
from tasks.base_task import BaseTask


class OpenCloseTestTask(BaseTask):
    name = "open_close_test"

    def __init__(self, max_retry=1, cooldown_sec=3, open_wait_sec=3.0, esc_close_times=3, use_home=True):
        super().__init__(max_retry=max_retry, cooldown_sec=cooldown_sec)
        self.open_wait_sec = open_wait_sec
        self.esc_close_times = esc_close_times
        self.use_home = use_home
        self.wechat_icon = None
        self.phase = "VERIFY_OPENED"

    def precheck(self, ctx) -> StepResult:
        if self.is_in_cooldown():
            return StepResult(status=StepStatus.SKIP, message="open_close_test in cooldown")
        self.wechat_icon = None
        self.phase = "VERIFY_OPENED"
        return StepResult(status=StepStatus.SUCCESS, message="precheck passed", next_state=TaskState.NAVIGATE)

    def navigate(self, ctx) -> StepResult:
        screen = ctx.refresh_screen()
        icon = screen.find("wechat_icon", min_conf=ctx.config["templates_threshold"].get("wechat_icon", 0.78))

        if not icon:
            ctx.save_debug("wechat_icon_not_found")
            return StepResult(status=StepStatus.RETRY, message="wechat_icon not found")

        self.wechat_icon = icon
        return StepResult(
            status=StepStatus.SUCCESS,
            message=f"wechat_icon found conf={icon.confidence:.3f}, center={icon.center}",
            next_state=TaskState.EXECUTE,
        )

    def execute(self, ctx) -> StepResult:
        if self.wechat_icon is None:
            return StepResult(status=StepStatus.RETRY, message="wechat_icon missing before execute")

        result = ctx.action.tap_detection(self.wechat_icon, reason="open wechat")
        if not result.success:
            return StepResult(status=StepStatus.RETRY, message=result.message)

        ctx.action.wait(self.open_wait_sec, reason="wait wechat open")
        self.phase = "VERIFY_OPENED"
        return StepResult(status=StepStatus.SUCCESS, message="wechat icon clicked", next_state=TaskState.VERIFY)

    def verify(self, ctx) -> StepResult:
        if self.phase == "VERIFY_OPENED":
            screen = ctx.refresh_screen()
            inside_threshold = ctx.config["templates_threshold"].get("wechat_inside", 0.78)
            inside = screen.find("wechat_inside", min_conf=inside_threshold)

            if not inside:
                ctx.save_debug("wechat_inside_not_found")
                return StepResult(status=StepStatus.RETRY, message="wechat_inside not found after open")

            ctx.logger.info(f"[TASK:{self.name}] wechat opened conf={inside.confidence:.3f}")
            ctx.action.close_by_escape(esc_times=self.esc_close_times, use_home=self.use_home)
            self.phase = "VERIFY_CLOSED"
            return StepResult(status=StepStatus.SUCCESS, message="wechat opened and close keys sent", next_state=TaskState.VERIFY)

        if self.phase == "VERIFY_CLOSED":
            screen = ctx.refresh_screen()
            icon_threshold = ctx.config["templates_threshold"].get("wechat_icon", 0.78)
            icon = screen.find("wechat_icon", min_conf=icon_threshold)

            if not icon:
                ctx.save_debug("wechat_not_closed")
                return StepResult(status=StepStatus.RETRY, message="wechat_icon not found after close")

            return StepResult(status=StepStatus.SUCCESS, message="wechat opened and closed successfully", next_state=TaskState.SUCCESS)

        return StepResult(status=StepStatus.FATAL, message=f"unknown phase: {self.phase}")
