import sys
import pygame as py
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from Aircraft.module import (
    log
)

from Aircraft.core.bootstrap import boot
import Aircraft.menu.main_menu as main


def start() -> int:
    try:
        boot.GLOBAL_EVENT.scene.set_current_scene(main.main_menu)
        boot.GLOBAL_EVENT.scene.get_current_scene()
    except Exception:
        log.exception("Fatal error")
        return 1
    finally:
        py.quit()
    return 0

if __name__ == "__main__":
    raise SystemExit(start())