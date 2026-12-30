import pygame as py
from Aircraft.menu import Scene
from typing import Callable


class Mouse:
    def __init__(
        self, event: "EventManager", debounce_ms=200,
        config_width: float = 0, config_height: float = 0
        ):
        self._last_click_time = 0
        self.current_mouse = None
        self.previous_mouse = None
        self.debounce_ms = debounce_ms
        self.config_width = config_width
        self.config_height = config_height
        self.mx, self.my = 0, 0
        self.event = event

    def set_config(self, width = 0, height = 0):
        self.config_width += width
        self.config_height += height

    def mouse_get(self):
        self.current_mouse = None
        self.mx, self.my = py.mouse.get_pos()
        self.mx -= self.config_width
        self.my -= self.config_height

    def mouse_button_down(self):
        if self.left_click():
            now = py.time.get_ticks()
            if now > self.debounce_ms + self._last_click_time:
                self._last_click_time = now
                return True
        return False

    def left_click(self) -> bool:
        return any(e.type == py.MOUSEBUTTONDOWN and e.button == 1 for e in self.event.events)

    def event_button_check(self, base_mouse, nonbase_mouse, sound_and_func):
        if self.current_mouse is None:
            self.previous_mouse = self.current_mouse
            base_mouse()
        elif self.current_mouse is not None and self.current_mouse != self.previous_mouse:
            self.previous_mouse = self.current_mouse
            nonbase_mouse()
            sound_and_func()
        elif self.current_mouse is not None and self.current_mouse == self.previous_mouse:
            nonbase_mouse()

    def set_choose_mouse(self, mouse_choose: bool):
        self.current_mouse = mouse_choose


class Task:
    def __init__(self):
        self.tasks = []
        self.status = False

    def add_task(self, task):
        self.tasks.append(task)

    def remove_task(self, task):
        self.tasks.remove(task)

    def get_tasks(self):
        pending, self.tasks = self.tasks, []
        self.status = False
        for task in pending:
            task()

    def set_status(self, status: bool):
        self.status = status

    def get_status(self):
        return self.status


class SceneManager:
    def __init__(self, ctx = None, factories: dict[str, Callable[[], Scene]] = {}):
        self.current_scene = None
        self.scenes: list[Scene] = []
        self._ctx = None or ctx
        self._factories = {} or factories
        self._cache: dict[str, Scene] = {}

    def add_boot(self, boot):
        self._ctx = boot

    def add_scene(self, name,  scene: Scene):
        if name not in self._factories:
            self._factories.update({name: scene(self._ctx)}) #type: ignore

    def get(self, name: str, ) -> Scene:
        if name not in self._cache:
            self._cache[name] = self._factories[name]
        return self._cache[name]

    def push(self, name:str):
        self.scenes.append(self.get(name))
        if len(self.scenes) <= 1:
            self.current_scene = self.scenes[-1]

    def close(self, it = -1):
        self.scenes.pop(it)

    def get_current_scene(self):
        while self.scenes:
            self.scenes[-1].run()
            #print(f"scenes {self.scenes}")
            if self.scenes[-1] == self.current_scene:
                self.current_scene = self.scenes[0]
                self.scenes.pop(-1)
            else:
                self.current_scene = self.scenes[-1]


class EventManager:
    def __init__(
        self,
        debounce_ms=200,
        config_width: float = 0,
        config_height: float = 0
    ):
        self.events = []
        self.task = Task()
        self.mouse = Mouse(self, debounce_ms, config_width, config_height)
        self.scene = SceneManager()

    def event_pool(self):
        self.events = py.event.get()
        return self.events

    def comparison_type(self, event_type) -> bool:
        return any(e.type == event_type for e in self.events)

    def comparison_key(self, event_key) -> bool:
        return any(getattr(e, "key", None) == event_key for e in self.events)

    @staticmethod
    def custom_type():
        return py.event.custom_type()


class FrameClock:
    def __init__(self):
        self.clock = py.time.Clock()
        self.limit = py.display.get_desktop_refresh_rates()
        self.fps = 60

    def tick(self):
        self.clock.tick(self.fps)

    def set_fps(self, tick=None):
        if tick is not None:
            self.fps = tick
            if tick < self.limit[0]:
                self.fps = tick
            #else:
             #   self.fps = self.limit[0]

    def get_fps(self):
        return self.clock.get_fps()