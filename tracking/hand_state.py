"""Hand state management for tracking individual hands across frames.

This module maintains stable hand identity and state information.
"""

from typing import Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum


class HandSide(Enum):
    """Enum for hand side identification."""
    LEFT = "Left"
    RIGHT = "Right"
    UNKNOWN = "Unknown"


@dataclass
class HandState:
    """State information for a single tracked hand.
    
    Attributes:
        hand_id: Stable identifier for this hand
        side: Left or Right hand
        landmarks: 21 hand landmarks from MediaPipe
        cursor_position: Smoothed interaction position (screen coordinates)
        is_visible: Whether hand is currently detected
        tracking_confidence: Confidence score from MediaPipe
        last_seen_frame: Frame counter when hand was last detected
        wrist_position: Normalized wrist position for temporal matching
        gesture_state: Current gesture state
        pinch_distance: Current normalized pinch distance
    """
    hand_id: int
    side: HandSide
    landmarks: Optional[list] = None
    cursor_position: Optional[Tuple[int, int]] = None
    is_visible: bool = False
    tracking_confidence: float = 0.0
    last_seen_frame: int = 0
    wrist_position: Optional[Tuple[float, float]] = None
    gesture_state: str = "OPEN"
    pinch_distance: float = 1.0
    
    def update_position(self, x: int, y: int, smoothing: float = 0.3):
        """Update cursor position with exponential smoothing.
        
        Args:
            x: New X coordinate
            y: New Y coordinate
            smoothing: Smoothing factor (0 = no smoothing, 1 = max smoothing)
        """
        if self.cursor_position is None:
            self.cursor_position = (x, y)
        else:
            old_x, old_y = self.cursor_position
            new_x = int(old_x * smoothing + x * (1 - smoothing))
            new_y = int(old_y * smoothing + y * (1 - smoothing))
            self.cursor_position = (new_x, new_y)
