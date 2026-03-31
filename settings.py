# Game settings and themes
import os

DATA_DIR = "data"
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)
    
LEADERBOARD_FILE = os.path.join(DATA_DIR, "leaderboard.json")

THEMES = {
    "dark": {
        "bg": (0.05, 0.05, 0.05, 1),
        "text": (1, 1, 1, 1),
        "player": (0, 1, 0, 1),
        "enemy": (1, 1, 0, 1),
        "food": (1, 0, 0, 1),
        "reward": (0, 1, 1, 1),
        "obstacle": (1, 1, 1, 1),
        "btn_bg": (0.2, 0.2, 0.2, 1)
    },
    "light": {
        "bg": (0.95, 0.95, 0.95, 1),
        "text": (0, 0, 0, 1),
        "player": (0, 0.6, 0, 1),
        "enemy": (0.8, 0.6, 0, 1),
        "food": (0.8, 0, 0, 1),
        "reward": (0, 0.6, 0.8, 1),
        "obstacle": (0.4, 0.4, 0.4, 1),
        "btn_bg": (0.8, 0.8, 0.8, 1)
    }
}

DIFFICULTIES = {
    "Easy": {"speed": 0.2, "obstacles": 10},
    "Medium": {"speed": 0.12, "obstacles": 20},
    "Hard": {"speed": 0.06, "obstacles": 35}
}

current_theme = "dark"
current_difficulty = "Medium"
