from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
import re
from typing import Final


class PhoneValidationError(ValueError):
    """Ошибка валидации телефонного номера."""


@dataclass
class RegistrationValidator:
    _DATE_FORMAT: Final[str] = "%Y-%m-%d"

    def check_age(self, birth_date: str) -> bool:
        birth_date = birth_date.strip()
        if not birth_date:
            raise ValueError("Дата рождения не может быть пустой.")

        try:
            parsed_date: date = datetime.strptime(birth_date, self._DATE_FORMAT).date()
        except ValueError as exc:
            raise ValueError(f"Некорректный формат даты рождения: {birth_date!r}") from exc

        today: date = date.today()
        if parsed_date > today:
            raise ValueError("Дата рождения не может быть в будущем.")

        years: int = today.year - parsed_date.year
        has_had_birthday: bool = (today.month, today.day) >= (parsed_date.month, parsed_date.day)
        if not has_had_birthday:
            years -= 1

        return years >= 18

    def clean_phone(self, phone: str) -> str:
        digits: str = re.sub(r"\D", "", phone)

        if not digits:
            raise PhoneValidationError("Телефонный номер не может быть пустым.")

        if digits.startswith("8") and len(digits) == 11:
            digits = "7" + digits[1:]

        if not digits.startswith("7"):
            raise PhoneValidationError("Поддерживаются только российские номера.")

        if len(digits) != 11:
            raise PhoneValidationError("Неверная длина номера. Ожидается 11 цифр.")

        return f"+{digits}"
