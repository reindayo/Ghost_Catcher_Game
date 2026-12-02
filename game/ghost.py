"""Ghost entity for the game.

Represents a floating ghost object that can be caught and collected.
"""

import random
import math
import time
from typing import Tuple, Optional


class Ghost:
    """A floating ghost entity that moves around the screen."""
    
    def __init__(self, x: float, y: float, ghost_id: int):
        """Initialize a ghost.
        
        Args:
            x: Initial X position
            y: Initial Y position
            ghost_id: Unique identifier for this ghost
        """
        self.ghost_id = ghost_id
        self.x = x
        self.y = y
        self.size = random.randint(30, 50)
        
        # Movement
        self.speed = random.uniform(0.5, 2.0)
        self.direction = random.uniform(0, 2 * math.pi)
        self.float_offset = random.uniform(0, 2 * math.pi)
        self.float_speed = random.uniform(0.02, 0.05)
        
        # Visual
        self.color = random.choice([
            (255, 255, 255),      # White
            (200, 200, 255),      # Light blue
            (255, 200, 255),      # Light pink
            (200, 255, 200),      # Light green
            (255, 255, 200),      # Light yellow
        ])
        self.alpha = random.randint(180, 255)
        
        # State
        self.alive = True
        self.owned_by_hand_id: Optional[int] = None
        self.spawn_time = time.time()
        
    def update(self, delta_time: float, screen_width: int, screen_height: int):
        """Update ghost position and animation.
        
        Args:
            delta_time: Time since last frame in seconds
            screen_width: Screen width for boundaries
            screen_height: Screen height for boundaries
        """
        if not self.alive or self.owned_by_hand_id is not None:
            return
        
        # Update float animation
        self.float_offset += self.float_speed
        float_y = math.sin(self.float_offset) * 10
        
        # Update position
        dx = math.cos(self.direction) * self.speed * 60 * delta_time
        dy = math.sin(self.direction) * self.speed * 60 * delta_time
        
        self.x += dx
        self.y += dy + float_y * delta_time * 10
        
        # Bounce off boundaries
        if self.x - self.size < 0:
            self.x = self.size
            self.direction = math.pi - self.direction
        elif self.x + self.size > screen_width:
            self.x = screen_width - self.size
            self.direction = math.pi - self.direction
        
        if self.y - self.size < 0:
            self.y = self.size
            self.direction = -self.direction
        elif self.y + self.size > screen_height:
            self.y = screen_height - self.size
            self.direction = -self.direction
        
        # Normalize direction
        self.direction = self.direction % (2 * math.pi)
        
        # Random direction change
        if random.random() < 0.01:
            self.direction += random.uniform(-0.5, 0.5)
    
    def get_position(self) -> Tuple[int, int]:
        """Get current position.
        
        Returns:
            Tuple of (x, y) as integers
        """
        return (int(self.x), int(self.y))
    
    def distance_to(self, x: int, y: int) -> float:
        """Calculate distance to a point.
        
        Args:
            x: Target X coordinate
            y: Target Y coordinate
            
        Returns:
            Distance in pixels
        """
        dx = self.x - x
        dy = self.y - y
        return math.sqrt(dx * dx + dy * dy)
    
    def is_near(self, x: int, y: int, threshold: float) -> bool:
        """Check if position is within threshold distance.
        
        Args:
            x: Target X coordinate
            y: Target Y coordinate
            threshold: Distance threshold
            
        Returns:
            True if within threshold
        """
        return self.distance_to(x, y) < threshold
    
    def set_owner(self, hand_id: Optional[int]):
        """Set which hand owns this ghost.
        
        Args:
            hand_id: Hand ID that owns this ghost, or None for no owner
        """
        self.owned_by_hand_id = hand_id
    
    def is_owned(self) -> bool:
        """Check if ghost is owned by a hand.
        
        Returns:
            True if owned
        """
        return self.owned_by_hand_id is not None
    
    def collect(self):
        """Mark ghost as collected (remove from play)."""
        self.alive = False
        self.owned_by_hand_id = None
