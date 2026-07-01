import re


def extract_structure_id(filename):
    match = re.search(r"\d{6}", filename)

    if not match:
        return None

    return match.group(0)