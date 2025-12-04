from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Optional

from behave import given, when, then
from behave.runner import Context

from validator import RegistrationValidator, PhoneValidationError


@dataclass
class RegistrationState:
    birth_date: Optional[str] = None
    phone: Optional[str] = None
    age_result: Optional[bool] = None
    cleaned_phone: Optional[str] = None
    error: Optional[Exception] = None


@given("a registration validator")
def step_given_validator(context: Context) -> None:
    context.validator = RegistrationValidator()
    context.state = RegistrationState()


@given('user birth date is "{birth_date}"')
def step_given_birth_date(context: Context, birth_date: str) -> None:
    context.state.birth_date = birth_date


@given("user birth date is exactly 18 years ago from today")
def step_given_birth_date_18_years_ago(context: Context) -> None:
    today: date = date.today()
    # Пытаемся просто вычесть 18 лет. Для случаев 29 февраля делаем упрощённый fallback.
    try:
        birth: date = today.replace(year=today.year - 18)
    except ValueError:
        # Например, если сегодня 29 февраля невисокосного года — берём 28 февраля.
        birth = today.replace(year=today.year - 18, month=2, day=28)
    context.state.birth_date = birth.isoformat()


@given('user phone number is "{phone}"')
def step_given_phone(context: Context, phone: str) -> None:
    context.state.phone = phone


@when("I validate age")
def step_when_validate_age(context: Context) -> None:
    assert context.state.birth_date is not None, "Birth date must be set before validating age."
    try:
        context.state.age_result = context.validator.check_age(context.state.birth_date)
        context.state.error = None
    except Exception as exc:
        context.state.age_result = None
        context.state.error = exc


@when("I clean the phone")
def step_when_clean_phone(context: Context) -> None:
    assert context.state.phone is not None, "Phone must be set before cleaning."
    try:
        context.state.cleaned_phone = context.validator.clean_phone(context.state.phone)
        context.state.error = None
    except Exception as exc:
        context.state.cleaned_phone = None
        context.state.error = exc


@when("I try to clean the phone")
def step_when_try_clean_phone(context: Context) -> None:
    # Вариант, когда мы ожидаем ошибку (негативный сценарий).
    assert context.state.phone is not None, "Phone must be set before cleaning."
    try:
        context.state.cleaned_phone = context.validator.clean_phone(context.state.phone)
        context.state.error = None
    except Exception as exc:
        context.state.cleaned_phone = None
        context.state.error = exc


@then('age check result should be "{expected}"')
def step_then_age_result(context: Context, expected: str) -> None:
    # expected приходит строкой "True"/"False"
    assert context.state.age_result is not None, "Age result is not set."
    assert str(context.state.age_result) == expected


@then('cleaned phone should be "{expected}"')
def step_then_cleaned_phone(context: Context, expected: str) -> None:
    assert context.state.cleaned_phone is not None, "Cleaned phone is not set."
    assert context.state.cleaned_phone == expected


@then("a phone validation error should be raised")
def step_then_phone_error(context: Context) -> None:
    assert context.state.error is not None, "Expected an error, but none was raised."
    assert isinstance(context.state.error, PhoneValidationError), (
        f"Expected PhoneValidationError, got {type(context.state.error).__name__}"
    )
