from pathlib import Path

def is_enabled():
    try:
        return Path("settings.txt").read_text().strip().lower() == "true"
    except FileNotFoundError:
        return False