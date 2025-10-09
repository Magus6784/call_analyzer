# file: text_utils.py
import re
import os

def load_and_clean_text(file_path: str) -> str:
    """
    Load text from a .txt file and clean it from unwanted characters.

    Args:
        file_path (str): path to the text file.

    Returns:
        str: cleaned text.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    # Read file
    with open(file_path, "r", encoding="utf-8") as f:
        text = f.read()

    # Clean text: keep English and Ukrainian characters only
    text = re.sub(r"[^\x20-\x7EіІїЇєЄ’‘”“\".,;!?…\-\s]", " ", text)  # remove unwanted symbols
    text = re.sub(r"\s+", " ", text)  # multiple spaces and line breaks
    text = text.strip()  # remove leading/trailing spaces

    return text
