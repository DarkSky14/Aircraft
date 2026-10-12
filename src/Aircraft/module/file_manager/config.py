import os, sys
from pathlib import Path


class PathUrlFix:
    def __init__(self):
        main_root = os.path.abspath(".")
        reserve_root = Path(__file__).parents[2]

        if getattr(sys, "frozen", False):
            self.test_root = Path(sys._MEIPASS) # type: ignore[attr-defined]
        else:
            self.test_root = Path(__file__).resolve().parents[2]

        if main_root == reserve_root or "AppData/Local/Temp" in reserve_root.name:
            self.path = main_root
        else:
            self.path = reserve_root

        self._debug_ = (
            f"\n[path: {self.path}] \n"
            f"[main_root: {main_root}] \n"
            f"[reserve_root: {reserve_root}]"
            f"[reserve_root: {self.test_root}]"
        )

    def get(self):
        return self.path

    def get_test(self):
        return self.test_root

    def debug(self):
        return self._debug_


LIBRARY_ROOT = PathUrlFix()


def resolve_asset(*parts: str) -> str:
    """Absolute way"""
    return str(LIBRARY_ROOT.get_test().joinpath(*parts))