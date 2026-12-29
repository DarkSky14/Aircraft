import sys
import pygame as py
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from Aircraft.module.file_manager.logger import log
from Aircraft.core.bootstrap import create_context
from Aircraft.menu.main_menu import MainMenu


def start() -> int:
    boot = create_context()
    boot.global_event.scene.add_boot(boot)
    boot.global_event.scene.add_scene("MainMenu", MainMenu)
    try:
        boot.global_event.scene.push("MainMenu")
        boot.global_event.scene.get_current_scene()
    except Exception as e:
        log.exception("Fatal error %s", e, stack_info=True)
        return 1
    finally:
        py.quit()
    return 0

if __name__ == "__main__":
    raise SystemExit(start())