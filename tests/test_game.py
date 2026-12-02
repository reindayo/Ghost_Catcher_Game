"""Tests for game mechanics and scoring."""

import pytest
import time
from game import Ghost, Container, GameManager, GameState


class TestGhost:
    """Test suite for Ghost class."""
    
    def test_ghost_creation(self):
        """Test ghost initialization."""
        ghost = Ghost(100, 200, ghost_id=0)
        
        assert ghost.x == 100
        assert ghost.y == 200
        assert ghost.ghost_id == 0
        assert ghost.alive is True
        assert ghost.owned_by_hand_id is None
        assert 30 <= ghost.size <= 50
    
    def test_ghost_movement(self):
        """Test ghost moves over time."""
        ghost = Ghost(500, 300, ghost_id=0)
        initial_x = ghost.x
        initial_y = ghost.y
        
        # Update with delta time
        ghost.update(0.016, 1280, 720)
        
        # Ghost should have moved
        assert ghost.x != initial_x or ghost.y != initial_y
    
    def test_ghost_boundaries(self):
        """Test ghost stays within screen bounds."""
        ghost = Ghost(10, 10, ghost_id=0)
        
        # Update many times
        for _ in range(100):
            ghost.update(0.016, 1280, 720)
        
        # Should stay in bounds
        assert 0 <= ghost.x <= 1280
        assert 0 <= ghost.y <= 720
    
    def test_ghost_distance_to(self):
        """Test distance calculation."""
        ghost = Ghost(100, 100, ghost_id=0)
        
        distance = ghost.distance_to(100, 100)
        assert distance == 0
        
        distance = ghost.distance_to(103, 104)
        assert 4.9 < distance < 5.1  # Approximately 5
    
    def test_ghost_is_near(self):
        """Test proximity check."""
        ghost = Ghost(100, 100, ghost_id=0)
        
        assert ghost.is_near(105, 105, threshold=10) is True
        assert ghost.is_near(200, 200, threshold=10) is False
    
    def test_ghost_ownership(self):
        """Test ghost ownership."""
        ghost = Ghost(100, 100, ghost_id=0)
        
        assert ghost.is_owned() is False
        
        ghost.set_owner(1)
        assert ghost.is_owned() is True
        assert ghost.owned_by_hand_id == 1
        
        ghost.set_owner(None)
        assert ghost.is_owned() is False
    
    def test_ghost_collect(self):
        """Test ghost collection."""
        ghost = Ghost(100, 100, ghost_id=0)
        ghost.set_owner(1)
        
        ghost.collect()
        
        assert ghost.alive is False
        assert ghost.owned_by_hand_id is None


class TestContainer:
    """Test suite for Container class."""
    
    def test_container_creation(self):
        """Test container initialization."""
        container = Container(640, 360, size=100)
        
        assert container.x == 640
        assert container.y == 360
        assert container.size == 100
    
    def test_container_position(self):
        """Test container position getter."""
        container = Container(640, 360)
        
        pos = container.get_position()
        assert pos == (640, 360)
    
    def test_container_capture_area(self):
        """Test capture area detection."""
        container = Container(640, 360, size=120)
        
        # Inside capture radius
        assert container.is_inside_capture_area(640, 360) is True
        assert container.is_inside_capture_area(650, 360) is True
        
        # Outside capture radius
        assert container.is_inside_capture_area(800, 360) is False
        assert container.is_inside_capture_area(640, 500) is False
    
    def test_container_animation(self):
        """Test container update doesn't crash."""
        container = Container(640, 360)
        
        initial_pulse = container.pulse_offset
        container.update(0.016)
        
        # Pulse should change
        assert container.pulse_offset != initial_pulse


