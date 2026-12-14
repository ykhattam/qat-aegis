"""Edge PII redaction for Qat-Aegis telemetry batches."""

from __future__ import annotations

import re
from collections.abc import Mapping
from typing import Any

EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
SSN = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
PHONE = re.compile(r"(?<!\d)(?:\+\d{1,3}[- ]?)?01\d{9}(?!\d)")
CARD = re.compile(r"\b(?:\d[ -]?){13,19}\b")
EGYPT_RIN = re.compile(r"\b\d{9}\b")
EGYPT_NATIONAL_ID = re.compile(r"\b\d{14}\b")
FIELDS = {
    "password", "passwd", "secret", "token", "api_key", "apikey",
    "access_token", "authorization", "email", "phone", "mobile", "ssn",
    "national_id", "card", "card_number", "iban", "cvv",
}


def luhn(value: str) -> bool:
    digits = [int(ch) for ch in value if ch.isdigit()]
    if not 13 <= len(digits) <= 19:
        return False
    total = 0
    for index, digit in enumerate(reversed(digits)):
        if index % 2:
            digit *= 2
            if digit > 9:
                digit -= 9
        total += digit
    return total % 10 == 0


def redact_text(text: str) -> str:
    """Replace PII patterns with explicit tags; never emit the raw value."""
    text = EMAIL.sub("[REDACTED:email]", text)
    text = SSN.sub("[REDACTED:ssn]", text)
    text = PHONE.sub("[REDACTED:phone]", text)

    def card_sub(match: re.Match[str]) -> str:
        return "[REDACTED:card]" if luhn(match.group(0)) else match.group(0)

    text = CARD.sub(card_sub, text)
    text = EGYPT_NATIONAL_ID.sub("[REDACTED:national_id]", text)
    return EGYPT_RIN.sub("[REDACTED:rin]", text)


def redact_event(event: Any) -> Any:
    """Recursively redact sensitive field names and string values."""
    if isinstance(event, Mapping):
        cleaned: dict[str, Any] = {}
        for key, value in event.items():
            if str(key).lower() in FIELDS:
                cleaned[key] = "[REDACTED:field]"
            else:
                cleaned[key] = redact_event(value)
        return cleaned
    if isinstance(event, str):
        return redact_text(event)
    if isinstance(event, list):
        return [redact_event(item) for item in event]
    return event
