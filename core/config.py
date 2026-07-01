import json
from pathlib import Path

def load_config():
    return json.loads(Path("config.json").read_text())
