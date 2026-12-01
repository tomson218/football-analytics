"""
reporting.py — Console and JSON output shared by the ML scripts.
"""
import json


def print_header(title, width):
    """Print a title between two lines.

    Args:
        title: Title text.
        width: Width of the lines in characters.
    """
    print('=' * width)
    print(title)
    print('=' * width)


def save_json(data, path):
    """Save data to a JSON file.

    Args:
        data: Data to save.
        path: Path of the file.
    """
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
