import json
from pathlib import Path

SETTINGS_FILE = Path("config.json")

DEFAULT_SETTINGS = {
    "base_url": "https://gigapower.api.vitruvi.cc",
    "token": "",
    "retry_count": 3,
    "move_uploaded": False,
    "last_folder": ""
}


def load_settings():
    if not SETTINGS_FILE.exists():
        save_settings(DEFAULT_SETTINGS)
        return DEFAULT_SETTINGS.copy()

    try:
        data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        merged = DEFAULT_SETTINGS.copy()
        merged.update(data)
        return merged
    except Exception:
        return DEFAULT_SETTINGS.copy()


def save_settings(settings):
    SETTINGS_FILE.write_text(
        json.dumps(settings, indent=2),
        encoding="utf-8"
    )