import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

from Aircraft.module.file_manager.config import LIBRARY_ROOT

log = logging.getLogger("Aircraft")


def setup_logging(log_dir: Path, level: int = logging.DEBUG) -> None:
    if log.handlers:
        return

    log_dir.mkdir(parents=True, exist_ok=True)
    handler = RotatingFileHandler(
        log_dir / "aircraft.log", maxBytes=1_000_000, backupCount=3, encoding="utf-8"
    )
    handler.setFormatter(logging.Formatter(
        "[%(asctime)s.%(msecs)03d] %(levelname)-8s %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    ))
    log.addHandler(handler)
    log.setLevel(level)


setup_logging(Path(LIBRARY_ROOT.user_path) / "logs")


