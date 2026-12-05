import re
import unicodedata

# Common filler words ignored when checking partial/surname matches.
# Prevents guesses like "the" or "fc" from matching dozens of titles/clubs.
STOPWORDS = {
    "a", "an", "and", "at", "by", "de", "del", "der", "di", "dj", "dr",
    "el", "fc", "cf", "sc", "for", "from", "in", "la", "las", "le", "les",
    "los", "mr", "ms", "of", "on", "or", "part", "saint", "st", "the", "to",
    "united", "city", "club", "movie", "show", "song", "jr", "sr", "ii", "iii",
}

# Short 1-2 character inputs that are valid answers or common country/artist aliases
SHORT_VALID_TOKENS = {"uk", "us", "v"}


def fold_accents(text: str) -> str:
    """
    Convert accented and special Latin letters into plain ASCII equivalents
    while preserving non-Latin scripts (e.g. Korean Hangul).

    Example: "Kylian Mbappé" -> "Kylian Mbappe", "Martin Ødegaard" -> "Martin Odegaard"
    """
    # NFKD does not decompose certain letters like ø, ł, ı, ß, æ, œ, so replace them first
    special_chars = {
        "ø": "o", "Ø": "O",
        "ł": "l", "Ł": "L",
        "ı": "i", "İ": "I",
        "ß": "ss",
        "æ": "ae", "Æ": "AE",
        "œ": "oe", "Œ": "OE",
    }
    for src, target in special_chars.items():
        text = text.replace(src, target)

    # Decompose accented characters and drop combining marks (accents/diacritics)
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def normalize_answer(text: str | None) -> str:
    """
    Normalize a raw answer or database title for reliable comparison.

    Steps:
        1. Fold accents and lowercase
        2. Replace "&" with "and"
        3. Replace punctuation/symbols with spaces
        4. Collapse repeated spaces into single spaces
    """
    if not text:
        return ""

    cleaned = fold_accents(str(text)).lower().strip()
    cleaned = cleaned.replace("&", " and ")

    # Keep letters/digits (including Unicode word characters) and spaces
    cleaned = re.sub(r"[^\w\s]", " ", cleaned, flags=re.UNICODE)
    cleaned = cleaned.replace("_", " ")
    cleaned = re.sub(r"\s+", " ", cleaned).strip()

    return cleaned


def tokenize_meaningful(normalized_text: str) -> list[str]:
    """
    Split normalized text into meaningful words, dropping filler stopwords.

    Falls back to all tokens if every word in the title happens to be a stopword
    (e.g. a movie titled "Up" or "It").
    """
    all_tokens = [tok for tok in normalized_text.split() if tok]
    meaningful = [tok for tok in all_tokens if tok not in STOPWORDS]
    return meaningful if meaningful else all_tokens


def is_query_too_generic(normalized_query: str) -> bool:
    """
    Reject inputs that are too short or contain only filler stopwords.

    Note: Empty string "" (Skip) is handled before this function is called.
    """
    if not normalized_query:
        return True

    if normalized_query in SHORT_VALID_TOKENS:
        return False

    if len(normalized_query) < 2:
        return True

    tokens = normalized_query.split()
    if all(tok in STOPWORDS for tok in tokens):
        return True

    return False