import json
import os
from _pyrepl import keymap

from Aircraft.module.file_manager.logger import log


class FileBackedStore:
    def __init__(self, name: str, url: str, data: dict, file: str):
        self._name = name
        self._url = url
        self._data = data
        self._file = file

    @property
    def path(self) -> str:
        return os.path.join(self._url, self._file)

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, new_name: str) -> None:
        self._name = new_name

    @property
    def url(self) -> str:
        return self._url

    @url.setter
    def url(self, new_url: str) -> None:
        self._url = new_url

    @property
    def data(self):
        return self._data

    @data.setter
    def data(self, new_data: dict) -> None:
        self._data = new_data

    @property
    def file(self) -> str:
        return self._file

    @file.setter
    def file(self, new_file: str) -> None:
        self._file = new_file

    def get_value(self, arg_id: str, default = None):
        return self._data.get(arg_id, default)


class CheckedDict:
    @staticmethod
    def check(data: dict, arg: dict) -> bool:
        key, value = next(iter(arg.items()))
        return data.get(key) == value


def validation_read(data: dict):
    for key, value in data.items():
        if key in ("effect", "music", "animation"):
            if type(value) is not bool:
                data.update({key: True})
                log.warning("Key %s is not bool is %s", key, value)
        elif key in "level":
            if type(value) is not int:
                data.update({key: 0})
                log.warning("Key %s is not bool is %s", key, value)
    return data


def reader(path, encoding="utf-8"):
    with open(path, "r", encoding=encoding) as file:
        return json.load(file)


def writer(url, path, data, encoding="utf-8"):
    os.makedirs(url, exist_ok=True)

    tmp = f"{path}.tmp"
    with open(tmp, "w", encoding=encoding) as file:
        json.dump(data, file, indent=4, ensure_ascii=False)
    os.replace(tmp, path)
    return data


class JsonWorker(FileBackedStore):
    def __init__(self, name: str, url: str, data: dict, file: str):
        FileBackedStore.__init__(self, name, url, data, file)

    def check(self, args: dict, script=None):
        checker = CheckedDict.check(self.data, args)
        if checker and script is not None:
            script()
        return checker

    def reader(self, encoding="utf-8"):
        try:
            data = validation_read(reader(self.path, encoding))
            log.info("Loaded %s: %s", self.name, data)
        except FileNotFoundError:
            log.warning("File %s not found, creating new one...", self.file)
            self.writer(self.data)
        except json.JSONDecodeError as jde:
            os.renames(self.path, os.path.join(
                self._url,  (self.file + ".bak")))

            log.warning("File %s not found, creating new one...", self.file)
            log.exception("File %s is empty or corrupted: %s", self.file, jde)
            self.writer(self.data)
        else:
            self.data.update(data)

    def writer(self, args: dict, encoding="utf-8"):
        log.info("Writing %s: %s", self.name, args)
        self.data.update(args)
        writer(self.url, self.path, self.data, encoding)
