import sys

import pygame as py
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from Aircraft.core.app_state import LanguageState

from Aircraft.core.bootstrap import create_context
from Aircraft.core import standard_curs, click_cursor


def exit_language():
    LanguageState.work = False

#surf_m = SubSurface(500, 400)
#s = surf_m.surface(boot.d, 0, 200)

class LanguageMenu:
    def __init__(self, boot):
        self.boot = boot

        button_p = boot.button_p
        self.button_p = button_p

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

        self._button_hide = _button_hide
        self._button_get = _button_get

        def _button1_callback_():
            boot.config.check({"effect": True}, boot.audio.sfx.click)
            if not boot.config.check({"language": "EN"}):
                boot.config.writer({"language": "EN"})
                boot.active_language.set_language(boot.english.language)

        def _button2_callback_():
            boot.config.check({"effect": True}, boot.audio.sfx.click)
            if not boot.config.check({"language": "UA"}):
                boot.config.writer({"language": "UA"})
                boot.active_language.set_language(boot.ukrainian.language)

        def _button3_callback_():
            boot.config.check({"effect": True}, boot.audio.sfx.click)
            if not boot.config.check({"language": "RU"}):
                boot.config.writer({"language": "RU"})
                boot.active_language.set_language(boot.russian.language)

        def _button_4_callback_():
            boot.config.check({"effect": True}, boot.audio.sfx.back)
            if not button_p.move_status:
                button_p.set_func(button_p.get("button_4"), exit_language)
                _button_hide()

        self._buttons = (
            ("button_1", _button1_callback_, "English"),
            ("button_2", _button2_callback_, "Українська"),
            ("button_3", _button3_callback_, "Русский"),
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
