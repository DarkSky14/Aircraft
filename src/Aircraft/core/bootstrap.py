from dataclasses import dataclass
from typing import Callable

import pygame as py

from Aircraft import __version__
from Aircraft.core.constants import Color, PathAsset
from Aircraft.module.file_manager.config import resolve_asset, LIBRARY_ROOT
from Aircraft.module.surface import (AdjustmentSurface, AdjustmentSubSurface,
    ScrollingBG, Display)
from Aircraft.module.ui.text import Text, Font, DrawText
from Aircraft.module.ui.button import ButtonCollector
from Aircraft.module.event import EventManager, FrameClock
from Aircraft.module.file_manager.json_handler import JsonWorker
from Aircraft.module.file_manager.logger import log
from Aircraft.module.language import LanguageCreated, LanguageSetter
from Aircraft.module.music import Music, Sound, NullMusic, NullSound, SoundEffects
from Aircraft.module.file_manager.loader import ImageLoader, FontLoader


class Audio:
    def __init__(self, config):
        try:
            py.mixer.init()
        except py.error:
            self.sfx = NullSound("")
            self.music = NullMusic(config, PathAsset.sound.sound_menu, 0.1)
            log.warning("Audio disabled.")
        finally:
            self.sfx = SoundEffects(
                config,
                Sound(PathAsset.sound.click_open),
                Sound(PathAsset.sound.click_exit),
                Sound(PathAsset.sound.click_aim),
            )
            self.music = Music(config, PathAsset.sound.sound_menu, 0.1)


class Fonts:
    def __init__(self, height):
        self.big_font = Font(
            FontLoader(PathAsset.font.roboto, round(0.0473 * height)).render_font())
        self.vers_font = Font((None, round(0.0263 * height)))
        self.base_font = Font(
            FontLoader(PathAsset.font.roboto, round(0.0276 * height)).render_font())
        self.game_font = Font(
            FontLoader(PathAsset.font.noto_sans, round(0.0324 * height)).render_font())


class Settings:
    DEFAULTS = {
        "level": 0, "effect": True, "music": True,
        "language": "EN",
        "animation": True, "monitor resolution": [0, 0]
    }

    def __init__(self):
        self.config = JsonWorker(
            "config", LIBRARY_ROOT.user_path,
            dict(self.DEFAULTS), "config.json"
        )
        self.config.reader()


class Hud:
    def __init__(self, surface, clock: FrameClock, fps_font, ver_font, version: str):
        self._clock = clock
        self._fps_text = DrawText(surface)
        self._ver_text = DrawText(surface)
        self._fps_font, self._ver_font, self._version = fps_font, ver_font, version

    def draw_fps(self, pos=(0, 0), color=(200, 200, 200), anchor="bottomleft"):
        self._fps_text.draw_text(
            int(self._clock.get_fps()),
            *pos,
            self._fps_font, color, anchor
        )

    def draw_version(self, pos, color=(0, 0, 0)):
        self._ver_text.draw_text(self._version, *pos, self._ver_font, color, "bottomright")


@dataclass
class AppContext:
    main_surface: py.surface.Surface
    screen: tuple[int, int]
    conf_width: float
    conf_height: float
    height: int
    width: int
    config: JsonWorker
    global_event: EventManager
    standard_text: Text
    big_text: Text
    button_p: ButtonCollector
    fon_background: ScrollingBG
    audio: Audio
    display: Display
    fps: FrameClock
    background: Callable[[], None]
    version_game: Callable[[], None]
    get_fps: Callable[[], None]
    english: LanguageCreated
    ukrainian: LanguageCreated
    russian: LanguageCreated
    font_lib: Fonts
    auto_resize_surface: py.surface.Surface
    bg: py.surface.Surface
    bgX: int
    bgX2: int
    active_language: LanguageSetter


def create_context() -> AppContext:
    #os.environ["SDL_RENDER_DRIVER"] = "opengl"
    py.init()

    icon = ImageLoader("assets/Aircraft.ico", (32, 32)).show()

    py.display.set_caption("Aircraft", "Aircraft")
    py.display.set_icon(icon)
    del icon

    fps = FrameClock()

    config = Settings().config
    audio = Audio(config)
    audio.music.music_all(PathAsset.sound.sound_menu)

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

    display = Display(main_surface, conf_width, conf_height)

    log.debug({"Main surface size": screen})

    log.info("Start load background image...")
    bg = py.transform.scale(
        py.image.load(resolve_asset("assets/pictures/background.png")).convert(), main_surface.get_size()
    )
    log.info("Background image successfully loaded.")
    bg_x = 0
    bg_x2 = bg.get_width()
    bg_speed = 0.0005 * width

    global_event = EventManager(200, conf_width, conf_height)

    english = LanguageCreated("EN", resolve_asset("assets/language"), "english.json")

    ukrainian = LanguageCreated("UA", resolve_asset("assets/language"), "ukrainian.json")

    russian = LanguageCreated("RU", resolve_asset("assets/language"), "russian.json")

    active_language = LanguageSetter(config)
    active_language.search_and_set_language(english, ukrainian, russian)
    log.info("LANGUAGE LOADED...")

    log.info("Load font...")

    font_lib = Fonts(height)

    log.info("Font (4) successfully loaded.")

    text = Text(font_lib.vers_font, active_language, main_surface, config, (0, 0, 0))
    big_text = text.copy_text()
    big_text.set_font(font_lib.big_font)

    standard_text = text.copy_text()
    standard_text.set_font(font_lib.base_font)

    button_p = ButtonCollector(
        global_event, main_surface,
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

    fon_background = ScrollingBG(bg, bg_speed)

    def background():
        fon_background.update()
        fon_background.draw(main_surface)

    vers = DrawText(main_surface)

    def version_game():
        vers.draw_text(
            __version__,
            width - 0.12*width,
            height*0.889,
            font_lib.vers_font,
            Color.BLACK,
            "bottomright"
        )

    tx_fps = DrawText(main_surface)
    def get_fps(
            font_text: Font = font_lib.game_font,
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
        height=height, width=width, bgX2=bg_x2,
        config=config, global_event=global_event,
        standard_text=standard_text, big_text=big_text,
        button_p=button_p, fon_background=fon_background,
        fps=fps, background=background, display=display,
        version_game=version_game, audio=audio,
        get_fps=get_fps, english=english, bg=bg, bgX=bg_x,
        ukrainian=ukrainian, font_lib = font_lib,
        russian=russian, active_language=active_language,
        auto_resize_surface=auto_resize_surface,
    )


def click_cursor():
    py.mouse.set_cursor(11)

def standard_curs():
    py.mouse.set_cursor(0)

def invisible_cursor():
    py.mouse.set_visible(False)

def visible_cursor():
    py.mouse.set_visible(True)


boot = create_context()