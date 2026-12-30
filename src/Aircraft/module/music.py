from pygame import mixer, mixer_music

from Aircraft.module.file_manager.logger import log


class Sound:
    def __init__(self, address) -> None:
        try:
            self._sound = mixer.Sound(address)
        except Exception as e:
            log.error("Failed to load sound %s: %s", address, e)
            raise

    def play(self, volume=0.01, loops=0, maxtime=0, fade_ms=0):
        self._sound.set_volume(volume)
        return self._sound.play(loops, maxtime, fade_ms)

    def stop_channel(self):
        self._sound.stop()


class Music:
    def __init__(self, config: object, address: str, volume: float = 0.01) -> None:
        self.volume = volume
        self.config = config
        self.address = address
        self.archive = 0
        self._paused = False

        try:
            mixer_music.load(self.address)
        except Exception as e:
            log.error("Failed to load music %s: %s", address, e)

    def music_pause(self):
        self.archive = (mixer_music.get_pos() / 1000) + self.archive
        self._paused = True
        mixer_music.pause()

    def set_position(self, pos=0):
        self.archive = pos

    def music_unpause(self, loops=-1, fade_ms=100):
        self._paused = False
        if self.config.check({"music": True}):
            mixer_music.set_volume(self.volume)
            mixer_music.play(loops, self.archive, fade_ms)
        else:
            self.set_position()

    def music_load(self, address):
        if self.address != address:
            self.archive = 0
            self.address = address
            mixer_music.load(self.address)

    def create_mus_channel(self, loops=-1, start=0, fade_ms=0):
        mixer_music.set_volume(self.volume)
        mixer_music.play(loops, start, fade_ms)

    def music_all(self, name_track, loops=-1, start=0, fade_ms=100):
        if self.config.check({"music": False}):
            if mixer_music.get_busy() and not self._paused:
                self.music_pause()
                self._paused = True
        else:
            if self._paused and self.address == name_track:
                self.music_load(name_track)
                self.create_mus_channel(loops, start, fade_ms)
                self._paused = False
            elif self.address != name_track or not mixer_music.get_busy():
                self.music_load(name_track)
                self.create_mus_channel(loops, start, fade_ms)


class NullSound:
    def __init__(self, address) -> None:
        pass

    def create_channel(self, volume=0.01, loops=0, maxtime=0, fade_ms=0):
        pass

    def stop_channel(self):
        pass

    def set_volume(self, value: float):
        pass


class NullMusic:
    def __init__(self, config, address: str, volume: float = 0.01) -> None:
        pass

    @staticmethod
    def music_get():
        pass

    def music_pause(self):
        pass

    def set_position(self, pos=0):
        pass

    def music_unpause(self, loops=-1, fade_ms=100):
        pass

    def music_load(self, address):
        pass

    def create_mus_channel(self, loops=-1, start=0, fade_ms=0):
        pass

    def music_all(self, name_track, loops=-1, start=0, fade_ms=100):
        pass


class SoundEffects:
    def __init__(self, config, click: Sound, exit_: Sound, hover: Sound):
        self._config = config
        self._click, self._exit, self._hover = click, exit_, hover

    def _enabled(self) -> bool:
        return self._config.check({"effect": True})

    def click(self, force: bool = False):
        if force or self._enabled():
            self._click.play()

    def back(self):
        if self._enabled():
            self._exit.play()

    def hover(self):
        if self._enabled():
            self._hover.play(volume=0.05)