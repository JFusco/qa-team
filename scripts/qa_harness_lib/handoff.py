"""Backward-compatible specialist handoff entry point."""

from .execution import handoff as _handoff
from .execution import handoff_receipts as _handoff_receipts
from .execution.handoff import *
from .execution.handoff_receipts import *

__all__ = [*_handoff.__all__, *_handoff_receipts.__all__]
