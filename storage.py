import json
import os
from settings import LEADERBOARD_FILE

def load_leaderboard():
    if not os.path.exists(LEADERBOARD_FILE):
        return []
    try:
        with open(LEADERBOARD_FILE, "r") as f:
            return json.load(f)
    except:
        return []

def save_score(name, score):
    board = load_leaderboard()
    board.append({"name": name, "score": score})
    board = sorted(board, key=lambda x: x['score'], reverse=True)[:10] # keep top 10
    with open(LEADERBOARD_FILE, "w") as f:
        json.dump(board, f)

def get_high_score():
    board = load_leaderboard()
    if board:
        return board[0]['score']
    return 0
