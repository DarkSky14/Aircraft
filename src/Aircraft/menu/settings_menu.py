import sys

import pygame as py
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from Aircraft.core.app_state import SettingsState
from Aircraft.module.ui.button import CanvasButton, ButtonCollector
from Aircraft.module.ui.render import Line

from Aircraft.module.file_manager.logger import log
from Aircraft.module.file_manager.loader import ImageLoader
from Aircraft.core.bootstrap import boot, visible_cursor, standard_curs, click_cursor
from Aircraft.core.constants import PathAsset
from Aircraft.main import Main

_fon = ImageLoader("assets/pictures/fon_.png", boot.screen).show()


def quit_options():
    SettingsState.work = False

def sound():
    boot.audio.music.music_all(PathAsset.sound.sound_menu)


class CoordinateOptions:
    def __init__(self, x, y):
        self.x_coord = x
        self.y_coord = y

    def get_x(self):
        return self.x_coord

    def get_y(self):
        return self.y_coord

    def set_x(self, x):
        self.x_coord = x

    def set_y(self, y):
        self.y_coord = y

canvas_conf = CoordinateOptions(0.1, 0.1) #0.390, 0.336

x_size = 0.8
y_size = 0.8

_surfM_ = CanvasButton(boot.global_event, boot.main_surface, (boot.width, boot.height))
_surfM_.set_object(
    canvas_conf.get_x() * boot.width,
    canvas_conf.get_y() * boot.height,
    (x_size, y_size)
)

lines = Line(boot.main_surface)

button_p = ButtonCollector(
    boot.global_event, boot.main_surface,
    boot.standard_text.copy_text(), (boot.width,boot.height)
)


button_p.set_object(
    "button_1",
    _surfM_.x + (0.0168 * boot.width),
    _surfM_.y + (0.112 * boot.height),
    (0.22, 0.041)
)

button_p.set_object(
    "button_2",
    button_p.get("button_1").x,
    (button_p.get("button_1").y + button_p.get("button_1").size_y + (0.0132 * boot.height)),
    (0.22, 0.041),
)

button_p.set_object(
    "button_3",
    button_p.get("button_2").x,
    (button_p.get("button_2").y + button_p.get("button_2").size_y + (0.0132 * boot.height)),
    (0.22, 0.041),
)

button_p.set_object(
    "button_4",
    button_p.get("button_3").x,
    (button_p.get("button_3").y + button_p.get("button_3").size_y + (0.033 * boot.height)),
    (0.22, 0.041),
)

def _button1_callback():
    if boot.config.check({"effect": True}):
        boot.audio.sfx.click()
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

def options():
    _fon.set_alpha(20)
    anim_time_fon = 0

    def animation_fon(step: int):
        if step < 180:
            if boot.config.check({"animation": True}):
                step += 20
                boot.main_surface.blit(
                    _fon, (0 + boot.conf_width, 0 + boot.conf_height)
                )
                return step

            else:
                _fon.set_alpha(180)
                boot.main_surface.blit(
                    _fon, (0 + boot.conf_width, 0 + boot.conf_height)
                )
                return 180
        return step

    sound()
    visible_cursor()

    try:
        while SettingsState.work:
            anim_time_fon = animation_fon(anim_time_fon)
            for event in boot.global_event.event_pool():
                if event.type == py.QUIT:
                    py.quit()
                    sys.exit()

                if event.type == py.KEYDOWN:
                    if event.key == py.K_ESCAPE:
                        SettingsState.work = False

            boot.global_event.mouse.mouse_get()
            _surfM_.callback(quit_options)

            button_p.callback("button_1", _button1_callback)
            text = boot.standard_text.set_base_text("effect")
            check = boot.standard_text.set_change_text({"effect": True}, "on", "off")
            button_p.get_text("button_1", "{} {}".format(text, check))

            button_p.callback("button_2", _button2_callback)
            text = boot.standard_text.set_base_text("music")
            check = boot.standard_text.set_change_text({"music": True}, "on", "off")
            button_p.get_text("button_2", "{} {}".format(text, check))

            button_p.callback("button_3", _button3_callback)
            text = boot.standard_text.set_base_text("animation")
            check = boot.standard_text.set_change_text({"animation": True}, "on", "off")
            button_p.get_text("button_3", "{} {}".format(text, check))

            button_p.callback("button_4", _button4_callback)
            button_p.get_text("button_4", boot.standard_text.set_base_text("exit"))

            boot.global_event.mouse.event_button_check(
                standard_curs, click_cursor, boot.audio.sfx.hover
            )
            text = boot.standard_text.set_base_text("settings")
            boot.big_text.draw_text(
                text, (0.5 * boot.width), (0.12 * boot.height), rect="centerx"
            )

            lines.draw_object(
                (0, 0, 0),
                ((0.11 * boot.width), 0.2 * boot.height),
                ((0.89 * boot.width), 0.2 * boot.height),
                round(0.001 * boot.width)
            )

            lines.draw_object(
                (0, 0, 0),
                ((0.11 * boot.width), 0.85 * boot.height),
                ((0.89 * boot.width), 0.85 * boot.height),
                round(0.001 * boot.width)
            )

            boot.get_fps(coordinate=((0.12 * boot.width), (0.895 * boot.height)))
            boot.version_game()
            boot.fps.tick()
            boot.display.update_display()
    except Exception as e:
        log.exception("Unhandled error in settings: %s", e)
        raise

    else:
        boot.global_event.scene.close_scene()
        SettingsState.work = True
        if not SettingsState.runner:
            SettingsState.runner = True
            return False
        return True


if __name__ == "__main__":
    boot.set_fps(60)
    options()
