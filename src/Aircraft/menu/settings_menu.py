import sys

import pygame as py
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from Aircraft.core.app_state import SettingsState
from Aircraft.module.ui.button import CanvasButton, ButtonCollector
from Aircraft.module.ui.render import Line

from Aircraft.module.file_manager.loader import ImageLoaderConverter
from Aircraft.core.bootstrap import create_context
from Aircraft.core import visible_cursor, standard_curs, click_cursor
from Aircraft.core.constants import PathAsset


def quit_options():
    SettingsState.work = False


class CoordinateOptions:
    def __init__(self, x, y):
        self.x_coord = x
        self.y_coord = y

    def set_x(self, x):
        self.x_coord = x

    def set_y(self, y):
        self.y_coord = y


class SettingsMenu:
    def __init__(self, boot):
        self.boot = boot

        self._fon = ImageLoaderConverter("assets/pictures/fon_.png", boot.screen).show()

        canvas_conf = CoordinateOptions(0.1, 0.1)  # 0.390, 0.336

        def sound():
            boot.audio.music.music_all(PathAsset.sound.sound_menu)

        self.sound = sound

        x_size = 0.8
        y_size = 0.8

        self._surfM_ = CanvasButton(boot.global_event, boot.main_surface, (boot.width, boot.height))
        self._surfM_.set_object(
            canvas_conf.x_coord * boot.width,
            canvas_conf.y_coord * boot.height,
            (x_size, y_size)
        )

        self.lines = Line(boot.main_surface)

        self.button_p = ButtonCollector(
            boot.global_event, boot.main_surface,
            boot.standard_text.copy_text(),
            (boot.width, boot.height),
            self.boot.config, self.boot.fps
        )

        self.button_p.set_object(
            "button_1",
            self._surfM_.x + (0.0168 * boot.width),
            self._surfM_.y + (0.112 * boot.height),
            (0.22, 0.041)
        )

        self.button_p.set_object(
            "button_2",
            self.button_p.get("button_1").x,
            (self.button_p.get("button_1").y + self.button_p.get("button_1").size_y + (0.0132 * boot.height)),
            (0.22, 0.041),
        )

        self.button_p.set_object(
            "button_3",
            self.button_p.get("button_2").x,
            (self.button_p.get("button_2").y + self.button_p.get("button_2").size_y + (0.0132 * boot.height)),
            (0.22, 0.041),
        )

        self.button_p.set_object(
            "button_4",
            self.button_p.get("button_3").x,
            (self.button_p.get("button_3").y + self.button_p.get("button_3").size_y + (0.033 * boot.height)),
            (0.22, 0.041),
        )

        def _button1_callback():
            boot.config.check({"effect": True}, boot.audio.sfx.click)
            if boot.config.check({"effect": True}):
                boot.config.writer({"effect": False})
            else:
                boot.config.writer({"effect": True})

        def _button2_callback():
            boot.config.check({"effect": True}, boot.audio.sfx.click)
            if boot.config.check({"music": True}):
                boot.config.writer({"music": False})
            else:
                boot.config.writer({"music": True})
            sound()

        def _button3_callback():
            boot.config.check({"effect": True}, boot.audio.sfx.click)
            if boot.config.check({"animation": True}):
                boot.config.writer({"animation": False})
            else:
                boot.config.writer({"animation": True})

        def _button4_callback():
            boot.config.check({"effect": True}, boot.audio.sfx.back)
            SettingsState.work = False
            SettingsState.runner = False

        self.button_1 = _button1_callback
        self.button_2 = _button2_callback
        self.button_3 = _button3_callback
        self.button_4 = _button4_callback

    def toggle(self, key: str):
        self.boot.config.check({"effect": True}, boot.audio.sfx.click)
        if self.boot.config.check({key: True}):
            self.boot.config.writer({key: False})
        else:
            self.boot.config.writer({key: True})

    def _toggle_effect(self, step: int):
        if step < 180:
            if self.boot.config.check({"animation": True}):
                step += 20
                self.boot.main_surface.blit(
                    self._fon, (0 + self.boot.conf_width, 0 + self.boot.conf_height)
                )
                return step

            else:
                self._fon.set_alpha(180)
                self.boot.main_surface.blit(
                    self._fon, (0 + self.boot.conf_width, 0 + self.boot.conf_height)
                )
                return 180
        return step

    def run(self):
        self._fon.set_alpha(20)
        anim_time_fon = 0

        self.sound()
        visible_cursor()

        while SettingsState.work:
            anim_time_fon = self._toggle_effect(anim_time_fon)
            for event in self.boot.global_event.event_pool():
                if event.type == py.QUIT:
                    py.quit()
                    sys.exit()

                if event.type == py.KEYDOWN:
                    if event.key == py.K_ESCAPE:
                        SettingsState.work = False

            self.boot.global_event.mouse.mouse_get()
            self._surfM_.callback(quit_options)

            self.button_p.callback("button_1", self.button_1)
            text = self.boot.standard_text.set_base_text("effect")
            check = self.boot.standard_text.set_change_text({"effect": True}, "on", "off")
            self.button_p.get_text("button_1", "{} {}".format(text, check))

            self.button_p.callback("button_2", self.button_2)
            text = self.boot.standard_text.set_base_text("music")
            check = self.boot.standard_text.set_change_text({"music": True}, "on", "off")
            self.button_p.get_text("button_2", "{} {}".format(text, check))

            self.button_p.callback("button_3", self.button_3)
            text = self.boot.standard_text.set_base_text("animation")
            check = self.boot.standard_text.set_change_text({"animation": True}, "on", "off")
            self.button_p.get_text("button_3", "{} {}".format(text, check))

            self.button_p.callback("button_4", self.button_4)
            self.button_p.get_text("button_4", self.boot.standard_text.set_base_text("back"))

            self.boot.global_event.mouse.event_button_check(
                standard_curs, click_cursor, self.boot.audio.sfx.hover
            )
            text = self.boot.standard_text.set_base_text("settings")
            self.boot.big_text.draw_text(
                text, (0.5 * self.boot.width), (0.12 * self.boot.height), rect="centerx"
            )

            self.lines.draw_object(
                (0, 0, 0),
                ((0.11 * self.boot.width), 0.2 * self.boot.height),
                ((0.89 * self.boot.width), 0.2 * self.boot.height),
                round(0.001 * self.boot.width)
            )

            self.lines.draw_object(
                (0, 0, 0),
                ((0.11 * self.boot.width), 0.85 * self.boot.height),
                ((0.89 * self.boot.width), 0.85 * self.boot.height),
                round(0.001 * self.boot.width)
            )

            self.boot.get_fps(
                coordinate=((0.12 * self.boot.width), (0.895 * self.boot.height))
            )
            self.boot.version_game()
            self.boot.fps.tick()
            self.boot.display.update_display()

        SettingsState.work = True
        if not SettingsState.runner:
            SettingsState.runner = True
            return False
        return True


if __name__ == "__main__":
    boot = create_context()
    boot.fps.set_fps(60)
    boot.global_event.scene.add_boot(boot)
    boot.global_event.scene.add_scene("Settings", SettingsMenu)
    boot.global_event.scene.push("Settings")
    boot.global_event.scene.get_current_scene()
