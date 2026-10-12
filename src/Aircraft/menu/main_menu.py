import sys

import pygame as py
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from Aircraft.module import (
    log
)
from Aircraft.core.bootstrap import boot
from Aircraft.core.app_state import MainMenuState

from Aircraft.menu.settings_menu import options
from Aircraft.menu.language_menu import language_get
from Aircraft.menu.level_menu import level


def exit_game():
    MainMenuState.work = False


button_p = boot.button_p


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


def _button_1_callback_():
    boot.config.check({"effect": "True"}, boot.clicks)
    if not button_p.move_status:
        boot.GLOBAL_EVENT.scene.set_current_scene(level)
        button_p.set_func(button_p.get("button_1"), exit_game)
        _button_hide()


def _button_2_callback_():
    boot.config.check({"effect": "True"}, boot.clicks)
    if not button_p.move_status:
        boot.GLOBAL_EVENT.scene.set_current_scene(options)
        button_p.set_func(button_p.get("button_2"), options, exit_game)
        _button_hide()


def _button_3_callback_():
    boot.config.check({"effect": "True"}, boot.clicks)
    if not button_p.move_status:
        boot.GLOBAL_EVENT.scene.set_current_scene(language_get)
        button_p.set_func(button_p.get("button_3"), exit_game)
        _button_hide()


def _button_4_callback_():
    boot.config.check({"effect": "True"}, boot.return_exit)
    if not button_p.move_status:
        MainMenuState.work = False


_buttons = (
    ("button_1", _button_1_callback_, "start"),
    ("button_2", _button_2_callback_, "settings"),
    ("button_3", _button_3_callback_, "language"),
    ("button_4", _button_4_callback_, "exit"),
)


def draw_menu_buttons():
    for button, callback, text_key in _buttons:
        button_p.animation(button_p.get(button))
        button_p.callback(button, callback)
        button_p.get_text(button, boot.standard_text.set_base_text(text_key))


def main_menu():
    _button_get()

    boot.set_fps(60)

    try:
        while MainMenuState.work:
            boot.GLOBAL_EVENT.event_pool()
            if boot.GLOBAL_EVENT.comparison_type(py.QUIT):
                MainMenuState.work = False

            boot.GLOBAL_EVENT.mouse.mouse_get()
            boot.background()

            draw_menu_buttons()
            boot.GLOBAL_EVENT.task.get_tasks()

            boot.GLOBAL_EVENT.mouse.event_button_check(
                boot.standard_curs, boot.click_cursor, boot.sound_scroll
            )
            boot.big_text.draw_text(
                boot.big_text.set_base_text("main_menu"), 0.05 * boot.width, 0.20 * boot.height
            )

            boot.get_fps(coordinate=(0.0022 * boot.width, boot.height))
            boot.tick_fps()
            #surface = py.transform.scale(boot.main_surface, (1920, 1080))
            #boot.auto_resize_surface.blit(surface)
            boot.update_display()

    except Exception as e:
        log.exception("Unhandled error in main: %s", e)
        raise

    boot.GLOBAL_EVENT.scene.close_scene()
    MainMenuState.work = True


if __name__ == "__main__":
    log.info("Successful start...")
    main_menu()
