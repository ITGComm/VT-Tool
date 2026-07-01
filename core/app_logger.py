from pathlib import Path
from datetime import datetime

LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)


def log_to_file(message):
    timestamp = datetime.now().strftime("%H:%M:%S")
    text = f"[{timestamp}] {message}"

    log_file = LOG_DIR / f"{datetime.now().strftime('%Y-%m-%d')}.log"

    with open(log_file, "a", encoding="utf-8") as f:
        f.write(text + "\n")

    return text