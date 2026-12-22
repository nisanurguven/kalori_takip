from collections.abc import Sequence
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

FIELD_NAMES = {
    "age": "yaş",
    "sex": "cinsiyet",
    "weight_kg": "kilo",
    "height_cm": "boy",
    "activity_level": "aktivite seviyesi",
    "goal": "hedef",
    "grams": "gram",
    "food_id": "besin",
    "user_id": "kullanıcı",
    "date": "tarih",
    "meal_type": "öğün tipi",
}

LOCATION_PARTS = {"body", "query", "path", "header", "cookie"}

# Turkish ablative suffix (-dan/-den/-tan/-ten) follows the last spoken word of the number
UNIT_SUFFIXES = ["dan", "den", "den", "ten", "ten", "ten", "dan", "den", "den", "dan"]
TEN_SUFFIXES = ["", "dan", "den", "dan", "tan", "den", "tan", "ten", "den", "dan"]

INVALID_BODY = "İstek gövdesi geçersiz."


def _format_number(value: Any) -> str:
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return str(value).replace(".", ",")


def _ablative(number: str) -> str:
    digits = number.lstrip("-")
    if "," in digits:
        decimals = digits.split(",")[1].rstrip("0")
        if decimals:
            return f"{number}'{UNIT_SUFFIXES[int(decimals[-1])]}"
        digits = digits.split(",")[0]
    if not digits.isdigit() or int(digits) == 0:
        return f"{number}'dan"
    stripped = digits.rstrip("0")
    zeros = len(digits) - len(stripped)
    last = int(stripped[-1])
    if zeros == 0:
        suffix = UNIT_SUFFIXES[last]
    elif zeros == 1:
        suffix = TEN_SUFFIXES[last]
    elif zeros < 6:
        suffix = "den"  # yüz, bin
    else:
        suffix = "dan"  # milyon, milyar
    return f"{number}'{suffix}"


def _field_label(loc: Sequence[Any]) -> str | None:
    names = [part for part in loc if isinstance(part, str) and part not in LOCATION_PARTS]
    if not names:
        return None
    return FIELD_NAMES.get(names[-1], names[-1])


def _message(error: dict[str, Any]) -> str:
    kind = error.get("type", "")
    ctx = error.get("ctx") or {}
    if kind == "json_invalid":
        return "İstek gövdesi geçerli bir JSON değil."

    field = _field_label(error.get("loc", ()))
    if field is None:
        return INVALID_BODY

    if kind == "missing":
        return f"{field} alanı zorunludur."
    if kind == "extra_forbidden":
        return f"{field} alanı tanınmıyor."
    if kind == "greater_than":
        return f"{field} {_ablative(_format_number(ctx.get('gt')))} büyük olmalıdır."
    if kind == "less_than":
        return f"{field} {_ablative(_format_number(ctx.get('lt')))} küçük olmalıdır."
    if kind == "greater_than_equal":
        return f"{field} en az {_format_number(ctx.get('ge'))} olmalıdır."
    if kind == "less_than_equal":
        return f"{field} en fazla {_format_number(ctx.get('le'))} olmalıdır."
    if kind in {"int_parsing", "int_type", "int_from_float"}:
        return f"{field} tam sayı olmalıdır."
    if kind in {"float_parsing", "float_type", "finite_number"}:
        return f"{field} sayı olmalıdır."
    if kind == "string_type":
        return f"{field} metin olmalıdır."
    if kind == "string_too_short":
        return f"{field} en az {ctx.get('min_length')} karakter olmalıdır."
    if kind == "string_too_long":
        return f"{field} en fazla {ctx.get('max_length')} karakter olmalıdır."
    if kind.startswith("date"):
        return f"{field} YYYY-AA-GG biçiminde olmalıdır."
    return f"{field} geçersiz."


def validation_message(errors: Sequence[dict[str, Any]]) -> str:
    messages = list(dict.fromkeys(_message(error) for error in errors))
    return " ".join(messages) or INVALID_BODY


async def _handle_validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": validation_message(exc.errors())})


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(RequestValidationError, _handle_validation_error)
