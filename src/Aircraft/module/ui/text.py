import pygame as py

from Aircraft.module.ui.render import DrawText, DrawTextExp


class SysFont:
    def __init__(self, name, size, italic:bool=False, bold:bool=False):
        self.name = name
        self.size = size
        self.italic = italic
        self.bold = bold
        self.font = None
        self._update()

    def _update(self):
        self.font = py.font.SysFont(
            self.name, self.size, self.bold, self.italic
        )

    def render_font(self)  -> py.font.Font:
        return self.font


class Font:
    def __init__(self, font: py.font.Font):
        self.name = None
        self.size = 0
        self.bold = False
        self.italic = False
        self.font = font
        self.set_py_font(font)

    def render_font(self)  -> py.font.Font:
        return self.font

    def set_font(self, font: Font):
        self.font = font
        self.name = font.name
        self.size = font.size
        self.bold = font.bold
        self.italic = font.italic

    def set_py_font(self, font: py.font.Font):
        self.font = font
        self.name = font.name
        self.size = font.size
        self.bold = font.bold
        self.italic = font.italic


class TriggerText:
    def __init__(self, lang, config = None):
        self.config = config
        self.lang = lang

    def set_change_text(self, inspection, change_x, change_y):
        matched = self.config.check(inspection)
        return self.lang.get_language().get(change_x if matched else change_y, change_x if matched else change_y)


class StandardText:
    def __init__(self, lang):
        self.lang = lang

    def set_base_text(self, base_key):
        return self.lang.get_language().get(base_key, base_key)


class Text(StandardText, TriggerText):
    def __init__(self,
        font_name: "Font",
        lang,
        surface: py.surface.Surface,
        config,
        color: tuple = (0, 0, 0)):
        self.font = font_name
        self.lang = lang
        self.surface = surface
        self.config = config
        self.color = color
        self._drawer = DrawText(surface)

    def draw_text(self, text, x, y, color: tuple = (0, 0, 0), rect:str = "topleft"):
        self._drawer.draw_text(text, x, y, self.font, color, rect)

    def set_settings_text(self, obj: "Text"):
        self.font = obj.font
        self.lang = obj.lang
        self.surface = obj.surface
        self.config = obj.config
        self.color = obj.color

    def copy_text(self):
        return Text(self.font, self.lang, self.surface, self.config, self.color)

    def set_font(self, font):
        self.font = font