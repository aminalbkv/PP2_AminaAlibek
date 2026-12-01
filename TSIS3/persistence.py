import json
from pathlib import Path

BASE_DIR = Path(__file__).parent

SETTINGS_FILE = BASE_DIR / "settings.json"
LEADERBOARD_FILE = BASE_DIR / "leaderboard.json"

DEFAULT_SETTINGS = {
    "sound": True,
    "car_color": "Blue",
    "difficulty": "Normal"
}


def load_json(path, default):
    try:
        with open(path, "r") as file:
            return json.load(file)
    except (OSError, ValueError):
        return default


def save_json(path, data):
    with open(path, "w") as file:
        json.dump(data, file, indent=4)


def load_settings():
    data = load_json(SETTINGS_FILE, {})
    return {**DEFAULT_SETTINGS, **data}


def save_settings(settings):
    save_json(SETTINGS_FILE, settings)


def load_leaderboard():
    return load_json(LEADERBOARD_FILE, [])


def save_score(name, score, distance):
    records = load_leaderboard()

    records.append({
        "name": name,
        "score": int(score),
        "distance": int(distance)
    })

    records.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    records = records[:10]

    save_json(LEADERBOARD_FILE, records)