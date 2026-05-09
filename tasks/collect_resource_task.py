"""
tasks/collect_resource_task.py

ROK 收城内资源任务占位。
当前项目先跑最小闭环 open_close_test_task；后续把微信模板换成 ROK 的 city_resource_icon 后再实现。
"""

from core.enums import StepStatus
from core.models import StepResult
from tasks.base_task import BaseTask


class CollectResourceTask(BaseTask):
    name = "collect_resource"

    def precheck(self, ctx):
        return StepResult(status=StepStatus.SKIP, message="collect_resource not implemented in MVP")

    def navigate(self, ctx):
        return StepResult(status=StepStatus.SKIP, message="collect_resource not implemented in MVP")

    def execute(self, ctx):
        return StepResult(status=StepStatus.SKIP, message="collect_resource not implemented in MVP")

    def verify(self, ctx):
        return StepResult(status=StepStatus.SKIP, message="collect_resource not implemented in MVP")
