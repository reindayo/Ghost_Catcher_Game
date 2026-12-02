import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
FPS = 60

CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480

ASSETS_DIR = os.path.join(BASE_DIR, "assets")
MODELS_DIR = os.path.join(ASSETS_DIR, "models")
GHOSTS_DIR = os.path.join(ASSETS_DIR, "ghosts")
CONTAINER_DIR = os.path.join(ASSETS_DIR, "container")
BACKGROUNDS_DIR = os.path.join(ASSETS_DIR, "backgrounds")
SOUNDS_DIR = os.path.join(ASSETS_DIR, "sounds")
FONTS_DIR = os.path.join(ASSETS_DIR, "fonts")

HAND_DETECTION_CONFIDENCE = 0.5
HAND_TRACKING_CONFIDENCE = 0.5

# Pinch gesture thresholds (tuned for better responsiveness)
PINCH_THRESHOLD = 0.09
RELEASE_THRESHOLD = 0.14
GESTURE_STABILITY_FRAMES = 2

GHOST_SPAWN_INTERVAL = 3000
GHOST_SPEED_MIN = 1
GHOST_SPEED_MAX = 3
MAX_GHOSTS = 5

CONTAINER_OPEN_THRESHOLD = 0.3
CATCH_DISTANCE = 100

GAME_DURATION = 60

COLORS = {
    "white": (255, 255, 255),
    "black": (0, 0, 0),
    "red": (255, 0, 0),
    "green": (0, 255, 0),
    "blue": (0, 0, 255),
    "yellow": (255, 255, 0),
    "purple": (128, 0, 128),
}
