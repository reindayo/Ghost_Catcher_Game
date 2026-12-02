import pygame
import os
from typing import Optional

class AudioManager:
    def __init__(self):
        pygame.mixer.init()
        self.sounds = {}
        
    def load_sound(self, name: str, filepath: str) -> bool:
        if not os.path.exists(filepath):
            return False
        
        try:
            self.sounds[name] = pygame.mixer.Sound(filepath)
            return True
        except:
            return False
    
    def play_sound(self, name: str):
        if name in self.sounds:
            self.sounds[name].play()
    
    def stop_all(self):
        pygame.mixer.stop()
