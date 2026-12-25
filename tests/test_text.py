from foldocs.text import excerpt, photo_title, slugify, split_date


def test_slugify():
    assert slugify("Één café, twee!") == "een-cafe-twee"
    assert slugify("???") == "item"
    assert slugify("Søren & Zoe\u0308_2 – ß") == "sren-zoe-2"  # as it always was, so no address changes
    assert slugify("Summer ☀️ 2026, 5 µm, 1️⃣ \u2126") == "summer-2026-5-m-1"  # nor for an emoji or a sign
    assert slugify("☀️") == "item"
    assert slugify("Notes\u3164") == "notes" and slugify("\u3164\u115f") == "item"  # letters that show as nothing


def test_a_title_in_another_script_has_an_address_of_its_own():
    assert slugify("Привет, мой мир!") == "привет-мой-мир"
    assert slugify("Καλημέρα") == "καλημέρα"
    assert slugify("東京の写真 2026") == "東京の写真-2026"
    assert slugify("हिन्दी में") == "हिन्दी-में"  # with its vowel signs
    assert slugify("한국어") == "한국어"
    assert slugify("мои\u0306") == "мой"  # a letter and its mark as the one letter they are
    assert len(slugify("𠀀" * 100).encode()) <= 255  # a folder's name on disk
    assert slugify("Ｆｕｌｌ ½ № 1") == "full-12-no-1"  # what has plain letters and digits takes those


def test_photo_title():
    assert photo_title("crosslab_day-1.jpeg") == "Crosslab day 1"
    assert photo_title("IMG_1234.HEIC") is None
    assert photo_title("PXL_20261006_140734.jpg") is None


def test_excerpt_cuts_on_a_word():
    assert excerpt("een twee drie", 9) == "een twee…"


def test_excerpt_prefers_a_whole_sentence():
    assert excerpt("Een twee drie. Vier vijf zes zeven acht.", 24) == "Een twee drie."


def test_a_date_opening_a_file_name_is_split_off():
    assert split_date("2026-08-26 Support de comeback") == ((2026, 8, 26), "Support de comeback")
    assert split_date("Support de comeback") == (None, "Support de comeback")
    assert photo_title("2026-01-16_sneeuw-in-de-stad.jpg") == "Sneeuw in de stad"
