from pathlib import Path

IMAGE_EXTENSIONS = {
    ".jpg", ".jpeg", ".png",
    ".bmp", ".tif", ".tiff",
    ".webp", ".heic", ".heif"
}


def scan_photos(folder_path):
    folder = Path(folder_path)

    if not folder.exists():
        return []

    photos = []

    for file_path in folder.rglob("*"):
        if file_path.is_file() and file_path.suffix.lower() in IMAGE_EXTENSIONS:
            photos.append(file_path)

    return photos