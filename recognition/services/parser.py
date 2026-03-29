import difflib
import re


COMMANDS = [
    "Зарегистрировать",
    "Начать обработку",
    "Отменить обработку",
    "Отменить регистрацию",
    "Завершить обработку",
]

COMMAND_ALIASES = {
    "Зарегистрировать": [
        "зарегистрировать",
        "зарегестрировать",
        "регистрировать",
        "зарегистрируй",
    ],
    "Начать обработку": [
        "начать обработку",
        "начни обработку",
        "начать обработка",
        "начать обрабатку",
    ],
    "Отменить обработку": [
        "отменить обработку",
        "отмена обработки",
        "отмени обработку",
    ],
    "Отменить регистрацию": [
        "отменить регистрацию",
        "отмена регистрации",
        "отмени регистрацию",
    ],
    "Завершить обработку": [
        "завершить обработку",
        "заверши обработку",
        "закончить обработку",
    ],
}

COMMON_REPLACEMENTS = [
    (r"\bзарег[ие]стр\w*\b", "зарегистрировать"),
    (r"\bрегистрир\w*\b", "зарегистрировать"),
    (r"\bнача[тл]\w*\b", "начать"),
    (r"\bотмен[аи]\w*\b", "отменить"),
    (r"\bзаверш\w*\b", "завершить"),
    (r"\bобработк[ауыо]?\b", "обработку"),
    (r"\bрегистрац[иыяю]\b", "регистрацию"),
]

CONTEXT_WORDS = ("номер", "плавки", "трубы", "труба", "код", "идентификатор")
SOFT_CONTEXT_WORDS = {
    "номер",
    "плавки",
    "трубы",
    "труба",
    "код",
    "идентификатор",
    "это",
    "равно",
    "двоеточие",
}

SPOKEN_DIGIT_MAP = {
    "ноль": "0",
    "один": "1",
    "два": "2",
    "три": "3",
    "четыре": "4",
    "пять": "5",
    "шесть": "6",
    "семь": "7",
    "восемь": "8",
    "девять": "9",
}

SPOKEN_LETTER_MAP = {
    "эй": "A",
    "а": "A",
    "би": "B",
    "си": "C",
    "ди": "D",
    "и": "E",
    "эйч": "H",
    "икс": "X",
    "игрек": "Y",
    "зет": "Z",
    "зэ": "Z",
}

_NUMERIC_ID_RE = re.compile(r"\b\d{8}\b")
_NUMERIC_SPACED_RE = re.compile(r"(?<!\d)(?:\d[\s\-]*){8}(?!\d)")
_TOKEN_RE = re.compile(r"\b[A-Za-zА-Яа-я0-9\-]{5,24}\b")


def normalize_text(text: str) -> str:
    normalized = text.lower().replace("ё", "е")
    normalized = re.sub(r"[^a-zа-я0-9\-\s]", " ", normalized)
    for pattern, replacement in COMMON_REPLACEMENTS:
        normalized = re.sub(pattern, replacement, normalized)
    normalized = re.sub(r"\s+", " ", normalized)
    return normalized.strip()


def _fuzzy_command_match(normalized_text: str) -> str | None:
    tokens = normalized_text.split()
    if not tokens:
        return None

    best_score = 0.0
    best_command: str | None = None

    for command, aliases in COMMAND_ALIASES.items():
        for alias in aliases:
            alias_words = alias.split()
            size = len(alias_words)
            if len(tokens) < size:
                continue
            for i in range(len(tokens) - size + 1):
                phrase = " ".join(tokens[i : i + size])
                score = difflib.SequenceMatcher(None, phrase, alias).ratio()
                if score > best_score:
                    best_score = score
                    best_command = command

    return best_command if best_score >= 0.72 else None


def extract_command(normalized_text: str) -> str | None:
    """
    Detect command from fixed list with simple alias+fuzzy matching.
    """
    for command, aliases in COMMAND_ALIASES.items():
        for alias in aliases:
            if alias in normalized_text:
                return command
    return _fuzzy_command_match(normalized_text)


def _is_alphanumeric_code(token: str) -> bool:
    has_letter = bool(re.search(r"[A-Za-zА-Яа-я]", token))
    has_digit = bool(re.search(r"\d", token))
    return has_letter and has_digit


