"""Tests for hand tracking module.

These tests verify hand state management and tracking logic using mocks.
Full MediaPipe integration requires manual testing with actual webcam.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from tracking.hand_state import HandState, HandSide

# Import HandTracker only when needed to avoid MediaPipe DLL issues in test environment
try:
    from tracking.hand_tracker import HandTracker
    HAND_TRACKER_AVAILABLE = True
except (ImportError, OSError):
    HAND_TRACKER_AVAILABLE = False
    HandTracker = None


class TestHandState:
    """Test suite for HandState class."""
    
    def test_hand_state_creation(self):
        """Test HandState object creation."""
        hand = HandState(hand_id=0, side=HandSide.LEFT)
        
        assert hand.hand_id == 0
        assert hand.side == HandSide.LEFT
        assert hand.landmarks is None
        assert hand.cursor_position is None
        assert hand.is_visible is False
        assert hand.tracking_confidence == 0.0
    
    def test_update_position_first_time(self):
        """Test position update when no previous position exists."""
        hand = HandState(hand_id=0, side=HandSide.RIGHT)
        
        hand.update_position(100, 200)
        
        assert hand.cursor_position == (100, 200)
    
    def test_update_position_with_smoothing(self):
        """Test position update with exponential smoothing."""
        hand = HandState(hand_id=0, side=HandSide.LEFT)
        
        # Set initial position
        hand.cursor_position = (100, 100)
        
        # Update with smoothing factor 0.5
        hand.update_position(200, 200, smoothing=0.5)
        
        # Should be halfway between old and new
        assert hand.cursor_position == (150, 150)
    
    def test_update_position_no_smoothing(self):
        """Test position update without smoothing."""
        hand = HandState(hand_id=0, side=HandSide.RIGHT)
        
        hand.cursor_position = (100, 100)
        hand.update_position(200, 200, smoothing=0.0)
        
        # Should use new position directly
        assert hand.cursor_position == (200, 200)


@pytest.mark.skipif(not HAND_TRACKER_AVAILABLE, reason="HandTracker requires MediaPipe with working DLLs")
class TestHandTracker:
    """Test suite for HandTracker class."""
    
    def test_hand_tracker_creation(self):
        """Test HandTracker object creation."""
        tracker = HandTracker(model_path="test_model.task")
        
        assert tracker.model_path == "test_model.task"
        assert tracker.landmarker is None
        assert tracker.frame_counter == 0
        assert len(tracker.hands) == 0
        assert tracker.next_hand_id == 0
    
    def test_initialization_model_not_found(self):
        """Test initialization fails gracefully with missing model."""
        tracker = HandTracker(model_path="nonexistent_model.task")
        
        result = tracker.initialize()
        
        assert result is False
        assert tracker.landmarker is None
    
    def test_get_visible_hands_empty(self):
        """Test getting visible hands when none are tracked."""
        tracker = HandTracker(model_path="test_model.task")
        
        visible = tracker.get_visible_hands()
        
        assert visible == []
    
    def test_get_visible_hands_filters_invisible(self):
        """Test that only visible hands are returned."""
        tracker = HandTracker(model_path="test_model.task")
        
        # Add hands
        hand1 = HandState(hand_id=0, side=HandSide.LEFT)
        hand1.is_visible = True
        
        hand2 = HandState(hand_id=1, side=HandSide.RIGHT)
        hand2.is_visible = False
        
        tracker.hands = [hand1, hand2]
        
        visible = tracker.get_visible_hands()
        
        assert len(visible) == 1
        assert visible[0].hand_id == 0
    
    def test_get_hand_by_side(self):
        """Test retrieving hand by side."""
        tracker = HandTracker(model_path="test_model.task")
        
        left_hand = HandState(hand_id=0, side=HandSide.LEFT)
        left_hand.is_visible = True
        
        right_hand = HandState(hand_id=1, side=HandSide.RIGHT)
        right_hand.is_visible = True
        
        tracker.hands = [left_hand, right_hand]
        
        # Get left hand
        result = tracker.get_hand_by_side(HandSide.LEFT)
        assert result is not None
        assert result.side == HandSide.LEFT
        
        # Get right hand
        result = tracker.get_hand_by_side(HandSide.RIGHT)
        assert result is not None
        assert result.side == HandSide.RIGHT
    
    def test_get_hand_by_side_not_found(self):
        """Test retrieving hand by side when not visible."""
        tracker = HandTracker(model_path="test_model.task")
        
        hand = HandState(hand_id=0, side=HandSide.LEFT)
        hand.is_visible = False
        tracker.hands = [hand]
        
        result = tracker.get_hand_by_side(HandSide.LEFT)
        
        assert result is None
    
    def test_cleanup_lost_hands(self):
        """Test cleanup of hands lost for too long."""
        tracker = HandTracker(model_path="test_model.task")
        tracker.frame_counter = 100
        
        # Hand lost recently (should keep)
        hand1 = HandState(hand_id=0, side=HandSide.LEFT)
        hand1.last_seen_frame = 90
        
        # Hand lost long ago (should remove)
        hand2 = HandState(hand_id=1, side=HandSide.RIGHT)
        hand2.last_seen_frame = 50
        
        tracker.hands = [hand1, hand2]
        tracker._cleanup_lost_hands()
        
        assert len(tracker.hands) == 1
        assert tracker.hands[0].hand_id == 0
    
    def test_match_hand_by_side(self):
        """Test hand matching by handedness."""
        tracker = HandTracker(model_path="test_model.task")
        
        existing_hand = HandState(hand_id=0, side=HandSide.LEFT)
        existing_hand.wrist_position = (0.5, 0.5)
        tracker.hands = [existing_hand]
        
        # Try to match a left hand
        matched = tracker._match_hand(HandSide.LEFT, (0.5, 0.5))
        
        assert matched is not None
        assert matched.hand_id == 0
    
    def test_match_hand_no_match(self):
        """Test hand matching when no existing hand of that side."""
        tracker = HandTracker(model_path="test_model.task")
        
        existing_hand = HandState(hand_id=0, side=HandSide.LEFT)
        tracker.hands = [existing_hand]
        
        # Try to match a right hand
        matched = tracker._match_hand(HandSide.RIGHT, (0.5, 0.5))
        
        assert matched is None
    
    def test_close_releases_resources(self):
        """Test that close method releases resources."""
        tracker = HandTracker(model_path="test_model.task")
        
        # Mock landmarker
        mock_landmarker = Mock()
        tracker.landmarker = mock_landmarker
        
        tracker.close()
        
        mock_landmarker.close.assert_called_once()
        assert tracker.landmarker is None


class TestHandSide:
    """Test suite for HandSide enum."""
    
    def test_hand_side_values(self):
        """Test HandSide enum values."""
        assert HandSide.LEFT.value == "Left"
        assert HandSide.RIGHT.value == "Right"
        assert HandSide.UNKNOWN.value == "Unknown"
