import json
import os

SCORE_FILE = "highscores.json"


def load_highscores():
    if not os.path.exists(SCORE_FILE):
        return []
    try:
        with open(SCORE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def save_highscore(score, floor):
    scores = load_highscores()
    scores.append({"score": int(score), "floor": int(floor)})
    scores.sort(key=lambda x: x["score"], reverse=True)
    scores = scores[:5]
    try:
        with open(SCORE_FILE, "w", encoding="utf-8") as f:
            json.dump(scores, f, indent=4)
    except Exception:
        pass
    return scores