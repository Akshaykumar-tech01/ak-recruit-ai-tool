import re
import string
from utils.skill_extraction import STOP_WORDS


def clean_text(text):
    if not text:
        return ""

    text = text.lower()
    text = re.sub(r'\d+', '', text)
    text = text.translate(str.maketrans('', '', string.punctuation))

    tokens = [
        word for word in text.split()
        if word not in STOP_WORDS and word.isalpha() and len(word) > 2
    ]

    return " ".join(tokens)
