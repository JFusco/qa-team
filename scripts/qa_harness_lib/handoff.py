"""Backward-compatible specialist handoff entry point."""

from .execution import handoff as _handoff
from .execution.handoff import *

__all__ = _handoff.__all__
