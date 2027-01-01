"""Copy the configuration template when the test checkout has no settings."""

import os
import sys
from pathlib import Path
from shutil import copyfile

sys.path.append(str(Path(__file__).resolve().parents[2]))

from faslr.constants import (
    CONFIG_PATH,
    CONFIG_TEMPLATES_PATH,
)

if not os.path.exists(CONFIG_PATH):
    copyfile(src=CONFIG_TEMPLATES_PATH, dst=CONFIG_PATH)
