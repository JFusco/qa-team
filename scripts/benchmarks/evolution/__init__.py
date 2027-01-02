"""Offline Lead intake benchmark. Never load the optimizer in this package initializer."""

import sys
from pathlib import Path

# The harness and existing synthetic fixtures use top-level imports from scripts/.
SCRIPTS = Path(__file__).resolve().parents[2]
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))
