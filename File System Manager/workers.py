import threading
import core

class WorkerBase(threading.Thread):
    def __init__(self, target_func, args, gui_update_func):
        super().__init__(daemon=True)
        self.target_func = target_func
        self.args = args
        self.gui_update_func = gui_update_func
        self.result = None

class DuplicateWorker(WorkerBase):
    def run(self):
        def progress(current, total):
            self.gui_update_func("dup_progress", current, total)
        self.result = core.scan_duplicates(*self.args, progress_callback=progress)
        self.gui_update_func("dup_done", self.result)

class StorageWorker(WorkerBase):
    def run(self):
        def progress(current, total):
            self.gui_update_func("storage_progress", current, total)
        self.result = core.scan_storage(*self.args, progress_callback=progress)
        self.gui_update_func("storage_done", self.result)
