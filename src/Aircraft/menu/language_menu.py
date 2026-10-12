import sys

import pygame as py
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from Aircraft.core.app_state import LanguageState

from Aircraft.core.bootstrap import boot, standard_curs, click_cursor
from Aircraft.module.file_manager.logger import log


def exit_language():
    LanguageState.work = False

#surf_m = SubSurface(500, 400)
#s = surf_m.surface(boot.d, 0, 200)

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
        button_p.set_func(button_p.get("button_4"),exit_language)
        _button_hide()

_buttons = (
    ("button_1", _button1_callback_, "English"),
    ("button_2", _button2_callback_, "Українська"),
    ("button_3", _button3_callback_, "Русский"),
    ("button_4", _button_4_callback_, "exit"),
)

def draw_menu_buttons():
    for button, callback, text_key in _buttons:
        button_p.animation(button_p.get(button))
        button_p.callback(button, callback)
        button_p.get_text(button, boot.standard_text.set_base_text(text_key))

def language_get():
    _button_get()

    boot.fps.set_fps(60)
    #boot.GLOBAL_EVENT.mouse.set_config(0,200)
    sf = 0

    try:
        while LanguageState.work:
            scroll_y = 0
            for event in boot.global_event.event_pool():
                if event.type == py.QUIT:
                    py.quit()
                    sys.exit()

                if event.type == py.KEYDOWN and event.key == py.K_ESCAPE:
                    boot.config.check({"effect": True}, boot.audio.sfx.back)
                    if not button_p.move_status:
                        button_p.set_func(button_p.get("button_4"), exit_language)
                        _button_hide()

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

            boot.global_event.mouse.mouse_get()
            boot.background()
            #s.fill((255, 255, 255))

            draw_menu_buttons()
            boot.global_event.task.get_tasks()

            boot.global_event.mouse.event_button_check(
                standard_curs, click_cursor, boot.audio.sfx.hover
            )
            text = boot.big_text.set_base_text("language")
            boot.big_text.draw_text(text, 0.05 * boot.width, 0.20 * boot.height)

            boot.get_fps(coordinate=(0.0022*boot.width, boot.height))
            boot.fps.tick()
            boot.display.update_display()
    except Exception as e:
        log.exception("Unhandled error in language: %s", e)
        raise

    #boot.global_event.mouse.set_config(0, -100)
    boot.global_event.scene.close_scene()
    LanguageState.work = True


if __name__ == "__main__":
    boot.set_fps(60)
    language_get()
