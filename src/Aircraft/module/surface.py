import pygame as py
from screeninfo import get_monitors

from Aircraft.module.file_manager.logger import log


class _ClassSurface:
    def __init__(self, width: int = 0, height: int = 0):
        self.width = width
        self.height = height

    @property
    def screen(self) -> tuple[int, int]:
        return self.width, self.height

    def get_width(self) -> int:
        return self.width

    def get_height(self) -> int:
        return self.height


class StandardSurface(_ClassSurface):
    def __init__(self, width: int = 0, height: int = 0):
        _ClassSurface.__init__(self, width, height)

    def surface(self, mode=py.WINDOWMAXIMIZED) -> py.Surface:
        flags = py.DOUBLEBUF | py.HWSURFACE
        supported = py.display.mode_ok(self.screen, flags)

        log.debug("Mode ok: %s", supported)
        log.debug("Display driver: %s", py.display.get_driver())
        log.debug("Video info: %s", str(py.display.Info()))

        if supported:
            return py.display.set_mode(self.screen, flags | mode)
        log.warning("Requested display mode not supported, falling back to defaults")
        return py.display.set_mode(self.screen, mode)


class AdjustmentSurface(_ClassSurface):
    def __init__(self, current_w = 0, current_h = 0):
        _ClassSurface.__init__(self, current_w, current_h)

    def surface(self, mode=py.WINDOWMAXIMIZED) -> py.Surface:
        info = get_monitors()
        py_info = py.display.Info()
        if self.width == 0 or self.height == 0:
            for i in info:
                self.width = i.width
                self.height = i.height

        flags = py.DOUBLEBUF | py.HWSURFACE
        supported = py.display.mode_ok(self.screen, flags)

        log.debug("Mode ok: %s", supported)
        log.debug("Current monitor resolution: %s", info)
        log.debug("Display driver: %s", py.display.get_driver())
        log.debug("Video info: %s", str(py_info))

        if supported:
            return py.display.set_mode(self.screen, flags | mode)
            #py.FULLSCREEN | py.SCALED
        log.warning("Requested display mode not supported, falling back to defaults")
        return py.display.set_mode(self.screen, mode)


class SubSurface(_ClassSurface):
    def __init__(self, width: int = 0, height: int = 0):
        _ClassSurface.__init__(self, width, height)

    def surface(self, sub_surface: py.Surface, left: int, top: int) -> py.Surface:
        return sub_surface.subsurface(py.rect.Rect(left, top, self.width, self.height))


class AdjustmentSubSurface(_ClassSurface):
    def __init__(self, width: int = 1, height: int = 1):
        _ClassSurface.__init__(self, width, height)
        if width <= 0 or height <= 0:
            text_error = f"width/height мають бути додатні, отримано ({width}, {height})"
            log.critical(text_error)
            raise ValueError(text_error)

        self.proponent = 1
        self._conf_width = 0
        self._conf_height = 0

    def surface(self, window: py.surface.Surface) -> py.Surface:
        proponent_width = window.get_width() / self.width
        proponent_height = window.get_height() / self.height

        if proponent_width > proponent_height:
            self.proponent = proponent_height
            self.width = self.width * proponent_height
            self.height = window.get_height()
            self._conf_width = (window.get_width() - self.width) * 0.5

        elif proponent_width < proponent_height:
            self.proponent = proponent_width
            self.width = window.get_width()
            self.height = self.height * proponent_width
            self._conf_height = (window.get_height() - self.height) * 0.5

        else:
            self.proponent = proponent_width
            self.width = window.get_width()
            self.height = window.get_height()

        log.debug("Proponent: %s", self.proponent)
        log.debug("Size width: %s", self.width)
        log.debug("Size height: %s", self.height)
        log.debug("Conf width: %s", self._conf_width)
        log.debug("Conf height: %s", self._conf_height)

        return window.subsurface(
            py.rect.Rect(self._conf_width, self._conf_height, self.width, self.height)
        )

    def get_conf_height(self) -> float:
        return self._conf_height

    def get_conf_width(self) -> float:
        return self._conf_width

    def get_proponent(self) -> float:
        return self.proponent


class ScrollingBG:
    def __init__(self, image: py.Surface, speed: int | float):
        self.image = image
        self.width = self.image.get_width()
        self.speed = speed
        self.moved_width = 1
        self.x = 0
        log.debug("Image size: %s", self.image.get_size())

    def update(self):
        self.x = (self.x - self.speed) % self.image.get_width()
        self.moved_width = self.x - self.image.get_width()

    def draw(self, window: py.Surface):
        window.blit(self.image, (self.x, 0))
        window.blit(self.image, (self.moved_width, 0))


class Display:
    def __init__(self, surface, conf_width, conf_height):
        self.surface = surface
        self.width, self.height = surface.get_size()
        self._area = py.Rect(conf_width, conf_height, self.width, self.height)

    def update_display(self):
        py.display.update(self._area)