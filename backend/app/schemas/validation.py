import re
import math
from datetime import date


class ValidationError(ValueError):
    pass


def required_text(payload, field, label=None, maximum=200):
    value = payload.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{label or field.replace('_', ' ').title()} is required.")
    value = value.strip()
    if len(value) > maximum:
        raise ValidationError(f"{label or field.replace('_', ' ').title()} must be {maximum} characters or fewer.")
    return value


def optional_text(payload, field, maximum=200):
    value = payload.get(field, "")
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValidationError(f"{field.replace('_', ' ').title()} must be text.")
    value = value.strip()
    if len(value) > maximum:
        raise ValidationError(f"{field.replace('_', ' ').title()} must be {maximum} characters or fewer.")
    return value


def number(payload, field, minimum=0):
    value = payload.get(field)
    if isinstance(value, bool):
        raise ValidationError(f"{field.replace('_', ' ').title()} must be a number.")
    try:
        result = float(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{field.replace('_', ' ').title()} must be a number.") from None
    if not math.isfinite(result):
        raise ValidationError(f"{field.replace('_', ' ').title()} must be a finite number.")
    if result < minimum:
        raise ValidationError(f"{field.replace('_', ' ').title()} must be at least {minimum}.")
    return round(result, 2)


def integer(payload, field, minimum=0):
    value = payload.get(field)
    if isinstance(value, bool):
        raise ValidationError(f"{field.replace('_', ' ').title()} must be a whole number.")
    try:
        result = int(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{field.replace('_', ' ').title()} must be a whole number.") from None
    if str(value).strip() not in (str(result), f"{result}.0"):
        raise ValidationError(f"{field.replace('_', ' ').title()} must be a whole number.")
    if result < minimum:
        raise ValidationError(f"{field.replace('_', ' ').title()} must be at least {minimum}.")
    return result


def email_address(value):
    if (not isinstance(value, str) or len(value) > 200
            or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value.strip())):
        raise ValidationError("Enter a valid email address.")
    return value.strip().lower()


def iso_date(value, field):
    if not isinstance(value, str):
        raise ValidationError(f"{field} must use YYYY-MM-DD format.")
    try:
        return date.fromisoformat(value).isoformat()
    except ValueError:
        raise ValidationError(f"{field} must use YYYY-MM-DD format.") from None
