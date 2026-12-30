import sys
import platformdirs
from pathlib import Path


class PathUrlFix:
    def __init__(self):
        self.user_path = platformdirs.user_config_dir("Aircraft", False)

        if getattr(sys, "frozen", False):
            self.path = Path(sys._MEIPASS) # type: ignore[attr-defined]
        else:
            self.path = Path(__file__).resolve().parents[2]

        self._debug_ = (
            f"\n[main_path: {self.path}] \n"
            f"[user_path: {self.user_path}]"
        )

    def get(self):
        return self.path

    def debug(self):
        return self._debug_


LIBRARY_ROOT = PathUrlFix()


def resolve_asset(*parts: str) -> str:
    """Absolute way"""
    return str(LIBRARY_ROOT.get().joinpath(*parts))