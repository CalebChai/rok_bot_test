"""
tasks/training_task.py

ROK 训练任务占位。后续接入建筑坐标和 train_button / confirm_train_button 模板后实现。
"""

from core.enums import StepStatus
from core.models import StepResult
from tasks.base_task import BaseTask


class TrainingTask(BaseTask):
    name = "training"

    def precheck(self, ctx):
        return StepResult(status=StepStatus.SKIP, message="training not implemented in MVP")

    def navigate(self, ctx):
        return StepResult(status=StepStatus.SKIP, message="training not implemented in MVP")

    def execute(self, ctx):
        return StepResult(status=StepStatus.SKIP, message="training not implemented in MVP")

    def verify(self, ctx):
        return StepResult(status=StepStatus.SKIP, message="training not implemented in MVP")
