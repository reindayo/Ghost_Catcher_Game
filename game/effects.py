"""Visual effects for game events."""

import pygame
import math
import random
from typing import List, Tuple


class Particle:
    """Single particle for effects."""
    
    def __init__(self, x: float, y: float, vx: float, vy: float, color: Tuple[int, int, int], lifetime: float):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.lifetime = lifetime
        self.age = 0
        self.size = random.uniform(2, 5)
    
    def update(self, delta_time: float) -> bool:
        """Update particle. Returns False when particle should be removed."""
        self.age += delta_time
        self.x += self.vx * 60 * delta_time
        self.y += self.vy * 60 * delta_time
        self.vy += 2 * delta_time  # Gravity
        return self.age < self.lifetime
    
    def draw(self, surface: pygame.Surface):
        """Draw the particle."""
        alpha = int(255 * (1 - self.age / self.lifetime))
        color = (*self.color, alpha)
        size = int(self.size * (1 - self.age / self.lifetime))
        if size > 0:
            surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(surf, color, (size, size), size)
            surface.blit(surf, (int(self.x - size), int(self.y - size)))


class ParticleSystem:
    """Manages particle effects."""
    
    def __init__(self):
        self.particles: List[Particle] = []
    
    def emit_collection_effect(self, x: int, y: int):
        """Emit particles for successful ghost collection."""
        colors = [
            (100, 255, 100),  # Green
            (100, 255, 255),  # Cyan
            (255, 255, 100),  # Yellow
            (255, 200, 100),  # Orange
        ]
        
        for _ in range(20):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 5)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            color = random.choice(colors)
            lifetime = random.uniform(0.5, 1.0)
            
            self.particles.append(Particle(x, y, vx, vy, color, lifetime))
    
    def emit_grab_effect(self, x: int, y: int):
        """Emit particles for grabbing a ghost."""
        colors = [(255, 255, 100), (255, 255, 200)]
        
        for _ in range(8):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(1, 3)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            color = random.choice(colors)
            lifetime = random.uniform(0.3, 0.6)
            
            self.particles.append(Particle(x, y, vx, vy, color, lifetime))
    
    def update(self, delta_time: float):
        """Update all particles."""
        self.particles = [p for p in self.particles if p.update(delta_time)]
    
    def draw(self, surface: pygame.Surface):
        """Draw all particles."""
        for particle in self.particles:
            particle.draw(surface)
    
    def clear(self):
        """Clear all particles."""
        self.particles.clear()


class GhostTrail:
    """Trail effect for ghosts being carried."""
    
    def __init__(self, max_points: int = 10):
        self.points: List[Tuple[int, int]] = []
        self.max_points = max_points
    
    def add_point(self, x: int, y: int):
        """Add a point to the trail."""
        self.points.append((x, y))
        if len(self.points) > self.max_points:
            self.points.pop(0)
    
    def draw(self, surface: pygame.Surface, color: Tuple[int, int, int]):
        """Draw the trail."""
        if len(self.points) < 2:
            return
        
        for i in range(len(self.points) - 1):
            alpha = int(255 * (i + 1) / len(self.points))
            thickness = int(3 * (i + 1) / len(self.points))
            
            if thickness > 0:
                start = self.points[i]
                end = self.points[i + 1]
                
                # Draw line with alpha
                surf = pygame.Surface((abs(end[0] - start[0]) + thickness * 2,
                                     abs(end[1] - start[1]) + thickness * 2),
                                    pygame.SRCALPHA)
                offset_x = min(start[0], end[0]) - thickness
                offset_y = min(start[1], end[1]) - thickness
                
                pygame.draw.line(surf,
                               (*color, alpha),
                               (start[0] - offset_x, start[1] - offset_y),
                               (end[0] - offset_x, end[1] - offset_y),
                               thickness)
                surface.blit(surf, (offset_x, offset_y))
    
    def clear(self):
        """Clear the trail."""
        self.points.clear()
