"""Gesture detection for hand poses and interactions.

This module detects pinch gestures using normalized distance measurements
with hysteresis for stable state transitions.
"""

import numpy as np
from typing import Optional, Tuple
from enum import Enum


class GestureState(Enum):
    """Gesture states for hand interaction."""
    OPEN = "open"           # Hand is open, not pinching
    PINCHING = "pinching"   # Fingers coming together, pinch detected
    HOLDING = "holding"     # Maintaining pinch, holding an object
    RELEASED = "released"   # Just released from holding


class GestureDetector:
    """Detects pinch gestures from hand landmarks.
    
    Uses normalized distance between thumb tip and index fingertip,
    with hysteresis to prevent flickering between states.
    """
    
    # Landmark indices
    THUMB_TIP = 4
    INDEX_TIP = 8
    WRIST = 0
    MIDDLE_MCP = 9  # Middle finger base, used for palm size
    
    def __init__(
        self,
        pinch_threshold: float = 0.08,
        release_threshold: float = 0.12,
        stability_frames: int = 3
    ):
        """Initialize gesture detector.
        
        Args:
            pinch_threshold: Normalized distance threshold for pinch activation
            release_threshold: Normalized distance threshold for release (larger for hysteresis)
            stability_frames: Number of consistent frames required for state change
        """
        self.pinch_threshold = pinch_threshold
        self.release_threshold = release_threshold
        self.stability_frames = stability_frames
        
        self.current_state = GestureState.OPEN
        self.frame_counter = 0
        self.candidate_state: Optional[GestureState] = None
        self.candidate_frames = 0
        
    def calculate_palm_size(self, landmarks) -> float:
        """Calculate palm size for normalization.
        
        Uses distance from wrist to middle finger MCP as reference.
        
        Args:
            landmarks: Hand landmarks from MediaPipe
            
        Returns:
            Palm size (normalized distance)
        """
        wrist = landmarks[self.WRIST]
        middle_mcp = landmarks[self.MIDDLE_MCP]
        
        dx = middle_mcp.x - wrist.x
        dy = middle_mcp.y - wrist.y
        
        return np.sqrt(dx * dx + dy * dy)
    
    def calculate_pinch_distance(self, landmarks) -> Tuple[float, float]:
        """Calculate normalized pinch distance.
        
        Args:
            landmarks: Hand landmarks from MediaPipe
            
        Returns:
            Tuple of (raw_distance, normalized_distance)
        """
        thumb_tip = landmarks[self.THUMB_TIP]
        index_tip = landmarks[self.INDEX_TIP]
        
        # Calculate raw distance
        dx = thumb_tip.x - index_tip.x
        dy = thumb_tip.y - index_tip.y
        raw_distance = np.sqrt(dx * dx + dy * dy)
        
        # Normalize by palm size
        palm_size = self.calculate_palm_size(landmarks)
        
        if palm_size < 0.001:  # Avoid division by zero
            normalized_distance = 1.0
        else:
            normalized_distance = raw_distance / palm_size
        
        return raw_distance, normalized_distance
    
    def update(self, landmarks) -> GestureState:
        """Update gesture state based on hand landmarks.
        
        Args:
            landmarks: Hand landmarks from MediaPipe
            
        Returns:
            Current gesture state
        """
        self.frame_counter += 1
        
        # Calculate normalized pinch distance
        raw_dist, norm_dist = self.calculate_pinch_distance(landmarks)
        
        # Determine target state based on current state and distance
        if self.current_state == GestureState.OPEN:
            if norm_dist < self.pinch_threshold:
                target_state = GestureState.PINCHING
            else:
                target_state = GestureState.OPEN
                
        elif self.current_state == GestureState.PINCHING:
            if norm_dist > self.release_threshold:
                target_state = GestureState.OPEN
            elif norm_dist < self.pinch_threshold:
                # Stay pinched - transition to HOLDING
                target_state = GestureState.HOLDING
            else:
                # In hysteresis zone - stay PINCHING
                target_state = GestureState.PINCHING
                
        elif self.current_state == GestureState.HOLDING:
            if norm_dist > self.release_threshold:
                target_state = GestureState.RELEASED
            else:
                target_state = GestureState.HOLDING
                
        elif self.current_state == GestureState.RELEASED:
            if norm_dist < self.pinch_threshold:
                target_state = GestureState.PINCHING
            else:
                target_state = GestureState.OPEN
        else:
            target_state = GestureState.OPEN
        
        # Apply stability requirement
        if target_state != self.current_state:
            if self.candidate_state == target_state:
                self.candidate_frames += 1
            else:
                # New candidate state
                self.candidate_state = target_state
                self.candidate_frames = 1
            
            # Check if we've reached stability threshold
            if self.candidate_frames >= self.stability_frames:
                # State change confirmed
                self.current_state = target_state
                self.candidate_state = None
                self.candidate_frames = 0
        else:
            # Target state is same as current state, reset candidate
            self.candidate_state = None
            self.candidate_frames = 0
        
        return self.current_state
    
    def get_state(self) -> GestureState:
        """Get current gesture state.
        
        Returns:
            Current GestureState
        """
        return self.current_state
    
    def is_pinching(self) -> bool:
        """Check if currently in a pinching state.
        
        Returns:
            True if in PINCHING or HOLDING state
        """
        return self.current_state in (GestureState.PINCHING, GestureState.HOLDING)
    
    def is_holding(self) -> bool:
        """Check if currently holding.
        
        Returns:
            True if in HOLDING state
        """
        return self.current_state == GestureState.HOLDING
    
    def just_released(self) -> bool:
        """Check if just released from holding.
        
        Returns:
            True if in RELEASED state
        """
        return self.current_state == GestureState.RELEASED
    
    def reset(self):
        """Reset gesture state to OPEN."""
        self.current_state = GestureState.OPEN
        self.candidate_state = None
        self.candidate_frames = 0
