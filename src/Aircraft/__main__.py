import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from Aircraft.main import start
from Aircraft.module.file_manager.config import LIBRARY_ROOT
from Aircraft.module.file_manager.logger import log

log.debug(LIBRARY_ROOT.debug())

if __name__ == "__main__":
    start()