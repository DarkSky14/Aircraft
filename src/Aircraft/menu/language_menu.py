import sys

import pygame as py
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from Aircraft.core.app_state import LanguageState

from Aircraft.core.bootstrap import create_context
from Aircraft.core import standard_curs, click_cursor
from Aircraft.module.ui.button import ButtonMenu


def exit_language():
    LanguageState.work = False

#surf_m = SubSurface(500, 400)
#s = surf_m.surface(boot.d, 0, 200)

class LanguageMenu(ButtonMenu):
    def __init__(self, boot):
        self.boot = boot

        self.button_p = self.boot.button_p

        def _button_back():
            self.boot.config.check({"effect": True}, self.boot.audio.sfx.back)
            if not self.button_p.move_status:
                self.button_p.set_func(self.button_p.get("button_4"), exit_language)
                self._button_hide()

        self._buttons = (
            ("button_1", self._make_set_language("EN", self.boot.english), "English"),
            ("button_2", self._make_set_language("UA", self.boot.ukrainian), "Українська"),
            ("button_3", self._make_set_language("RU", self.boot.russian), "Русский"),
            ("button_4", _button_back, "back"),
        )

    def draw_menu_buttons(self):
        for button, callback, text_key in self._buttons:
            self.button_p.animation(self.button_p.get(button))
            self.button_p.callback(button, callback)
            self.button_p.get_text(button, self.boot.standard_text.set_base_text(text_key))

    def _make_set_language(self, code: str, pack):
        def dt():
            self.boot.config.check({"effect": True}, self.boot.audio.sfx.click)
            if not self.boot.config.check({"language": code}):
                self.boot.config.writer({"language": code})
                self.boot.active_language.set_language(pack.language)
        return dt

    def run(self):
        self._button_get()

        self.boot.fps.set_fps(60)
        # boot.global_event.mouse.set_config(0,200)
        sf = 0

        while LanguageState.work:
            scroll_y = 0
            for event in self.boot.global_event.event_pool():
                if event.type == py.QUIT:
                    py.quit()
                    sys.exit()

                if event.type == py.KEYDOWN and event.key == py.K_ESCAPE:
                    self.boot.config.check({"effect": True}, self.boot.audio.sfx.back)
                    if not self.button_p.move_status:
                        self.button_p.set_func(self.button_p.get("button_4"), exit_language)
                        self._button_hide()

                elif event.type == py.MOUSEWHEEL:
                    scroll_y += event.y * 50
                    if -0 <= (sf+scroll_y) <= 200:
                        sf += scroll_y
                    else:
                        scroll_y = 0

                    #button_p.add_coord(height=scroll_y)
                    #button_p.add_coord(height=scroll_y)
                    #button_p.add_coord(height=scroll_y)
                    #button_p.add_coord(height=scroll_y)

            self.boot.global_event.mouse.mouse_get()
            self.boot.background()
            #s.fill((255, 255, 255))

            self.draw_menu_buttons()
            self.boot.global_event.task.get_tasks()

            self.boot.global_event.mouse.event_button_check(
                standard_curs, click_cursor, self.boot.audio.sfx.hover
            )
            text = self.boot.big_text.set_base_text("language")
            self.boot.big_text.draw_text(text, 0.05 * self.boot.width, 0.20 * self.boot.height)

            self.boot.get_fps(coordinate=(0.0022*self.boot.width, self.boot.height))
            self.boot.fps.tick()
            self.boot.display.update_display()

        # boot.global_event.mouse.set_config(0, -100)
        LanguageState.work = True


if __name__ == "__main__":
    boot = create_context()
    boot.fps.set_fps(60)
    boot.global_event.scene.add_boot(boot)
    boot.global_event.scene.add_scene("Language", LanguageMenu)
    boot.global_event.scene.push("Language")
    boot.global_event.scene.get_current_scene()
