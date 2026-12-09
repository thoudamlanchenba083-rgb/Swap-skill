"""Standardized DRF error response envelope."""
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    """Wrap DRF errors into the consistent {error: {code, message, details}} format."""
    response = exception_handler(exc, context)
    if response is None:
        return None

    code = getattr(exc, "default_code", "ERROR")
    if isinstance(code, str):
        code = code.upper()
    else:
        code = "ERROR"

    data = response.data
    if isinstance(data, dict) and "detail" in data and len(data) == 1:
        message = str(data["detail"])
        details = {}
    elif isinstance(data, list):
        message = str(data[0]) if data else "Request failed."
        details = {"non_field_errors": data}
    elif isinstance(data, dict):
        message = "Validation failed." if response.status_code == 400 else "Request failed."
        details = data
    else:
        message = str(data)
        details = {}

    response.data = {
        "error": {
            "code": code,
            "message": message,
            "details": details,
        }
    }
    return response
