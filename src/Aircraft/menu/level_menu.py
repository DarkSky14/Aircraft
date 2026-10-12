import sys

import pygame as py
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from Aircraft.core.app_state import LevelState
from Aircraft.menu.game import source, ENEMY_EVENT
from Aircraft.module import log
from Aircraft.core.bootstrap import boot


def exit_level():
    LevelState.work = False

button_p = boot.button_p

def _button_get():
    button_p.moved(
        button_p.get("button_1"), 0.032, None, 0.5
    )
    button_p.moved(
        button_p.get("button_2"), 0.032, None, 0.5
    )
    button_p.moved(
        button_p.get("button_3"), 0.032, None, 0.5
    )
    button_p.moved(
        button_p.get("button_4"), 0.032, None, 0.5
    )

def _button_hide():
    button_p.moved(
        button_p.get("button_1"), -0.22, None, 0.5
    )
    button_p.moved(
        button_p.get("button_2"), -0.22, None, 0.5
    )
    button_p.moved(
        button_p.get("button_3"), -0.22, None, 0.5
    )
    button_p.moved(
        button_p.get("button_4"), -0.22, None, 0.5
    )

def _button_1_callback_():
    boot.config.check({"effect": "True"}, boot.clicks)
    if not button_p.move_status:
        source(1, 3, ENEMY_EVENT, 30, {"level": 1})
        boot.set_fps(60)

def _button_2_callback_():
    boot.config.check({"effect": "True"}, boot.clicks)
    if boot.config.get_value("level", 0) >= 1 and  not button_p.move_status:
        source(2, 5, ENEMY_EVENT, 300, {"level": 2}, enemy_timer_spawn= 3000)
        boot.set_fps(60)

def _button_3_callback_():
    boot.config.check({"effect": "True"}, boot.clicks)
    if boot.config.get_value("level", 0) >= 2 and not button_p.move_status:
        source(3, 7, ENEMY_EVENT, 1500, {"level": 3}, enemy_timer_spawn= 2000)
        boot.set_fps(60)

def _button_4_callback_():
    boot.config.check({"effect": "True"}, boot.return_exit)
    if not button_p.move_status:
        button_p.set_func(button_p.get("button_4"), exit_level)
        _button_hide()

_buttons = (
    ("button_1", _button_1_callback_, "level_1"),
    ("button_2", _button_2_callback_, "level_2"),
    ("button_3", _button_3_callback_, "level_3"),
    ("button_4", _button_4_callback_, "exit"),
)

def draw_menu_buttons():
    for button, callback, text_key in _buttons:
        button_p.animation(button_p.get(button))
        button_p.callback(button, callback)
        button_p.get_text(button, boot.standard_text.set_base_text(text_key))

def level():
    _button_get()

    boot.set_fps(60)

    def initialize():
        for event in boot.GLOBAL_EVENT.event_pool():
            if event.type == py.QUIT:
                py.quit()
                sys.exit()

            if event.type == py.KEYDOWN and event.key == py.K_ESCAPE:
                boot.config.check({"effect": "True"}, boot.return_exit)
                if not button_p.move_status:
                    button_p.set_func(button_p.get("button_4"), exit_level)
                    _button_hide()

        boot.GLOBAL_EVENT.mouse.mouse_get()
        boot.background()

        draw_menu_buttons()
        boot.GLOBAL_EVENT.task.get_tasks()

        boot.GLOBAL_EVENT.mouse.event_button_check(
            boot.standard_curs, boot.click_cursor, boot.sound_scroll
        )
        text = boot.standard_text.set_base_text("level")
        boot.big_text.draw_text(text, 0.05 * boot.width, 0.20 * boot.height)

        boot.get_fps(coordinate=(0.0022*boot.width, boot.height))
        boot.tick_fps()
        boot.update_display()

    try:
        while LevelState.work:
            initialize()
    except Exception as e:
        log.exception("Unhandled error in level: %s", e)
        raise

    boot.GLOBAL_EVENT.scene.close_scene()
    LevelState.work = True


if __name__ == "__main__":
    boot.set_fps(60)
    level()
