"""Rendering for game ghosts."""

import pygame
import math


def draw_ghost(surface: pygame.Surface, ghost):
    """Draw a ghost on the surface.
    
    Args:
        surface: Pygame surface to draw on
        ghost: Ghost object to render
    """
    if not ghost.alive:
        return
    
    pos = ghost.get_position()
    
    # Create semi-transparent surface for ghost
    ghost_surf = pygame.Surface((ghost.size * 2, ghost.size * 2), pygame.SRCALPHA)
    
    # Draw ghost body with alpha
    color_with_alpha = (*ghost.color, ghost.alpha)
    pygame.draw.circle(ghost_surf, color_with_alpha, (ghost.size, ghost.size), ghost.size)
    
    # Draw eyes
    eye_offset_x = ghost.size // 3
    eye_offset_y = ghost.size // 4
    eye_size = ghost.size // 5
    
    # Left eye
    pygame.draw.circle(
        ghost_surf,
        (0, 0, 0, 255),
        (ghost.size - eye_offset_x, ghost.size - eye_offset_y),
        eye_size
    )
    
    # Right eye
    pygame.draw.circle(
        ghost_surf,
        (0, 0, 0, 255),
        (ghost.size + eye_offset_x, ghost.size - eye_offset_y),
        eye_size
    )
    
    # Draw floating glow effect
    if not ghost.is_owned():
        glow_size = int(ghost.size + abs(math.sin(ghost.float_offset)) * 5)
        pygame.draw.circle(
            ghost_surf,
            (*ghost.color, 50),
            (ghost.size, ghost.size),
            glow_size,
            2
        )
    
    # Blit to main surface
    surface.blit(ghost_surf, (pos[0] - ghost.size, pos[1] - ghost.size))
    
    # Draw ownership indicator if owned
    if ghost.is_owned():
        pygame.draw.circle(surface, (255, 255, 0), pos, ghost.size + 5, 2)
