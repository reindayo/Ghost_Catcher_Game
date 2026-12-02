"""Tests for gesture detection module.

These tests verify pinch detection, hysteresis, and state machine logic.
"""

import pytest
import numpy as np
from unittest.mock import Mock
from tracking.gesture_detector import GestureDetector, GestureState


class MockLandmark:
    """Mock landmark for testing."""
    def __init__(self, x: float, y: float, z: float = 0.0):
        self.x = x
        self.y = y
        self.z = z


def create_mock_landmarks(thumb_x: float, thumb_y: float, index_x: float, index_y: float) -> list:
    """Create mock hand landmarks for testing.
    
    Args:
        thumb_x, thumb_y: Thumb tip position
        index_x, index_y: Index fingertip position
        
    Returns:
        List of 21 mock landmarks
    """
    landmarks = []
    
    # Create 21 landmarks (MediaPipe hand model)
    for i in range(21):
        if i == 0:  # Wrist
            landmarks.append(MockLandmark(0.5, 0.5))
        elif i == 4:  # Thumb tip
            landmarks.append(MockLandmark(thumb_x, thumb_y))
        elif i == 8:  # Index tip
            landmarks.append(MockLandmark(index_x, index_y))
        elif i == 9:  # Middle MCP (for palm size)
            landmarks.append(MockLandmark(0.5, 0.3))
        else:
            landmarks.append(MockLandmark(0.5, 0.5))
    
    return landmarks


