from dataclasses import dataclass
from typing import Any

import os
import pygame as py

from Aircraft import __version__
from Aircraft.core.constants import Color, PathAsset
from Aircraft.module import resolve_asset
from Aircraft.module.surface import AdjustmentSurface, AdjustmentSubSurface, ScrollingBG
from Aircraft.module.ui.text import Text, Font, DrawText
from Aircraft.module.ui.button import ButtonCollector
from Aircraft.module.event import EventManager, FrameClock
from Aircraft.module.file_manager.json_handler import JsonWorker
from Aircraft.module.file_manager.logger import log
from Aircraft.module.language import LanguageCreated, LanguageSetter
from Aircraft.module.music import Music, Sound
from Aircraft.module.file_manager.loader import ImageLoader, FontLoader


#class Display:

#class Audio:

#class Fonts:

#class Settings:

@dataclass
class AppContext:
    main_surface: py.surface.Surface
    screen: tuple[int, int]
    conf_width: float
    conf_height: float
    height: int
    width: int
    config: JsonWorker
    GLOBAL_EVENT: EventManager
    standard_text: Text
    big_text: Text
    button_p: ButtonCollector
    fon_background: ScrollingBG
    music: Music
    clicks_used: Sound
    return_exit_used: Sound
    scroll_used: Sound
    set_fps: Any
    background: None
    version_game: None
    sound_scroll: None
    click_cursor: None
    standard_curs: None
    visible_cursor: None
    invisible_cursor: None
    tick_fps: None
    clicks: None
    return_exit: None
    get_fps: None
    update_display: None
    effect_game: str
    sound_game: str
    ENGLISH: dict
    UKRAINIAN: dict
    RUSSIAN: dict
    GAME_TEXT: None
    sound_menu: str
    auto_resize_surface: None
    bg: None
    bgX: int
    bgX2: int
    BASE_FONT: None
    active_language: None


class App:
    main_screen: Any
    screen: tuple[int, int]


