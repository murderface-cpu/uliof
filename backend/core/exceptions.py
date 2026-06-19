"""DRF exception handler that emits the Haki Yetu error envelope."""
from rest_framework.views import exception_handler
from rest_framework.exceptions import APIException
from django.http import Http404
from rest_framework import status as drf_status


class APIError(APIException):
    """Generic error with a stable code."""

    status_code = drf_status.HTTP_400_BAD_REQUEST
    default_detail = "Operation failed."
    default_code = "error"

    def __init__(self, detail=None, code=None, status_code=None, field_errors=None):
        self.detail = detail or self.default_detail
        self.code = code or self.default_code
        if status_code is not None:
            self.status_code = status_code
        self.field_errors = field_errors or {}


def api_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return None

    code = getattr(exc, "default_code", "error")
    detail = response.data
    field_errors = {}

    if isinstance(detail, dict):
        # DRF field validation: {"field": ["msg"]}
        field_errors = {k: v for k, v in detail.items() if k not in {"detail", "code", "status"}}
        message = detail.get("detail") if "detail" in detail else detail
    elif isinstance(detail, list):
        message = "; ".join(str(d) for d in detail)
    else:
        message = str(detail)

    if isinstance(exc, APIError):
        code = exc.code
        field_errors = exc.field_errors
        message = exc.detail

    response.data = {
        "status": "error",
        "code": str(code),
        "message": str(message),
        "field_errors": field_errors,
    }
    return response
