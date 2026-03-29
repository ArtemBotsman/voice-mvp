from recognition.services.parser import parse_recognition_result


TARGET_PHRASE_CASES = [
    {
        "phrase": "Зарегистрировать номер 12345678",
        "expected_command": "Зарегистрировать",
        "expected_identifier": "12345678",
    },
    {
        "phrase": "Начать обработку плавки AB12CD34",
        "expected_command": "Начать обработку",
        "expected_identifier": "AB12CD34",
    },
    {
        "phrase": "Отменить обработку трубы ZX90TY12",
        "expected_command": "Отменить обработку",
        "expected_identifier": "ZX90TY12",
    },
    {
        "phrase": "Отменить регистрацию номер 87654321",
        "expected_command": "Отменить регистрацию",
        "expected_identifier": "87654321",
    },
    {
        "phrase": "Завершить обработку код A1B2C3D4",
        "expected_command": "Завершить обработку",
        "expected_identifier": "A1B2C3D4",
    },
]


def run_demo_cases() -> list[dict]:
    results = []
    for case in TARGET_PHRASE_CASES:
        parsed = parse_recognition_result(case["phrase"])
        results.append(
            {
                "phrase": case["phrase"],
                "expected_command": case["expected_command"],
                "actual_command": parsed["extracted_command"],
                "expected_identifier": case["expected_identifier"],
                "actual_identifier": parsed["extracted_identifier"],
            }
        )
    return results
