"""Hook PyInstaller : force une sortie UTF-8 dans les consoles Windows."""

import sys

for _flux in (sys.stdout, sys.stderr):
    try:
        _flux.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
