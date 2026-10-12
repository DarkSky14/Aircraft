import sys
import pygame as py
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from Aircraft.module.file_manager.logger import log
from Aircraft.core.bootstrap import boot, AppContext, create_context
#from Aircraft.module.event import SceneManager
import Aircraft.menu.main_menu as main


class Main:
    def __init__(self, ctx: AppContext = create_context()) -> None:
        self.ctx = ctx


def start() -> int:
    try:
        boot.global_event.scene.set_current_scene(main.main_menu)
        boot.global_event.scene.get_current_scene()
    except Exception:
        log.exception("Fatal error")
        return 1
    finally:
        py.quit()
    return 0

if __name__ == "__main__":
    raise SystemExit(start())