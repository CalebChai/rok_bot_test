"""
tasks/gather_resource_task.py

ROK 地图采集任务占位。这个任务最复杂，建议最后实现。
"""

from core.enums import StepStatus
from core.models import StepResult
from tasks.base_task import BaseTask


class GatherResourceTask(BaseTask):
    name = "gather_resource"

    def precheck(self, ctx):
        return StepResult(status=StepStatus.SKIP, message="gather_resource not implemented in MVP")

    def navigate(self, ctx):
        return StepResult(status=StepStatus.SKIP, message="gather_resource not implemented in MVP")

    def execute(self, ctx):
        return StepResult(status=StepStatus.SKIP, message="gather_resource not implemented in MVP")

    def verify(self, ctx):
        return StepResult(status=StepStatus.SKIP, message="gather_resource not implemented in MVP")
