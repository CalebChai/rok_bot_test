"""
core/scheduler.py

任务调度器。根据 enabled、priority、cooldown 选择下一个任务。
"""


class TaskScheduler:
    def __init__(self, tasks, task_config, logger=None):
        self.tasks = tasks
        self.task_config = task_config
        self.logger = logger

    def select_next_task(self):
        candidates = []
        for task in self.tasks:
            cfg = self.task_config.get(task.name, {})
            if not cfg.get("enabled", False):
                continue
            if task.is_in_cooldown():
                continue
            candidates.append((cfg.get("priority", 0), task))

        if not candidates:
            return None

        candidates.sort(key=lambda x: x[0], reverse=True)
        selected = candidates[0][1]
        if self.logger:
            self.logger.info(f"[SCHEDULER] selected task={selected.name}")
        return selected
