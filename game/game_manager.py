"""Game state management."""

import time
from enum import Enum
from typing import List
from .ghost import Ghost
from .container import Container
import random


class GameState(Enum):
    """Game states."""
    MENU = "menu"
    PLAYING = "playing"
    PAUSED = "paused"
    VICTORY = "victory"
    GAME_OVER = "game_over"


class GameManager:
    """Manages game state, ghosts, scoring, and timer."""
    
    def __init__(
        self,
        screen_width: int,
        screen_height: int,
        game_duration: int = 60,
        collection_target: int = 10,
        initial_ghosts: int = 5,
        max_ghosts: int = 8
    ):
        """Initialize game manager.
        
        Args:
            screen_width: Game screen width
            screen_height: Game screen height
            game_duration: Game duration in seconds
            collection_target: Number of ghosts to collect to win
            initial_ghosts: Starting number of ghosts
            max_ghosts: Maximum simultaneous ghosts
        """
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.game_duration = game_duration
        self.collection_target = collection_target
        self.initial_ghosts = initial_ghosts
        self.max_ghosts = max_ghosts
        
        # Game state
        self.state = GameState.MENU
        self.score = 0
        self.ghosts: List[Ghost] = []
        self.next_ghost_id = 0
        
        # Timer
        self.game_start_time: float = 0
        self.pause_start_time: float = 0
        self.paused_duration: float = 0
        
        # Container (center of screen)
        self.container = Container(screen_width // 2, screen_height // 2)
        
        # Spawn settings
        self.min_spawn_distance_from_container = 200
        
    def start_game(self):
        """Start a new game."""
        self.state = GameState.PLAYING
        self.score = 0
        self.ghosts.clear()
        self.next_ghost_id = 0
        self.game_start_time = time.time()
        self.paused_duration = 0
        
        # Spawn initial ghosts
        for _ in range(self.initial_ghosts):
            self.spawn_ghost()
    
    def pause_game(self):
        """Pause the game."""
        if self.state == GameState.PLAYING:
            self.state = GameState.PAUSED
            self.pause_start_time = time.time()
    
    def resume_game(self):
        """Resume from pause."""
        if self.state == GameState.PAUSED:
            self.state = GameState.PLAYING
            self.paused_duration += time.time() - self.pause_start_time
    
    def spawn_ghost(self) -> Ghost:
        """Spawn a new ghost at a random position.
        
        Returns:
            The spawned Ghost object
        """
        # Find position away from container
        attempts = 0
        max_attempts = 50
        
        while attempts < max_attempts:
            x = random.randint(50, self.screen_width - 50)
            y = random.randint(50, self.screen_height - 50)
            
            # Check distance from container
            dx = x - self.container.x
            dy = y - self.container.y
            distance = (dx * dx + dy * dy) ** 0.5
            
            if distance > self.min_spawn_distance_from_container:
                break
            
            attempts += 1
        
        ghost = Ghost(x, y, self.next_ghost_id)
        self.next_ghost_id += 1
        self.ghosts.append(ghost)
        return ghost
    
    def update(self, delta_time: float):
        """Update game state.
        
        Args:
            delta_time: Time since last frame in seconds
        """
        if self.state != GameState.PLAYING:
            return
        
        # Update container
        self.container.update(delta_time)
        
        # Update ghosts
        for ghost in self.ghosts:
            ghost.update(delta_time, self.screen_width, self.screen_height)
        
        # Remove dead ghosts
        self.ghosts = [g for g in self.ghosts if g.alive]
        
        # Spawn new ghosts if needed
        active_ghosts = len([g for g in self.ghosts if not g.is_owned()])
        if active_ghosts < self.max_ghosts and len(self.ghosts) < self.max_ghosts:
            self.spawn_ghost()
        
        # Check win/lose conditions
        if self.score >= self.collection_target:
            self.state = GameState.VICTORY
        elif self.get_remaining_time() <= 0:
            self.state = GameState.GAME_OVER
    
    def collect_ghost(self, ghost: Ghost) -> bool:
        """Collect a ghost into the container.
        
        Args:
            ghost: Ghost to collect
            
        Returns:
            True if collection was successful
        """
        if not ghost.alive or not ghost.is_owned():
            return False
        
        # Check if ghost is in container
        ghost_pos = ghost.get_position()
        if self.container.is_inside_capture_area(*ghost_pos):
            ghost.collect()
            self.score += 1
            self.container.on_ghost_collected()
            return True
        else:
            # Failed collection - release ghost
            ghost.set_owner(None)
            return False
    
    def get_elapsed_time(self) -> float:
        """Get elapsed game time in seconds.
        
        Returns:
            Elapsed time excluding pauses
        """
        if self.state == GameState.PLAYING:
            return time.time() - self.game_start_time - self.paused_duration
        elif self.state == GameState.PAUSED:
            return self.pause_start_time - self.game_start_time - self.paused_duration
        else:
            return 0
    
    def get_remaining_time(self) -> int:
        """Get remaining game time in seconds.
        
        Returns:
            Remaining time (0 if game over)
        """
        elapsed = self.get_elapsed_time()
        remaining = max(0, self.game_duration - elapsed)
        return int(remaining)
    
    def is_game_over(self) -> bool:
        """Check if game is over.
        
        Returns:
            True if game ended (victory or time out)
        """
        return self.state in (GameState.VICTORY, GameState.GAME_OVER)
    
    def get_active_ghosts(self) -> List[Ghost]:
        """Get list of active (alive and not owned) ghosts.
        
        Returns:
            List of active ghosts
        """
        return [g for g in self.ghosts if g.alive and not g.is_owned()]