def boot() -> AppContext:
    #os.environ["SDL_RENDER_DRIVER"] = "opengl"
    py.init()
    # Setup pygame/window -----------------------------
    icon = ImageLoader("assets/Aircraft.ico", (32, 32)).show()

    py.display.set_caption("Aircraft", "Aircraft")
    py.display.set_icon(icon)
    del icon

    def click_cursor():
        py.mouse.set_cursor(11)

    def standard_curs():
        py.mouse.set_cursor(0)

    def invisible_cursor():
        py.mouse.set_visible(False)

    def visible_cursor():
        py.mouse.set_visible(True)

    fps = FrameClock()

    def set_fps(tick=None):
        fps.set_fps(tick)

    def tick_fps():
        fps.tick()

    log.info("Load sounds...")
    clicks_used = Sound(PathAsset.sound.click_open)

    def clicks():
        clicks_used.create_channel()

    return_exit_used = Sound(PathAsset.sound.click_exit)

    def return_exit():
        return_exit_used.create_channel()

    scroll_used = Sound(PathAsset.sound.click_aim)

    def scroll():
        scroll_used.create_channel(volume=0.05)

    log.info("Sounds (3) successfully loaded.")

    config = JsonWorker(
        "config",
        resolve_asset("assets/data"),
        {
            "level": 0,
            "effect": "True",
            "music": "True",
            "language": "EN",
            "animation": "True",
            "monitor resolution": [0,0]
        },
        "config.json",
    )
    config.reader()


    size = config.get_value("monitor resolution", [0,0])
    auto_resize_surface = AdjustmentSurface(int(size[0]), int(size[1])).surface()

    sub_surface = AdjustmentSubSurface(16,9) #1373, 761 | 1920, 1080
    main_surface = sub_surface.surface(auto_resize_surface)

    auto_resize_surface.fill((0, 0, 0))
    main_surface.fill((255, 255, 255))

    screen = sub_surface.screen
    conf_width = sub_surface.get_conf_width()
    conf_height = sub_surface.get_conf_height()
    height = main_surface.get_height()
    width = main_surface.get_width()

    log.debug({"Main surface size": screen})

    log.info("Start load background image...")
    bg = py.transform.scale(
        py.image.load(resolve_asset("assets/pictures/background.png")).convert(), main_surface.get_size()
    )
    log.info("Background image successfully loaded.")
    bgX = 0
    bgX2 = bg.get_width()
    bg_speed = 0.0005 * width

    GLOBAL_EVENT = EventManager(200, conf_width, conf_height)

    ENGLISH = LanguageCreated("EN", resolve_asset("assets/language"), "english.json")

    UKRAINIAN = LanguageCreated("UA", resolve_asset("assets/language"), "ukrainian.json")

    RUSSIAN = LanguageCreated("RU", resolve_asset("assets/language"), "russian.json")

    active_language = LanguageSetter(config)
    active_language.search_and_set_language(ENGLISH, UKRAINIAN, RUSSIAN)
    log.info("LANGUAGE LOADED...")

    log.info("Load font...")

    BIG_TEXT = Font(
        FontLoader(PathAsset.font.roboto, round(0.0473 * height)).render_font())
    VERS_GAME = Font((None, round(0.0263 * height)))
    BASE_FONT = Font(
        FontLoader(PathAsset.font.roboto, round(0.0276 * height)).render_font())
    GAME_TEXT = Font(
        FontLoader(PathAsset.font.noto_sans, round(0.0324 * height)).render_font())

    log.info("Font (4) successfully loaded.")

    text = Text(VERS_GAME, active_language, main_surface, config, (0, 0, 0))
    big_text = text.copy_text()
    big_text.set_font(BIG_TEXT)

    standard_text = text.copy_text()
    standard_text.set_font(BASE_FONT)

    button_p = ButtonCollector(
        GLOBAL_EVENT, main_surface,
        standard_text.copy_text(), (width, height)
    )

    button_p.set_object(
        "button_1",
        (-0.22 * width),
        (0.289 * height),
        (0.22, 0.041)
    )

    button_p.set_object(
        "button_2",
        (-0.22 * width),
        (button_p.get("button_1").y + button_p.get("button_1").size_y + (0.0132 * height)),
        (0.22, 0.041),
    )

    button_p.set_object(
        "button_3",
        (-0.22 * width),
        (button_p.get("button_2").y + button_p.get("button_2").size_y + (0.0132 * height)),
        (0.22, 0.041),
    )

    button_p.set_object(
        "button_4",
        (-0.22 * width),
        (button_p.get("button_3").y + button_p.get("button_3").size_y + (0.033 * height)),
        (0.22, 0.041),
    )

    def sound_scroll():
        if config.check({"effect": "True"}):
            scroll()

    fon_background = ScrollingBG(bg, bg_speed)

    def update_display():
        py.display.update(conf_width, conf_height, width, height)

    music = Music(config, PathAsset.sound.sound_menu, 0.1)
    music.music_all(PathAsset.sound.sound_menu)

    def background():
        fon_background.update()
        fon_background.draw(main_surface)

    vers = DrawText(main_surface)

    def version_game():
        vers.draw_text(
            __version__,
            width - 0.12*width,
            height*0.889,
            VERS_GAME,
            Color.BLACK,
            "bottomright"
        )

    tx_fps = DrawText(main_surface)
    def get_fps(
            font_text: Font = GAME_TEXT,
            color: tuple = (200, 200, 200),
            coordinate: tuple = (0, 0),
            rect = "bottomleft"
    ):
        tx_fps.draw_text(
            int(fps.get_fps()), coordinate[0], coordinate[1], font_text, color, rect
        )

    return AppContext(
        main_surface=main_surface, screen=screen,
        conf_width=conf_width, conf_height=conf_height,
        height=height, width=width,
        config=config, GLOBAL_EVENT=GLOBAL_EVENT,
        standard_text=standard_text, big_text=big_text,
        button_p=button_p, fon_background=fon_background,
        music=music, clicks_used=clicks_used,
        return_exit_used=return_exit_used, scroll_used=scroll_used,
        set_fps=set_fps, background=background,
        version_game=version_game, sound_scroll=sound_scroll,
        click_cursor=click_cursor, standard_curs=standard_curs,
        visible_cursor=visible_cursor, invisible_cursor=invisible_cursor,
        tick_fps=tick_fps, clicks=clicks, return_exit=return_exit,
        get_fps=get_fps, update_display=update_display,
        effect_game=PathAsset.sound.effect_game,
        sound_game=PathAsset.sound.sound_game, ENGLISH=ENGLISH, UKRAINIAN=UKRAINIAN,
        RUSSIAN=RUSSIAN, GAME_TEXT=GAME_TEXT, sound_menu=PathAsset.sound.sound_menu,
        auto_resize_surface=auto_resize_surface, bg=bg, bgX=bgX, bgX2=bgX2,
        BASE_FONT=BASE_FONT, active_language=active_language,
    )

boot = boot()