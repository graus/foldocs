"""Small text helpers: slugs, titles, excerpts."""

import re
import unicodedata
from pathlib import PurePath

# A date opening a file name ("2026-08-26 Titel") sets its publication date.
DATE_PREFIX = re.compile(r"^(\d{4})-(\d{2})-(\d{2})[\s._-]+")

# A number opening a name ("01 Projecten") sets the order of a folder or file and is not shown.
NUMBER_PREFIX = re.compile(r"^(\d+)[\s._-]+")

# File names cameras and phones generate, which make poor titles.
CAMERA_NAME = re.compile(r"^(img|dsc|dscn|dscf|pxl|mvimg|photo|image|screenshot)[\W_]*\d", re.IGNORECASE)


def ucfirst(text: str) -> str:
    """The first letter in capitals, the rest as written ("iPhone tips" stays as it is but for the i)."""
    return text[:1].upper() + text[1:]


SLUG_LENGTH, SLUG_BYTES = 80, 240  # a slug names a folder on disk, which takes 255 bytes at most


def slugify(text: str, fallback: str = "item") -> str:
    """A name as part of an address: its letters and digits, with - between its words. A Latin
    letter loses its accent (é is e); a letter of another script (Greek, Cyrillic, Chinese) stays
    as it is, or a title in one would have no address of its own."""
    # A symbol first, as its plain letters or nothing: put together below, an ohm sign is a Greek letter.
    text = "".join(_plain(char) if SYMBOLS[0] <= ord(char) < SYMBOLS[1] else char for char in text)
    chars, other = [], False  # `other`: whether the last one kept was of another script
    for char in unicodedata.normalize("NFC", text):
        plain = _plain(char)
        # A mark only on such a letter (a vowel sign in Hindi): alone or on an emoji, it is nothing to read.
        other = not plain and _other_script(char) and (other or not unicodedata.category(char).startswith("M"))
        chars.append(plain or (char if other else ""))
    slug = re.sub(r"[\x00-\x7f]+", lambda m: re.sub(r"[^a-z0-9]+", "-", m[0]), "".join(chars).lower()).strip("-")
    slug = unicodedata.normalize("NFC", slug)[:SLUG_LENGTH]  # what was left out can have stood between a letter's parts
    while len(slug.encode()) > SLUG_BYTES:
        slug = slug[:-1]
    return slug.rstrip("-") or fallback


def _plain(char: str) -> str:
    """A character as plain letters and digits: é as e, ½ as 12; nothing if it has none."""
    return unicodedata.normalize("NFKD", char).encode("ascii", "ignore").decode()


SYMBOLS = (0x2000, 0x2C00)  # punctuation and symbols, some of which count as letters (ℵ)


def _symbol(char: str) -> bool:
    """A sign among the Latin letters (µ), or punctuation or a symbol."""
    return not char.isascii() and (ord(char) < 0x370 or SYMBOLS[0] <= ord(char) < SYMBOLS[1])


def _other_script(char: str) -> bool:
    """A letter or digit of a script that is not the Latin one, or a mark that is part of one. Not a
    symbol, a phonetic sign (ʼ), a mark that only picks how a character looks or a letter that shows as
    nothing (Korean's fillers): those were never in an address, and stay out."""
    name = unicodedata.name(char, "")
    if (
        _symbol(char)
        or not name
        or name.startswith(("LATIN", "COMBINING", "MODIFIER"))
        or "VARIATION SELECTOR" in name
        or "FILLER" in name
    ):
        return False
    category = unicodedata.category(char)
    return category[0] in "LM" or category == "Nd"


def split_date(name: str) -> tuple[tuple[int, int, int] | None, str]:
    """The (year, month, day) a file name opens with, if any, and the name without it."""
    m = DATE_PREFIX.match(name)
    if not m:
        return None, name
    return (int(m[1]), int(m[2]), int(m[3])), name[m.end() :]


def split_number(name: str) -> tuple[int | None, str]:
    """The number a name opens with, if any, and the name without it."""
    m = NUMBER_PREFIX.match(name)
    return (int(m[1]), name[m.end() :]) if m else (None, name)


def display_name(name: str) -> str:
    """A file or folder name as shown: without a date or number prefix."""
    return split_number(split_date(name)[1])[1]


def photo_title(filename: str) -> str | None:
    """A title from an image's file name, or None for camera-generated names."""
    stem = PurePath(display_name(filename)).stem
    if CAMERA_NAME.match(stem) or not re.search(r"[A-Za-z]", stem):
        return None
    return ucfirst(re.sub(r"[_-]+", " ", stem).strip())


def plain(tag) -> str:
    """An HTML element's text as one line. Its pieces are joined as they are, so "*site*," stays
    "site," (not "site ,"); a line break counts as a space."""
    parts = [
        " " if getattr(piece, "name", None) == "br" else piece
        for piece in tag.descendants
        if isinstance(piece, str) or getattr(piece, "name", None) == "br"
    ]
    return " ".join("".join(parts).split())


def excerpt(text: str, length: int = 220) -> str:
    text = " ".join(text.split())
    if len(text) <= length:
        return text
    cut = text[:length]
    # End on a whole sentence when one ends in the second half; else on a word.
    end = max(cut.rfind(". "), cut.rfind("! "), cut.rfind("? "))
    if end > length // 2:
        return cut[: end + 1]
    return cut.rsplit(" ", 1)[0].rstrip(",.;:") + "…"
