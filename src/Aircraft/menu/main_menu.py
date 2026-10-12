import sys

import pygame as py
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from Aircraft.module.file_manager.logger import log
from Aircraft.core.bootstrap import boot, standard_curs, click_cursor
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
    boot.config.check({"effect": True}, boot.audio.sfx.click)
    if not button_p.move_status:
        boot.global_event.scene.set_current_scene(level)
        button_p.set_func(button_p.get("button_1"), exit_game)
        _button_hide()


def _button_2_callback_():
    boot.config.check({"effect": True}, boot.audio.sfx.click)
    if not button_p.move_status:
        boot.global_event.scene.set_current_scene(options)
        button_p.set_func(button_p.get("button_2"), options, exit_game)
        _button_hide()


def _button_3_callback_():
    boot.config.check({"effect": True}, boot.audio.sfx.click)
    if not button_p.move_status:
        boot.global_event.scene.set_current_scene(language_get)
        button_p.set_func(button_p.get("button_3"), exit_game)
        _button_hide()


def _button_4_callback_():
    boot.config.check({"effect": True}, boot.audio.sfx.back)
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

    boot.fps.set_fps(60)

    try:
        while MainMenuState.work:
            boot.global_event.event_pool()
            if boot.global_event.comparison_type(py.QUIT):
                MainMenuState.work = False

            boot.global_event.mouse.mouse_get()
            boot.background()

            draw_menu_buttons()
            boot.global_event.task.get_tasks()

            boot.global_event.mouse.event_button_check(
                standard_curs, click_cursor, boot.audio.sfx.hover
            )
            boot.big_text.draw_text(
                boot.big_text.set_base_text("main_menu"), 0.05 * boot.width, 0.20 * boot.height
            )

            boot.get_fps(coordinate=(0.0022 * boot.width, boot.height))
            boot.fps.tick()
            #surface = py.transform.scale(boot.main_surface, (1920, 1080))
            #boot.auto_resize_surface.blit(surface)
            boot.display.update_display()

    except Exception as e:
        log.exception("Unhandled error in main: %s", e)
        raise

    boot.global_event.scene.close_scene()
    MainMenuState.work = True


if __name__ == "__main__":
    log.info("Successful start...")
    main_menu()
