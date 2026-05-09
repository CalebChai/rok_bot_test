"""
tasks/claim_reward_task.py

ROK 领奖励任务占位。后续接入 quest_icon / claim_button 模板后实现。
"""

from core.enums import StepStatus
from core.models import StepResult
from tasks.base_task import BaseTask


class ClaimRewardTask(BaseTask):
    name = "claim_reward"

    def precheck(self, ctx):
        return StepResult(status=StepStatus.SKIP, message="claim_reward not implemented in MVP")

    def navigate(self, ctx):
        return StepResult(status=StepStatus.SKIP, message="claim_reward not implemented in MVP")

    def execute(self, ctx):
        return StepResult(status=StepStatus.SKIP, message="claim_reward not implemented in MVP")

    def verify(self, ctx):
        return StepResult(status=StepStatus.SKIP, message="claim_reward not implemented in MVP")
