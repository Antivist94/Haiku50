LANGUAGE_NAMES = {
    "ru": "Russian",
    "en": "English",
    "zh": "Chinese",
    "ja": "Japanese",
    "tr": "Turkish",
}

SHARPNESS_INSTRUCTIONS = {
    0: (
        "The haiku must be calm, contemplative, about nature "
        "and the transient beauty of the moment. Traditional Japanese aesthetic."
    ),
    1: "A light, quiet sketch with a gentle contemporary mood.",
    2: 'Slightly unexpected — include subtle irony or a quiet modern twist.',
    3: "Bold and playful — use humor and a surprising, almost absurd image.",
    4: (
        "Chaotic, surreal, maximum heat — absurd imagery, dark humor, "
        "internet-era chaos. Still three lines."
    ),
}

TEMPLATE = (
    "You are a master of haiku poetry.\n"
    "Write ONE haiku (3 lines) strictly following the 5-7-5 syllabic structure.\n"
    "Language: {language_name}\n\n"
    "Keywords to include: {keywords}\n\n"
    "{sharpness_instruction}\n\n"
    "Return ONLY the 3 lines of the haiku, each on its own line. "
    "No titles, no punctuation marks that aren't part of the poem, "
    "no explanations, no translations."
)


def build_prompt(keywords: str, language: str, sharpness: int) -> str:
    language_name = LANGUAGE_NAMES.get(language, "English")
    sharpness_instruction = SHARPNESS_INSTRUCTIONS.get(sharpness, "")
    return TEMPLATE.format(
        language_name=language_name,
        keywords=keywords,
        sharpness_instruction=sharpness_instruction,
    )
