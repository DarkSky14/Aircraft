from Aircraft.module.file_manager.json_handler import FileBackedStore, reader
from Aircraft.module.file_manager.logger import log
#import locale

#locale.setlocale(locale.LC_ALL, '')


class LanguageCreated(FileBackedStore):
    def __init__(self, name: str, url: str, file: str):
        self._lang = {}
        super().__init__(name, url, self._lang, file)
        try:
            self.data = reader(self.path)
        except FileNotFoundError:
            self.data = {}
            log.warning(
                "%s language | %s file %s not found, set standard key.",
                self.name, self.file, self.url
            )

    @property
    def language(self) -> dict:
        return self.data


class LanguageSetter:
    def __init__(self, config):
        self.config = config
        self._basic = {}

    def set_language(self, obj: dict):
        self._basic = obj

    def get_language(self):
        return self._basic

    @staticmethod
    def _test(*args):
        log.info("If script fall, keys maybe not found...")
        keys = [set(reader(arg.path)) for arg in args]
        assert all(k == keys[0] for k in keys)
        log.info("All keys found.")

    def search_and_set_language(self, *args) -> dict[str, str]:
        for arg in args:
            check = {"language": arg.name}
            if self.config.check(check):
                self._basic = arg.language
                return arg.language
        return self._basic