def _token_to_identifier_symbol(token: str) -> str | None:
    if token in SPOKEN_DIGIT_MAP:
        return SPOKEN_DIGIT_MAP[token]
    if token in SPOKEN_LETTER_MAP:
        return SPOKEN_LETTER_MAP[token]
    if re.fullmatch(r"\d", token):
        return token
    if re.fullmatch(r"[a-zA-Z]", token):
        return token.upper()
    if re.fullmatch(r"[a-zA-Z0-9]{2,24}", token):
        return token.upper()
    return None


def _extract_identifier_from_spoken_sequence(area: str) -> str | None:
    tokens = area.split()
    if not tokens:
        return None

    candidates: list[str] = []
    current_parts: list[str] = []

    for token in tokens:
        if token in SOFT_CONTEXT_WORDS:
            continue

        symbol = _token_to_identifier_symbol(token)
        if symbol:
            current_parts.append(symbol)
        else:
            if current_parts:
                candidates.append("".join(current_parts))
                current_parts = []

    if current_parts:
        candidates.append("".join(current_parts))

    # Priority 1: exact 8-digit sequence.
    for candidate in candidates:
        if re.fullmatch(r"\d{8}", candidate):
            return candidate

    # Priority 2: compact alphanumeric code.
    for candidate in candidates:
        if 4 <= len(candidate) <= 24 and re.search(r"[A-Z]", candidate) and re.search(r"\d", candidate):
            return candidate

    # Priority 3: long numeric candidate (take first 8 digits).
    for candidate in candidates:
        if re.fullmatch(r"\d{9,}", candidate):
            return candidate[:8]

    return None


def _extract_identifier_from_area(area: str) -> str | None:
    spoken_identifier = _extract_identifier_from_spoken_sequence(area)
    if spoken_identifier:
        return spoken_identifier

    direct_numeric = _NUMERIC_ID_RE.search(area)
    if direct_numeric:
        return direct_numeric.group(0)

    for match in _NUMERIC_SPACED_RE.findall(area):
        digits = re.sub(r"\D", "", match)
        if len(digits) == 8:
            return digits

    for token in _TOKEN_RE.findall(area):
        if _is_alphanumeric_code(token):
            return token.upper()

    return None


def extract_identifier(normalized_text: str, command: str | None) -> str | None:
    """
    Detect 8-digit numeric or alphanumeric identifiers.
    Prioritizes command area and domain context words.
    """
    search_areas: list[str] = []

    if command:
        cmd_text = command.lower()
        idx = normalized_text.find(cmd_text)
        if idx != -1:
            search_areas.append(normalized_text[idx + len(cmd_text) :].strip())

    for context_word in CONTEXT_WORDS:
        idx = normalized_text.find(context_word)
        if idx != -1:
            search_areas.append(normalized_text[idx + len(context_word) :].strip())

    search_areas.append(normalized_text)

    for area in search_areas:
        identifier = _extract_identifier_from_area(area)
        if identifier:
            return identifier
    return None


def parse_recognition_result(recognized_text: str) -> dict:
    normalized = normalize_text(recognized_text)
    command = extract_command(normalized)
    identifier = extract_identifier(normalized, command)
    return {
        "recognized_text": recognized_text.strip(),
        "normalized_text": normalized,
        "extracted_command": command,
        "extracted_identifier": identifier,
    }


SPOKEN_IDENTIFIER_DEMO_CASES = [
    "зарегистрировать один два три четыре пять шесть семь восемь",
    "начать обработку эй би один два си ди три четыре",
    "отменить обработку зэ икс девять ноль игрек один два",
    "отменить регистрацию восемь семь шесть пять четыре три два один",
    "завершить обработку и один би два си три ди четыре",
]


def run_spoken_identifier_demo_cases() -> list[dict]:
    results: list[dict] = []
    for phrase in SPOKEN_IDENTIFIER_DEMO_CASES:
        parsed = parse_recognition_result(phrase)
        results.append(
            {
                "spoken_phrase": phrase,
                "recognized_text": parsed["recognized_text"],
                "normalized_text": parsed["normalized_text"],
                "extracted_command": parsed["extracted_command"],
                "extracted_identifier": parsed["extracted_identifier"],
            }
        )
    return results
