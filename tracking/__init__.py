"""Tracking module for hand detection and gesture recognition."""

from .hand_state import HandState, HandSide
from .gesture_detector import GestureDetector, GestureState

# Lazy import HandTracker to avoid loading MediaPipe during tests
def __getattr__(name):
    if name == "HandTracker":
        from .hand_tracker import HandTracker
        return HandTracker
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

__all__ = ["HandState", "HandSide", "HandTracker", "GestureDetector", "GestureState"]