class TestGestureDetector:
    """Test suite for GestureDetector class."""
    
    def test_gesture_detector_creation(self):
        """Test GestureDetector initialization."""
        detector = GestureDetector(
            pinch_threshold=0.08,
            release_threshold=0.12,
            stability_frames=3
        )
        
        assert detector.pinch_threshold == 0.08
        assert detector.release_threshold == 0.12
        assert detector.stability_frames == 3
        assert detector.current_state == GestureState.OPEN
    
    def test_calculate_palm_size(self):
        """Test palm size calculation."""
        detector = GestureDetector()
        landmarks = create_mock_landmarks(0.4, 0.3, 0.6, 0.3)
        
        palm_size = detector.calculate_palm_size(landmarks)
        
        # Distance from wrist (0.5, 0.5) to middle MCP (0.5, 0.3)
        expected = 0.2
        assert abs(palm_size - expected) < 0.001
    
    def test_calculate_pinch_distance_far(self):
        """Test pinch distance calculation when fingers are far apart."""
        detector = GestureDetector()
        
        # Fingers far apart
        landmarks = create_mock_landmarks(0.3, 0.3, 0.7, 0.3)
        
        raw_dist, norm_dist = detector.calculate_pinch_distance(landmarks)
        
        # Raw distance should be 0.4
        assert abs(raw_dist - 0.4) < 0.001
        # Normalized by palm size (0.2) should be 2.0
        assert abs(norm_dist - 2.0) < 0.001
    
    def test_calculate_pinch_distance_close(self):
        """Test pinch distance calculation when fingers are close together."""
        detector = GestureDetector()
        
        # Fingers close together
        landmarks = create_mock_landmarks(0.5, 0.3, 0.52, 0.3)
        
        raw_dist, norm_dist = detector.calculate_pinch_distance(landmarks)
        
        # Raw distance should be 0.02
        assert abs(raw_dist - 0.02) < 0.001
        # Normalized by palm size (0.2) should be 0.1
        assert abs(norm_dist - 0.1) < 0.001
    
    def test_pinch_detection_from_open(self):
        """Test pinch detection from OPEN state."""
        detector = GestureDetector(
            pinch_threshold=0.08,
            release_threshold=0.12,
            stability_frames=2
        )
        
        # Start in OPEN state
        assert detector.get_state() == GestureState.OPEN
        
        # First frame with pinch - not enough stability
        landmarks = create_mock_landmarks(0.5, 0.3, 0.51, 0.3)  # Very close
        state = detector.update(landmarks)
        assert state == GestureState.OPEN
        
        # Second frame with pinch - reaches stability threshold
        state = detector.update(landmarks)
        assert state == GestureState.PINCHING
    
    def test_pinch_to_holding(self):
        """Test transition from PINCHING to HOLDING."""
        detector = GestureDetector(
            pinch_threshold=0.08,
            stability_frames=1  # Immediate transition for testing
        )
        
        # Get to PINCHING state
        landmarks = create_mock_landmarks(0.5, 0.3, 0.51, 0.3)
        detector.update(landmarks)
        assert detector.get_state() == GestureState.PINCHING
        
        # Stay pinched - should transition to HOLDING
        detector.update(landmarks)
        assert detector.get_state() == GestureState.HOLDING
    
    def test_release_from_holding(self):
        """Test release from HOLDING state."""
        detector = GestureDetector(
            pinch_threshold=0.08,
            release_threshold=0.12,
            stability_frames=1
        )
        
        # Get to HOLDING state
        close_landmarks = create_mock_landmarks(0.5, 0.3, 0.51, 0.3)
        detector.update(close_landmarks)  # OPEN -> PINCHING
        detector.update(close_landmarks)  # PINCHING -> HOLDING
        assert detector.get_state() == GestureState.HOLDING
        
        # Release fingers
        far_landmarks = create_mock_landmarks(0.3, 0.3, 0.7, 0.3)
        state = detector.update(far_landmarks)
        assert state == GestureState.RELEASED
    
    def test_hysteresis(self):
        """Test hysteresis prevents flickering."""
        detector = GestureDetector(
            pinch_threshold=0.08,
            release_threshold=0.12,
            stability_frames=1
        )
        
        # Get to HOLDING state
        close = create_mock_landmarks(0.5, 0.3, 0.51, 0.3)
        detector.update(close)
        detector.update(close)
        assert detector.get_state() == GestureState.HOLDING
        
        # Distance in hysteresis zone (between 0.08 and 0.12)
        # Should stay in HOLDING
        medium = create_mock_landmarks(0.5, 0.3, 0.52, 0.3)
        state = detector.update(medium)
        assert state == GestureState.HOLDING
        
        # Only release when exceeding release threshold
        far = create_mock_landmarks(0.3, 0.3, 0.7, 0.3)
        state = detector.update(far)
        assert state == GestureState.RELEASED
    
    def test_stability_requirement(self):
        """Test that state changes require stability frames."""
        detector = GestureDetector(
            pinch_threshold=0.08,
            stability_frames=3
        )
        
        close = create_mock_landmarks(0.5, 0.3, 0.51, 0.3)
        far = create_mock_landmarks(0.3, 0.3, 0.7, 0.3)
        
        # Alternate between close and far - should not change state
        detector.update(close)
        assert detector.get_state() == GestureState.OPEN
        
        detector.update(far)
        assert detector.get_state() == GestureState.OPEN
        
        detector.update(close)
        assert detector.get_state() == GestureState.OPEN
        
        # Three consecutive close frames - should transition
        detector.update(close)
        detector.update(close)
        detector.update(close)
        assert detector.get_state() == GestureState.PINCHING
    
    def test_is_pinching(self):
        """Test is_pinching helper method."""
        detector = GestureDetector(stability_frames=1)
        
        assert detector.is_pinching() is False
        
        close = create_mock_landmarks(0.5, 0.3, 0.51, 0.3)
        detector.update(close)
        assert detector.is_pinching() is True
        
        detector.update(close)
        assert detector.is_pinching() is True  # HOLDING also counts
    
    def test_is_holding(self):
        """Test is_holding helper method."""
        detector = GestureDetector(stability_frames=1)
        
        close = create_mock_landmarks(0.5, 0.3, 0.51, 0.3)
        
        detector.update(close)
        assert detector.is_holding() is False  # PINCHING
        
        detector.update(close)
        assert detector.is_holding() is True  # HOLDING
    
    def test_just_released(self):
        """Test just_released helper method."""
        detector = GestureDetector(stability_frames=1)
        
        close = create_mock_landmarks(0.5, 0.3, 0.51, 0.3)
        far = create_mock_landmarks(0.3, 0.3, 0.7, 0.3)
        
        # Get to HOLDING
        detector.update(close)
        detector.update(close)
        
        assert detector.just_released() is False
        
        # Release
        detector.update(far)
        assert detector.just_released() is True
    
    def test_reset(self):
        """Test reset functionality."""
        detector = GestureDetector(stability_frames=1)
        
        # Get to HOLDING state
        close = create_mock_landmarks(0.5, 0.3, 0.51, 0.3)
        detector.update(close)
        detector.update(close)
        assert detector.get_state() == GestureState.HOLDING
        
        # Reset
        detector.reset()
        assert detector.get_state() == GestureState.OPEN
        assert detector.candidate_state is None
        assert detector.candidate_frames == 0


class TestGestureState:
    """Test suite for GestureState enum."""
    
    def test_gesture_state_values(self):
        """Test GestureState enum values."""
        assert GestureState.OPEN.value == "open"
        assert GestureState.PINCHING.value == "pinching"
        assert GestureState.HOLDING.value == "holding"
        assert GestureState.RELEASED.value == "released"
