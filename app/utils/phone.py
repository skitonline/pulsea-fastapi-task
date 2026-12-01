import re

_PHONE_RE = re.compile(r"^(?:\+7|7|8)(\d{10})$")

def normalize_phone(value: str) -> str:
    match = _PHONE_RE.fullmatch(value)
    if not match:
        raise ValueError("Некорректный номер телефона.")
    return "+7" + match.group(1)
