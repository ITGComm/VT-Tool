from pathlib import Path
from datetime import datetime
import traceback

LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)


def _log_file():
    return LOG_DIR / f"{datetime.now().strftime('%Y-%m-%d')}.log"


def write_log(message, level="INFO"):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    text = f"[{timestamp}] [{level}] {message}"

    with open(_log_file(), "a", encoding="utf-8") as f:
        f.write(text + "\n")

    return text


def info(message):
    return write_log(message, "INFO")


def warning(message):
    return write_log(message, "WARNING")


def error(message):
    return write_log(message, "ERROR")


def exception(message):
    log_text = error(message)
    with open(_log_file(), "a", encoding="utf-8") as f:
        f.write(traceback.format_exc() + "\n")
    return log_text