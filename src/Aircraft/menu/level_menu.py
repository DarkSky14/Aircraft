import sys
from tkinter import Menu

import pygame as py
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from Aircraft.core.app_state import LevelState
from Aircraft.menu.game import Game
from Aircraft.core.bootstrap import create_context
from Aircraft.core import standard_curs, click_cursor


def exit_level():
    LevelState.work = False


class LevelMenu:
    def __init__(self, boot):
        self.boot = boot

        button_p = boot.button_p
        self.button_p = button_p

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

        self._button_get = _button_get
        self._button_hide = _button_hide

        self.boot.global_event.scene.add_scene("Game", Game)

        def _button_1_callback_():
            boot.config.check({"effect": True}, boot.audio.sfx.click)
            if boot.config.get_value("level", 0) >= 0 and not button_p.move_status:
                boot.global_event.scene.get("Game").source(1, 3, 30, {"level": 1}, 3500)
                boot.global_event.scene.push("Game")
                exit_level()

        def _button_2_callback_():
            boot.config.check({"effect": True}, boot.audio.sfx.click)
            if boot.config.get_value("level", 0) >= 1 and not button_p.move_status:
                boot.global_event.scene.get("Game").source(2, 5, 300, {"level": 2}, 3000)
                boot.global_event.scene.push("Game")
                exit_level()

        def _button_3_callback_():
            boot.config.check({"effect": True}, boot.audio.sfx.click)
            if boot.config.get_value("level", 0) >= 2 and not button_p.move_status:
                boot.global_event.scene.get("Game").source(3, 7, 1500, {"level": 3}, 2000)
                boot.global_event.scene.push("Game")
                exit_level()

        def _button_4_callback_():
            boot.config.check({"effect": True}, boot.audio.sfx.back)
            if not button_p.move_status:
                button_p.set_func(button_p.get("button_4"), exit_level)
                _button_hide()

        self._buttons = (
            ("button_1", _button_1_callback_, "level_1"),
            ("button_2", _button_2_callback_, "level_2"),
            ("button_3", _button_3_callback_, "level_3"),
            ("button_4", _button_4_callback_, "back"),
        )

    def draw_menu_buttons(self):
        for button, callback, text_key in self._buttons:
            self.button_p.animation(self.button_p.get(button))
            self.button_p.callback(button, callback)
            self.button_p.get_text(button, self.boot.standard_text.set_base_text(text_key))

    def run(self):
        self._button_get()

        self.boot.fps.set_fps(60)

        while LevelState.work:
            for event in self.boot.global_event.event_pool():
                if event.type == py.QUIT:
                    py.quit()
                    sys.exit()

                if event.type == py.KEYDOWN and event.key == py.K_ESCAPE:
                    self.boot.config.check({"effect": True}, self.boot.audio.sfx.back)
                    if not self.button_p.move_status:
                        self.button_p.set_func(self.button_p.get("button_4"), exit_level)
                        self._button_hide()

            self.boot.global_event.mouse.mouse_get()
            self.boot.background()

            self.draw_menu_buttons()
            self.boot.global_event.task.get_tasks()

            self.boot.global_event.mouse.event_button_check(
                standard_curs, click_cursor, self.boot.audio.sfx.hover
            )
            text = self.boot.standard_text.set_base_text("level")
            self.boot.big_text.draw_text(
                text, 0.05 * self.boot.width, 0.20 * self.boot.height
            )

            self.boot.get_fps(coordinate=(0.0022 * self.boot.width, self.boot.height))
            self.boot.fps.tick()
            self.boot.display.update_display()

        LevelState.work = True


if __name__ == "__main__":
    boot = create_context()
    boot.fps.set_fps(60)
    boot.global_event.scene.add_boot(boot)
    boot.global_event.scene.add_scene("Level", LevelMenu)
    boot.global_event.scene.push("Level")
    boot.global_event.scene.get_current_scene()
