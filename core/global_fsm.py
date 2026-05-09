"""
core/global_fsm.py

全局状态机。负责启动截图、识别当前场景、选择任务、运行任务。
当前最小闭环主要用于 open_close_test_task。
"""

from core.enums import GlobalState, Scene, TaskState


class GlobalFSM:
    def __init__(self, ctx, scheduler, popup_handler=None, stop_after_task: bool = True):
        self.ctx = ctx
        self.scheduler = scheduler
        self.popup_handler = popup_handler
        self.stop_after_task = stop_after_task
        self.state = GlobalState.INIT
        self.running = True
        self.current_task = None
        self.error_count = 0
        self.max_error = 3

    def run(self):
        while self.running:
            self.ctx.logger.info(f"[GLOBAL] state={self.state.name}")
            try:
                if self.state == GlobalState.INIT:
                    self.state = GlobalState.START_CAPTURE

                elif self.state == GlobalState.START_CAPTURE:
                    self.ctx.capture.start()
                    self.state = GlobalState.CAPTURE_SCREEN

                elif self.state == GlobalState.CAPTURE_SCREEN:
                    self.ctx.refresh_screen()
                    self.state = GlobalState.DETECT_SCENE

                elif self.state == GlobalState.DETECT_SCENE:
                    self.handle_detect_scene()

                elif self.state == GlobalState.HANDLE_POPUP:
                    self.handle_popup()

                elif self.state == GlobalState.SELECT_TASK:
                    self.handle_select_task()

                elif self.state == GlobalState.RUN_TASK:
                    self.handle_run_task()

                elif self.state == GlobalState.IDLE:
                    self.ctx.action.wait(2.0, reason="global idle")
                    self.state = GlobalState.CAPTURE_SCREEN

                elif self.state == GlobalState.ERROR:
                    self.handle_error()

                elif self.state == GlobalState.STOPPED:
                    self.running = False

                else:
                    self.state = GlobalState.ERROR

            except KeyboardInterrupt:
                self.ctx.logger.warning("[GLOBAL] stopped by user")
                self.state = GlobalState.STOPPED
            except Exception as exc:
                self.ctx.logger.exception(f"[GLOBAL] exception: {exc}")
                self.state = GlobalState.ERROR

        self.ctx.capture.stop()
        self.ctx.logger.info("[GLOBAL] stopped")

    def handle_detect_scene(self):
        screen = self.ctx.current_screen
        self.ctx.logger.info(
            f"[GLOBAL] scene={screen.scene.name}, conf={screen.scene_confidence:.3f}, "
            f"elements={[e.name for e in screen.elements]}"
        )
        if screen.scene == Scene.POPUP and self.popup_handler:
            self.state = GlobalState.HANDLE_POPUP
        else:
            self.state = GlobalState.SELECT_TASK

    def handle_popup(self):
        ok = self.popup_handler.handle(self.ctx)
        self.state = GlobalState.CAPTURE_SCREEN if ok else GlobalState.ERROR

    def handle_select_task(self):
        task = self.scheduler.select_next_task()
        if task is None:
            self.current_task = None
            self.state = GlobalState.IDLE
            return
        self.current_task = task
        self.state = GlobalState.RUN_TASK

    def handle_run_task(self):
        if self.current_task is None:
            self.state = GlobalState.SELECT_TASK
            return

        result = self.current_task.run(self.ctx)
        self.ctx.logger.info(f"[GLOBAL] task={self.current_task.name}, result={result.name}")
        self.current_task.reset()

        if self.stop_after_task and result == TaskState.SUCCESS:
            self.state = GlobalState.STOPPED
        else:
            self.state = GlobalState.CAPTURE_SCREEN

    def handle_error(self):
        self.error_count += 1
        self.ctx.save_debug(f"global_error_{self.error_count}")
        if self.error_count > self.max_error:
            self.state = GlobalState.STOPPED
        else:
            self.state = GlobalState.CAPTURE_SCREEN