class TestGameManager:
    """Test suite for GameManager class."""
    
    def test_game_manager_creation(self):
        """Test game manager initialization."""
        gm = GameManager(1280, 720, game_duration=60, collection_target=10)
        
        assert gm.screen_width == 1280
        assert gm.screen_height == 720
        assert gm.game_duration == 60
        assert gm.collection_target == 10
        assert gm.state == GameState.MENU
        assert gm.score == 0
    
    def test_start_game(self):
        """Test game start."""
        gm = GameManager(1280, 720, initial_ghosts=5)
        
        gm.start_game()
        
        assert gm.state == GameState.PLAYING
        assert gm.score == 0
        assert len(gm.ghosts) == 5
    
    def test_pause_resume(self):
        """Test pause and resume."""
        gm = GameManager(1280, 720)
        gm.start_game()
        
        assert gm.state == GameState.PLAYING
        
        gm.pause_game()
        assert gm.state == GameState.PAUSED
        
        gm.resume_game()
        assert gm.state == GameState.PLAYING
    
    def test_spawn_ghost(self):
        """Test ghost spawning."""
        gm = GameManager(1280, 720)
        gm.start_game()
        
        initial_count = len(gm.ghosts)
        ghost = gm.spawn_ghost()
        
        assert len(gm.ghosts) == initial_count + 1
        assert ghost in gm.ghosts
        assert ghost.alive is True
    
    def test_spawn_ghost_away_from_container(self):
        """Test ghosts spawn away from container."""
        gm = GameManager(1280, 720)
        gm.start_game()
        
        ghost = gm.spawn_ghost()
        
        # Check distance from container
        dx = ghost.x - gm.container.x
        dy = ghost.y - gm.container.y
        distance = (dx * dx + dy * dy) ** 0.5
        
        assert distance > gm.min_spawn_distance_from_container
    
    def test_collect_ghost_success(self):
        """Test successful ghost collection."""
        gm = GameManager(1280, 720)
        gm.start_game()
        
        # Create ghost at container position
        ghost = Ghost(gm.container.x, gm.container.y, ghost_id=99)
        ghost.set_owner(1)
        gm.ghosts.append(ghost)
        
        initial_score = gm.score
        result = gm.collect_ghost(ghost)
        
        assert result is True
        assert gm.score == initial_score + 1
        assert ghost.alive is False
    
    def test_collect_ghost_failure_outside(self):
        """Test failed collection when ghost outside container."""
        gm = GameManager(1280, 720)
        gm.start_game()
        
        # Create ghost far from container
        ghost = Ghost(100, 100, ghost_id=99)
        ghost.set_owner(1)
        gm.ghosts.append(ghost)
        
        initial_score = gm.score
        result = gm.collect_ghost(ghost)
        
        assert result is False
        assert gm.score == initial_score
        assert ghost.alive is True
        assert ghost.owned_by_hand_id is None  # Should be released
    
    def test_collect_ghost_failure_not_owned(self):
        """Test collection fails if ghost not owned."""
        gm = GameManager(1280, 720)
        gm.start_game()
        
        ghost = Ghost(gm.container.x, gm.container.y, ghost_id=99)
        gm.ghosts.append(ghost)
        
        result = gm.collect_ghost(ghost)
        
        assert result is False
    
    def test_timer(self):
        """Test game timer."""
        gm = GameManager(1280, 720, game_duration=60)
        gm.start_game()
        
        # Just started - should be close to 60
        remaining = gm.get_remaining_time()
        assert 59 <= remaining <= 60
        
        # Wait a bit
        time.sleep(0.3)
        remaining_after = gm.get_remaining_time()
        assert remaining_after <= remaining
    
    def test_victory_condition(self):
        """Test victory when target reached."""
        gm = GameManager(1280, 720, collection_target=3)
        gm.start_game()
        
        # Collect enough ghosts
        for i in range(3):
            ghost = Ghost(gm.container.x, gm.container.y, ghost_id=i)
            ghost.set_owner(1)
            gm.ghosts.append(ghost)
            gm.collect_ghost(ghost)
        
        # Update to check conditions
        gm.update(0.016)
        
        assert gm.state == GameState.VICTORY
        assert gm.is_game_over() is True
    
    def test_get_active_ghosts(self):
        """Test getting active ghosts."""
        gm = GameManager(1280, 720)
        gm.start_game()
        
        # Add owned ghost
        owned = Ghost(100, 100, ghost_id=98)
        owned.set_owner(1)
        gm.ghosts.append(owned)
        
        # Add dead ghost
        dead = Ghost(200, 200, ghost_id=99)
        dead.alive = False
        gm.ghosts.append(dead)
        
        active = gm.get_active_ghosts()
        
        # Should not include owned or dead ghosts
        assert owned not in active
        assert dead not in active
