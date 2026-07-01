import re


def extract_structure_id(filename):
    match = re.search(r"(?<!\d)(\d{6})(?!\d)", filename)

    if not match:
        return None

    return match.group(1)