"""Container for collecting ghosts.

The container is fixed in the center of the screen with a defined capture area.
"""

import pygame
from typing import Tuple


class Container:
    """Central magical container for collecting ghosts."""
    
    def __init__(self, x: int, y: int, size: int = 120):
        """Initialize container.
        
        Args:
            x: Center X position
            y: Center Y position
            size: Container diameter
        """
        self.x = x
        self.y = y
        self.size = size
        self.capture_radius = size // 2
        self.visual_radius = size // 2
        
        # Visual style
        self.color = (100, 200, 255, 200)  # Light blue
        self.rim_color = (50, 150, 255)
        self.glow_color = (150, 220, 255, 100)
        
        # Animation
        self.pulse_offset = 0
        self.collected_count = 0
        
    def update(self, delta_time: float):
        """Update container animation.
        
        Args:
            delta_time: Time since last frame in seconds
        """
        self.pulse_offset += delta_time * 2
    
    def get_position(self) -> Tuple[int, int]:
        """Get container center position.
        
        Returns:
            Tuple of (x, y)
        """
        return (self.x, self.y)
    
    def is_inside_capture_area(self, x: int, y: int) -> bool:
        """Check if position is inside capture area.
        
        Args:
            x: Target X coordinate
            y: Target Y coordinate
            
        Returns:
            True if position is inside capture area
        """
        dx = x - self.x
        dy = y - self.y
        distance = (dx * dx + dy * dy) ** 0.5
        return distance < self.capture_radius
    
    def draw(self, surface: pygame.Surface):
        """Draw container.
        
        Args:
            surface: Pygame surface to draw on
        """
        import math
        
        # Draw pulsing glow
        pulse = abs(math.sin(self.pulse_offset)) * 20 + 10
        glow_surf = pygame.Surface((self.size + pulse * 2, self.size + pulse * 2), pygame.SRCALPHA)
        pygame.draw.circle(
            glow_surf,
            self.glow_color,
            (self.visual_radius + pulse, self.visual_radius + pulse),
            self.visual_radius + pulse
        )
        surface.blit(
            glow_surf,
            (self.x - self.visual_radius - pulse, self.y - self.visual_radius - pulse)
        )
        
        # Draw main container body
        container_surf = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        pygame.draw.circle(
            container_surf,
            self.color,
            (self.visual_radius, self.visual_radius),
            self.visual_radius
        )
        surface.blit(container_surf, (self.x - self.visual_radius, self.y - self.visual_radius))
        
        # Draw rim
        pygame.draw.circle(
            surface,
            self.rim_color,
            (self.x, self.y),
            self.visual_radius,
            4
        )
        
        # Draw inner rim
        pygame.draw.circle(
            surface,
            self.rim_color,
            (self.x, self.y),
            self.visual_radius - 10,
            2
        )
    
    def on_ghost_collected(self):
        """Called when a ghost is collected."""
        self.collected_count += 1
