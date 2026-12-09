# highscore.py
import json
import os

SCORE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "highscores.json")


def load_highscores():
    if not os.path.exists(SCORE_FILE):
        return []
    try:
        with open(SCORE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                return data
            return []
    except Exception:
        return []


def save_highscore(score, wave):
    scores = load_highscores()
    scores.append({"score": int(score), "wave": int(wave)})
    scores.sort(key=lambda x: x["score"], reverse=True)
    scores = scores[:5]
    try:
        with open(SCORE_FILE, "w", encoding="utf-8") as f:
            json.dump(scores, f, indent=4)
    except Exception:
        pass
    return scores
