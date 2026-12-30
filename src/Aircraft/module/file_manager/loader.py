import pygame as py
from Aircraft.module.file_manager.config import resolve_asset
from Aircraft.module.file_manager.logger import log


class ImageLoader:
    def __init__(self, url:str, size:tuple[int, int]):
        log.info("Loading image from %s", url)
        try:
            self.obj = py.image.load(resolve_asset(url))
            self.image = py.transform.scale(self.obj, size)
            self.size = size
            log.info(f"Image %s successfully loaded", url)
        except (FileNotFoundError, py.error) as e:
            log.error("Image not found from %s}", url, exc_info=True, stack_info=True)
            raise e

    def show(self):
        return self.image

    def get_obj(self):
        return self.obj

    def get_size(self):
        return self.size

class ImageLoaderConverter:
    def __init__(self, url:str, size:tuple[int, int]):
        log.info("Loading image from %s", url)
        try:
            self.obj = py.image.load(resolve_asset(url))
            self.image = py.transform.scale(self.obj, size).convert_alpha()
            self.size = size
            log.info(f"Image %s successfully loaded", url)
        except (FileNotFoundError, py.error) as e:
            log.error("Image not found from %s}", url, exc_info=True, stack_info=True)
            raise e

    def show(self):
        return self.image

    def get_obj(self):
        return self.obj

    def get_size(self):
        return self.size


class FontLoader:
    def __init__(self, url, size):
        self.font = py.font.Font(url, size)

    def render_font(self)  -> py.font.Font:
        return self.font