import sys

import pygame as py
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from Aircraft.module.file_manager.logger import log
from Aircraft.core.bootstrap import create_context
from Aircraft.core import standard_curs, click_cursor
from Aircraft.core.app_state import MainMenuState

from Aircraft.menu.settings_menu import SettingsMenu
from Aircraft.menu.language_menu import LanguageMenu
from Aircraft.menu.level_menu import LevelMenu


def exit_game():
    MainMenuState.work = False


class MainMenu:
    def __init__(self, boot):
        self.boot = boot

        self.button_p = boot.button_p

        def _button_hide():
            self.button_p.moved(
                self.button_p.get("button_1"), -0.22, None, 0.5
            )
            self.button_p.moved(
                self.button_p.get("button_2"), -0.22, None, 0.5
            )
            self.button_p.moved(
                self.button_p.get("button_3"), -0.22, None, 0.5
            )
            self.button_p.moved(
                self.button_p.get("button_4"), -0.22, None, 0.5
            )

        def _button_get():
            self.button_p.moved(
                self.button_p.get("button_1"), 0.032, None, 0.5
            )
            self.button_p.moved(
                self.button_p.get("button_2"), 0.032, None, 0.5
            )
            self.button_p.moved(
                self.button_p.get("button_3"), 0.032, None, 0.5
            )
            self.button_p.moved(
                self.button_p.get("button_4"), 0.032, None, 0.5
            )

        self._button_get = _button_get
        self._button_hide = _button_hide

        def _button_1_callback_():
            boot.config.check({"effect": True}, boot.audio.sfx.click)
            if not self.button_p.move_status:
                boot.global_event.scene.add_scene("Level", LevelMenu)
                boot.global_event.scene.push("Level")
                self.button_p.set_func(self.button_p.get("button_1"), exit_game)
                _button_hide()

        def _button_2_callback_():
            boot.config.check({"effect": True}, boot.audio.sfx.click)
            if not self.button_p.move_status:
                boot.global_event.scene.add_scene("Settings", SettingsMenu)
                boot.global_event.scene.push("Settings")
                self.button_p.set_func(self.button_p.get("button_2"), exit_game)
                _button_hide()

        def _button_3_callback_():
            boot.config.check({"effect": True}, boot.audio.sfx.click)
            if not self.button_p.move_status:
                boot.global_event.scene.add_scene("Language", LanguageMenu)
                boot.global_event.scene.push("Language")
                self.button_p.set_func(self.button_p.get("button_3"), exit_game)
                _button_hide()

        def _button_4_callback_():
            boot.config.check({"effect": True}, boot.audio.sfx.back)
            if not self.button_p.move_status:
                MainMenuState.work = False

        self._buttons = (
            ("button_1", _button_1_callback_, "start"),
            ("button_2", _button_2_callback_, "settings"),
            ("button_3", _button_3_callback_, "language"),
            ("button_4", _button_4_callback_, "exit"),
        )

    def draw_menu_buttons(self):
        for button, callback, text_key in self._buttons:
            self.button_p.animation(self.button_p.get(button))
            self.button_p.callback(button, callback)
            self.button_p.get_text(button, self.boot.standard_text.set_base_text(text_key))

    def run(self):
        self._button_get()

        self.boot.fps.set_fps(60)

        while MainMenuState.work:
            self.boot.global_event.event_pool()
            if self.boot.global_event.comparison_type(py.QUIT):
                MainMenuState.work = False

            self.boot.global_event.mouse.mouse_get()
            self.boot.background()

            self.draw_menu_buttons()
            self.boot.global_event.task.get_tasks()

            self.boot.global_event.mouse.event_button_check(
                standard_curs, click_cursor, self.boot.audio.sfx.hover
            )
            self.boot.big_text.draw_text(
                self.boot.big_text.set_base_text("main_menu"),
                0.05 * self.boot.width, 0.20 * self.boot.height
            )

            self.boot.get_fps(coordinate=(0.0022 * self.boot.width, self.boot.height))
            self.boot.fps.tick()
            # surface = py.transform.scale(boot.main_surface, (1920, 1080))
            # boot.auto_resize_surface.blit(surface)
            self.boot.display.update_display()
        else:
            self.boot.background()
            MainMenuState.work = True


if __name__ == "__main__":
    log.info("Successful start...")
    boot = create_context()
    boot.global_event.scene.add_boot(boot)
    boot.global_event.scene.add_scene("MainMenu", MainMenu)
    boot.global_event.scene.push("MainMenu")
    boot.global_event.scene.get_current_scene()