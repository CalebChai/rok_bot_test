"""
tasks/base_task.py

所有任务的基类。统一任务生命周期：
PRECHECK -> NAVIGATE -> EXECUTE -> VERIFY -> SUCCESS / FAILED / SKIPPED
"""

import time
from abc import ABC, abstractmethod

from core.enums import StepStatus, TaskState
from core.models import StepResult


class BaseTask(ABC):
    name = "base_task"

    def __init__(self, max_retry: int = 2, cooldown_sec: float = 60.0):
        self.state = TaskState.PENDING
        self.retry_count = 0
        self.max_retry = max_retry
        self.cooldown_sec = cooldown_sec
        self.last_run_time = 0.0
        self.last_error = ""

    def is_in_cooldown(self) -> bool:
        return time.time() - self.last_run_time < self.cooldown_sec

    def reset(self):
        self.state = TaskState.PENDING
        self.retry_count = 0
        self.last_error = ""

    def run(self, ctx) -> TaskState:
        self.state = TaskState.PRECHECK

        while True:
            ctx.logger.info(f"[TASK:{self.name}] state={self.state.name}")

            if self.state == TaskState.PRECHECK:
                result = self.precheck(ctx)
            elif self.state == TaskState.NAVIGATE:
                result = self.navigate(ctx)
            elif self.state == TaskState.EXECUTE:
                result = self.execute(ctx)
            elif self.state == TaskState.VERIFY:
                result = self.verify(ctx)
            elif self.state == TaskState.RETRY:
                result = self.retry(ctx)
            elif self.state in (TaskState.SUCCESS, TaskState.FAILED, TaskState.SKIPPED, TaskState.COOLDOWN):
                self.last_run_time = time.time()
                ctx.logger.info(f"[TASK:{self.name}] finished={self.state.name}")
                return self.state
            else:
                self.state = TaskState.FAILED
                continue

            self.handle_result(result, ctx)

    def handle_result(self, result: StepResult, ctx):
        ctx.logger.info(f"[TASK:{self.name}] result={result.status.name}, msg={result.message}")

        if result.status == StepStatus.SUCCESS:
            self.state = result.next_state or self.next_default_state()
        elif result.status == StepStatus.SKIP:
            self.state = TaskState.SKIPPED
        elif result.status in (StepStatus.RETRY, StepStatus.FAILED):
            self.last_error = result.message
            self.state = TaskState.RETRY
        elif result.status == StepStatus.FATAL:
            self.last_error = result.message
            self.state = TaskState.FAILED

    def next_default_state(self):
        order = [TaskState.PRECHECK, TaskState.NAVIGATE, TaskState.EXECUTE, TaskState.VERIFY, TaskState.SUCCESS]
        idx = order.index(self.state)
        return order[idx + 1]

    def retry(self, ctx) -> StepResult:
        self.retry_count += 1
        ctx.logger.warning(f"[TASK:{self.name}] retry {self.retry_count}/{self.max_retry}: {self.last_error}")
        ctx.save_debug(f"{self.name}_retry_{self.retry_count}")

        if self.retry_count > self.max_retry:
            return StepResult(
                status=StepStatus.FATAL,
                message=f"max retry exceeded: {self.last_error}",
                next_state=TaskState.FAILED,
            )

        return StepResult(status=StepStatus.SUCCESS, message="retry from NAVIGATE", next_state=TaskState.NAVIGATE)

    @abstractmethod
    def precheck(self, ctx) -> StepResult:
        pass

    @abstractmethod
    def navigate(self, ctx) -> StepResult:
        pass

    @abstractmethod
    def execute(self, ctx) -> StepResult:
        pass

    @abstractmethod
    def verify(self, ctx) -> StepResult:
        pass
