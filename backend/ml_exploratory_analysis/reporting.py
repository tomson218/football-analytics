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


def save_json(content, json_path):
    """Save data to a JSON file.

    Args:
        content: Data to save.
        json_path: Path of the file.
    """
    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(content, file, indent=2, ensure_ascii=False)
