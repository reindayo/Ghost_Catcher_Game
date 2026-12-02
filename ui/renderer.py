import pygame
import cv2
import numpy as np
from typing import Optional
import config

class Renderer:
    def __init__(self, width: int, height: int):
        pygame.init()
        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Ghost Catcher Game")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.large_font = pygame.font.Font(None, 72)
        
    def draw_camera_frame(self, frame: Optional[np.ndarray]):
        if frame is None:
            return
        
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame_surface = pygame.surfarray.make_surface(frame_rgb.swapaxes(0, 1))
        
        scaled_surface = pygame.transform.scale(frame_surface, (self.width, self.height))
        self.screen.blit(scaled_surface, (0, 0))
    
    def draw_ui(self, score: int, time_remaining: int):
        score_text = self.font.render(f"Score: {score}", True, config.COLORS["white"])
        time_text = self.font.render(f"Time: {time_remaining}s", True, config.COLORS["white"])
        
        score_rect = score_text.get_rect(topleft=(10, 10))
        time_rect = time_text.get_rect(topright=(self.width - 10, 10))
        
        pygame.draw.rect(self.screen, config.COLORS["black"], score_rect.inflate(20, 10))
        pygame.draw.rect(self.screen, config.COLORS["black"], time_rect.inflate(20, 10))
        
        self.screen.blit(score_text, score_rect)
        self.screen.blit(time_text, time_rect)
    
    def draw_game_over(self, final_score: int):
        overlay = pygame.Surface((self.width, self.height))
        overlay.set_alpha(200)
        overlay.fill(config.COLORS["black"])
        self.screen.blit(overlay, (0, 0))
        
        game_over_text = self.large_font.render("GAME OVER", True, config.COLORS["white"])
        score_text = self.font.render(f"Final Score: {final_score}", True, config.COLORS["white"])
        restart_text = self.font.render("Press SPACE to restart or ESC to quit", True, config.COLORS["white"])
        
        game_over_rect = game_over_text.get_rect(center=(self.width // 2, self.height // 2 - 50))
        score_rect = score_text.get_rect(center=(self.width // 2, self.height // 2 + 20))
        restart_rect = restart_text.get_rect(center=(self.width // 2, self.height // 2 + 80))
        
        self.screen.blit(game_over_text, game_over_rect)
        self.screen.blit(score_text, score_rect)
        self.screen.blit(restart_text, restart_rect)
    
    def update_display(self):
        pygame.display.flip()
        self.clock.tick(config.FPS)
    
    def quit(self):
        pygame.quit()
