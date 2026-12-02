"""Hand tracking using MediaPipe Hand Landmarker.

This module detects and tracks up to two hands, maintaining stable hand identity
across frames using handedness and temporal position matching.
"""

import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import cv2
import numpy as np
from typing import List, Optional, Tuple
import time
from .hand_state import HandState, HandSide
from .gesture_detector import GestureDetector
import config


class HandTracker:
    """Manages hand detection and tracking using MediaPipe Hand Landmarker."""
    
    def __init__(self, model_path: str):
        """Initialize hand tracker.
        
        Args:
            model_path: Path to hand_landmarker.task model file
        """
        self.model_path = model_path
        self.landmarker = None
        self.frame_counter = 0
        
        # Tracked hands (maximum 2)
        self.hands: List[HandState] = []
        self.next_hand_id = 0
        
        # Gesture detectors (one per hand)
        self.gesture_detectors = {}  # hand_id -> GestureDetector
        
        # Landmark indices
        self.WRIST = 0
        self.THUMB_TIP = 4
        self.INDEX_TIP = 8
        self.MIDDLE_MCP = 9
        
        # Smoothing and tracking parameters
        self.position_smoothing = 0.3
        self.max_tracking_loss_frames = 30  # Grace period for temporary loss
        
    def initialize(self) -> bool:
        """Initialize MediaPipe Hand Landmarker.
        
        Returns:
            True if initialization successful, False otherwise
        """
        try:
            # Create hand landmarker options
            base_options = python.BaseOptions(model_asset_path=self.model_path)
            options = vision.HandLandmarkerOptions(
                base_options=base_options,
                num_hands=2,  # Maximum 2 hands
                min_hand_detection_confidence=config.HAND_DETECTION_CONFIDENCE,
                min_hand_presence_confidence=config.HAND_TRACKING_CONFIDENCE,
                min_tracking_confidence=config.HAND_TRACKING_CONFIDENCE
            )
            
            self.landmarker = vision.HandLandmarker.create_from_options(options)
            print(f"Hand tracker initialized with model: {self.model_path}")
            return True
            
        except Exception as e:
            print(f"Error initializing hand tracker: {e}")
            return False
    
    def process_frame(self, frame: np.ndarray, display_width: int, display_height: int) -> Tuple[List[HandState], np.ndarray]:
        """Process frame and detect hands.
        
        Args:
            frame: Camera frame (BGR format, unmirrored)
            display_width: Width of display surface for coordinate mapping
            display_height: Height of display surface for coordinate mapping
            
        Returns:
            Tuple of (hand_states, debug_frame)
            - hand_states: List of detected hands with positions
            - debug_frame: Frame with hand landmarks drawn
        """
        self.frame_counter += 1
        
        if self.landmarker is None:
            return [], frame
        
        # Convert BGR to RGB for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Create MediaPipe Image
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        
        # Detect hands
        detection_result = self.landmarker.detect(mp_image)
        
        # Update hand tracking
        detected_hands = self._update_hand_tracking(
            detection_result,
            frame.shape[1],  # frame width
            frame.shape[0],  # frame height
            display_width,
            display_height
        )
        
        # Draw landmarks on frame
        debug_frame = self._draw_landmarks(frame.copy(), detection_result)
        
        return detected_hands, debug_frame
    
    def _update_hand_tracking(
        self,
        detection_result,
        frame_width: int,
        frame_height: int,
        display_width: int,
        display_height: int
    ) -> List[HandState]:
        """Update hand states with new detection results.
        
        Args:
            detection_result: MediaPipe detection result
            frame_width: Original camera frame width
            frame_height: Original camera frame height
            display_width: Display surface width
            display_height: Display surface height
            
        Returns:
            List of currently visible hands
        """
        # Mark all hands as not visible
        for hand in self.hands:
            hand.is_visible = False
        
        if not detection_result.hand_landmarks or not detection_result.handedness:
            # Clean up hands with extended tracking loss
            self._cleanup_lost_hands()
            return [h for h in self.hands if h.is_visible]
        
        # Process each detected hand
        for landmarks, handedness in zip(detection_result.hand_landmarks, detection_result.handedness):
            # Get handedness
            hand_label = handedness[0].category_name  # "Left" or "Right"
            hand_side = HandSide.LEFT if hand_label == "Left" else HandSide.RIGHT
            confidence = handedness[0].score
            
            # Get wrist position for matching
            wrist = landmarks[self.WRIST]
            wrist_norm = (wrist.x, wrist.y)
            
            # Try to match with existing hand
            matched_hand = self._match_hand(hand_side, wrist_norm)
            
            if matched_hand is None:
                # Create new hand
                matched_hand = HandState(
                    hand_id=self.next_hand_id,
                    side=hand_side
                )
                self.next_hand_id += 1
                self.hands.append(matched_hand)
                
                # Create gesture detector for new hand
                self.gesture_detectors[matched_hand.hand_id] = GestureDetector(
                    pinch_threshold=config.PINCH_THRESHOLD,
                    release_threshold=config.RELEASE_THRESHOLD,
                    stability_frames=config.GESTURE_STABILITY_FRAMES
                )
            
            # Update hand state
            matched_hand.landmarks = landmarks
            matched_hand.is_visible = True
            matched_hand.tracking_confidence = confidence
            matched_hand.last_seen_frame = self.frame_counter
            matched_hand.wrist_position = wrist_norm
            
            # Update gesture detection
            if matched_hand.hand_id in self.gesture_detectors:
                gesture_detector = self.gesture_detectors[matched_hand.hand_id]
                gesture_state = gesture_detector.update(landmarks)
                matched_hand.gesture_state = gesture_state.value
                
                # Store normalized pinch distance
                _, norm_dist = gesture_detector.calculate_pinch_distance(landmarks)
                matched_hand.pinch_distance = norm_dist
            
            # Calculate cursor position (using index finger tip)
            index_tip = landmarks[self.INDEX_TIP]
            
            # Convert normalized coordinates to display coordinates
            # Apply mirroring transformation: display_x = (1 - norm_x) * display_width
            cursor_x = int((1.0 - index_tip.x) * display_width)
            cursor_y = int(index_tip.y * display_height)
            
            # Update with smoothing
            matched_hand.update_position(cursor_x, cursor_y, self.position_smoothing)
        
        # Clean up lost hands
        self._cleanup_lost_hands()
        
        return [h for h in self.hands if h.is_visible]
    
    def _match_hand(self, side: HandSide, wrist_norm: Tuple[float, float]) -> Optional[HandState]:
        """Match detected hand with existing tracked hand.
        
        Uses handedness and wrist position for matching.
        
        Args:
            side: Detected hand side (Left/Right)
            wrist_norm: Normalized wrist position (x, y)
            
        Returns:
            Matched HandState or None if no match
        """
        # First, try to match by handedness
        candidates = [h for h in self.hands if h.side == side]
        
        if not candidates:
            return None
        
        if len(candidates) == 1:
            return candidates[0]
        
        # Multiple candidates - use position matching
        # Find closest by wrist position
        best_match = None
        best_distance = float('inf')
        
        for hand in candidates:
            if hand.wrist_position is None:
                continue
            
            dx = wrist_norm[0] - hand.wrist_position[0]
            dy = wrist_norm[1] - hand.wrist_position[1]
            distance = dx * dx + dy * dy
            
            if distance < best_distance:
                best_distance = distance
                best_match = hand
        
        return best_match
    
    def _cleanup_lost_hands(self):
        """Remove hands that have been lost for too long."""
        # Get IDs of hands to remove
        hands_to_remove = [
            h for h in self.hands
            if (self.frame_counter - h.last_seen_frame) > self.max_tracking_loss_frames
        ]
        
        # Remove their gesture detectors
        for hand in hands_to_remove:
            if hand.hand_id in self.gesture_detectors:
                del self.gesture_detectors[hand.hand_id]
        
        # Remove hands
        self.hands = [
            h for h in self.hands
            if (self.frame_counter - h.last_seen_frame) <= self.max_tracking_loss_frames
        ]
    
    def _draw_landmarks(self, frame: np.ndarray, detection_result) -> np.ndarray:
        """Draw hand landmarks on frame.
        
        Args:
            frame: Frame to draw on
            detection_result: MediaPipe detection result
            
        Returns:
            Frame with landmarks drawn
        """
        if not detection_result.hand_landmarks:
            return frame
        
        h, w, _ = frame.shape
        
        # Hand landmark connections (MediaPipe hand model)
        HAND_CONNECTIONS = [
            (0, 1), (1, 2), (2, 3), (3, 4),  # Thumb
            (0, 5), (5, 6), (6, 7), (7, 8),  # Index
            (0, 9), (9, 10), (10, 11), (11, 12),  # Middle
            (0, 13), (13, 14), (14, 15), (15, 16),  # Ring
            (0, 17), (17, 18), (18, 19), (19, 20),  # Pinky
            (5, 9), (9, 13), (13, 17)  # Palm
        ]
        
        for hand_landmarks in detection_result.hand_landmarks:
            # Draw connections
            for connection in HAND_CONNECTIONS:
                start_idx, end_idx = connection
                start_landmark = hand_landmarks[start_idx]
                end_landmark = hand_landmarks[end_idx]
                
                start_point = (int(start_landmark.x * w), int(start_landmark.y * h))
                end_point = (int(end_landmark.x * w), int(end_landmark.y * h))
                
                cv2.line(frame, start_point, end_point, (0, 255, 0), 2)
            
            # Draw landmarks
            for landmark in hand_landmarks:
                x = int(landmark.x * w)
                y = int(landmark.y * h)
                cv2.circle(frame, (x, y), 3, (255, 255, 255), -1)
                cv2.circle(frame, (x, y), 5, (0, 255, 0), 2)
        
        return frame
    
    def get_visible_hands(self) -> List[HandState]:
        """Get list of currently visible hands.
        
        Returns:
            List of HandState objects for visible hands
        """
        return [h for h in self.hands if h.is_visible]
    
    def get_hand_by_side(self, side: HandSide) -> Optional[HandState]:
        """Get hand by side (Left or Right).
        
        Args:
            side: HandSide enum value
            
        Returns:
            HandState if hand is visible, None otherwise
        """
        for hand in self.hands:
            if hand.is_visible and hand.side == side:
                return hand
        return None
    
    def close(self):
        """Release resources."""
        if self.landmarker is not None:
            self.landmarker.close()
            self.landmarker = None
            print("Hand tracker closed")
