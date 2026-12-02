"""Rendering for game ghosts."""

import pygame
import math


def draw_ghost(surface: pygame.Surface, ghost):
    """Draw a ghost on the surface with enhanced visuals.
    
    Args:
        surface: Pygame surface to draw on
        ghost: Ghost object to render
    """
    if not ghost.alive:
        return
    
    pos = ghost.get_position()
    
    # Create semi-transparent surface for ghost
    ghost_surf = pygame.Surface((ghost.size * 3, ghost.size * 3), pygame.SRCALPHA)
    center = (ghost.size * 1.5, ghost.size * 1.5)
    
    # Draw outer glow (larger, more transparent)
    if not ghost.is_owned():
        glow_pulse = abs(math.sin(ghost.float_offset * 2)) * 0.3 + 0.7
        glow_size = int(ghost.size * 1.3 * glow_pulse)
        pygame.draw.circle(
            ghost_surf,
            (*ghost.color, 30),
            (int(center[0]), int(center[1])),
            glow_size
        )
    
    # Draw middle glow
    pygame.draw.circle(
        ghost_surf,
        (*ghost.color, 80),
        (int(center[0]), int(center[1])),
        int(ghost.size * 1.1)
    )
    
    # Draw ghost body with alpha
    color_with_alpha = (*ghost.color, ghost.alpha)
    pygame.draw.circle(ghost_surf, color_with_alpha, (int(center[0]), int(center[1])), ghost.size)
    
    # Draw eyes with slight animation
    eye_offset_x = ghost.size // 3
    eye_offset_y = ghost.size // 4
    eye_size = ghost.size // 5
    
    # Blink animation
    blink = math.sin(ghost.spawn_time * 3) > 0.95
    eye_height = eye_size if not blink else eye_size // 3
    
    # Left eye
    pygame.draw.ellipse(
        ghost_surf,
        (0, 0, 0, 255),
        (int(center[0] - eye_offset_x - eye_size), 
         int(center[1] - eye_offset_y - eye_height),
         eye_size * 2, eye_height * 2)
    )
    
    # Right eye
    pygame.draw.ellipse(
        ghost_surf,
        (0, 0, 0, 255),
        (int(center[0] + eye_offset_x - eye_size),
         int(center[1] - eye_offset_y - eye_height),
         eye_size * 2, eye_height * 2)
    )
    
    # Draw mouth (small curve)
    if not blink:
        mouth_width = ghost.size // 2
        mouth_points = []
        for i in range(5):
            x = center[0] - mouth_width // 2 + (mouth_width * i // 4)
            y = center[1] + eye_offset_y + math.sin(i * 0.5) * 2
            mouth_points.append((int(x), int(y)))
        
        if len(mouth_points) > 1:
            pygame.draw.lines(ghost_surf, (0, 0, 0, 200), False, mouth_points, 2)
    
    # Blit to main surface
    surface.blit(ghost_surf, (pos[0] - int(ghost.size * 1.5), pos[1] - int(ghost.size * 1.5)))
    
    # Draw ownership indicator if owned
    if ghost.is_owned():
        # Animated ring
        ring_size = ghost.size + 8 + abs(math.sin(ghost.float_offset * 4)) * 3
        pygame.draw.circle(surface, (255, 255, 100), pos, int(ring_size), 3)
        pygame.draw.circle(surface, (255, 200, 100), pos, int(ring_size) - 1, 1)
