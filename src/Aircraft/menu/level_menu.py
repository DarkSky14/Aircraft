import sys

import pygame as py
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from Aircraft.core.app_state import LevelState
from Aircraft.menu.game import Game
from Aircraft.core.bootstrap import create_context
from Aircraft.core import standard_curs, click_cursor
from Aircraft.module.ui.button import ButtonMenu


def exit_level():
    LevelState.work = False


class LevelMenu(ButtonMenu):
    def __init__(self, boot):
        self.boot = boot

        self.button_p = self.boot.button_p

        self.boot.global_event.scene.add_scene("Game", Game)

        def button_exit():
            self.boot.config.check({"effect": True}, self.boot.audio.sfx.back)
            if not self.button_p.move_status:
                self.button_p.set_func(self.button_p.get("button_4"), exit_level)
                self._button_hide()

        self._buttons = (
            ("button_1", self.get_context("one"), "level_1"),
            ("button_2", self.get_context("two"), "level_2"),
            ("button_3", self.get_context("three"), "level_3"),
            ("button_4", button_exit, "back"),
        )

    def get_context(self, key: str):
        def dt():
            t1 = self.boot.global_event.scene.get("Game").LEVELS.get(key)
            self.boot.config.check({"effect": True}, self.boot.audio.sfx.click)
            if (self.boot.config.get_value("level", 0) >= (t1[3].get("level") - 1)
                    and not self.button_p.move_status):
                self.boot.global_event.scene.get("Game").source(t1[0], t1[1], t1[2], t1[3], t1[4])
                self.boot.global_event.scene.push("Game")
                exit_level()
        return dt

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
            text = self.boot.big_text.set_base_text("level")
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
