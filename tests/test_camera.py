"""Tests for camera service module.

These tests verify camera initialization and frame reading logic using mocks,
allowing tests to run without physical webcam hardware.
"""

import pytest
import numpy as np
from unittest.mock import Mock, patch, MagicMock
from camera.camera_service import CameraService


class TestCameraService:
    """Test suite for CameraService class."""
    
    def test_camera_service_initialization(self):
        """Test CameraService object creation."""
        camera = CameraService(camera_id=0, width=640, height=480)
        
        assert camera.camera_id == 0
        assert camera.width == 640
        assert camera.height == 480
        assert camera.cap is None
        assert camera.is_initialized is False
    
    @patch('cv2.VideoCapture')
    def test_initialize_success(self, mock_video_capture):
        """Test successful camera initialization."""
        # Mock successful camera opening
        mock_cap = Mock()
        mock_cap.isOpened.return_value = True
        mock_cap.get.return_value = 640.0
        mock_video_capture.return_value = mock_cap
        
        camera = CameraService(camera_id=0, width=640, height=480)
        result = camera.initialize()
        
        assert result is True
        assert camera.is_initialized is True
        assert camera.cap is not None
        mock_cap.set.assert_called()
    
    @patch('cv2.VideoCapture')
    def test_initialize_failure_camera_not_opened(self, mock_video_capture):
        """Test camera initialization failure when camera cannot open."""
        # Mock failed camera opening
        mock_cap = Mock()
        mock_cap.isOpened.return_value = False
        mock_video_capture.return_value = mock_cap
        
        camera = CameraService()
        result = camera.initialize()
        
        assert result is False
        assert camera.is_initialized is False
    
    @patch('cv2.VideoCapture')
    def test_initialize_failure_exception(self, mock_video_capture):
        """Test camera initialization failure with exception."""
        # Mock exception during initialization
        mock_video_capture.side_effect = Exception("Camera error")
        
        camera = CameraService()
        result = camera.initialize()
        
        assert result is False
        assert camera.is_initialized is False
    
    def test_read_frame_not_initialized(self):
        """Test reading frame before initialization."""
        camera = CameraService()
        success, frame = camera.read_frame()
        
        assert success is False
        assert frame is None
    
    @patch('cv2.VideoCapture')
    @patch('cv2.flip')
    def test_read_frame_success(self, mock_flip, mock_video_capture):
        """Test successful frame reading and mirroring."""
        # Create mock frame
        mock_frame = np.zeros((480, 640, 3), dtype=np.uint8)
        mirrored_frame = np.ones((480, 640, 3), dtype=np.uint8)
        
        # Mock camera
        mock_cap = Mock()
        mock_cap.isOpened.return_value = True
        mock_cap.read.return_value = (True, mock_frame)
        mock_cap.get.return_value = 640.0
        mock_video_capture.return_value = mock_cap
        
        # Mock flip
        mock_flip.return_value = mirrored_frame
        
        camera = CameraService()
        camera.initialize()
        success, frame = camera.read_frame()
        
        assert success is True
        assert frame is not None
        mock_flip.assert_called_once_with(mock_frame, 1)
        np.testing.assert_array_equal(frame, mirrored_frame)
    
    @patch('cv2.VideoCapture')
    def test_read_frame_failure(self, mock_video_capture):
        """Test frame reading failure."""
        # Mock camera that fails to read
        mock_cap = Mock()
        mock_cap.isOpened.return_value = True
        mock_cap.read.return_value = (False, None)
        mock_cap.get.return_value = 640.0
        mock_video_capture.return_value = mock_cap
        
        camera = CameraService()
        camera.initialize()
        success, frame = camera.read_frame()
        
        assert success is False
        assert frame is None
    
    @patch('cv2.VideoCapture')
    def test_release_camera(self, mock_video_capture):
        """Test camera resource release."""
        mock_cap = Mock()
        mock_cap.isOpened.return_value = True
        mock_cap.get.return_value = 640.0
        mock_video_capture.return_value = mock_cap
        
        camera = CameraService()
        camera.initialize()
        
        assert camera.cap is not None
        assert camera.is_initialized is True
        
        camera.release()
        
        assert camera.cap is None
        assert camera.is_initialized is False
        mock_cap.release.assert_called_once()
    
    def test_release_camera_not_initialized(self):
        """Test releasing camera that was never initialized."""
        camera = CameraService()
        
        # Should not raise exception
        camera.release()
        
        assert camera.cap is None
        assert camera.is_initialized is False
