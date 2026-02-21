import logging

from django.core.exceptions import PermissionDenied as DjangoPermissionDenied
from django.http import Http404
from rest_framework import status
from rest_framework.exceptions import APIException, AuthenticationFailed, ValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

logger = logging.getLogger("taskvault")
security_logger = logging.getLogger("security")


def custom_exception_handler(exc, context):
    """
    Wrap DRF's default exception handler to provide consistent error responses and logging.
    """
    if isinstance(exc, (DjangoPermissionDenied, Http404, ValidationError, APIException)):
        response = drf_exception_handler(exc, context)
    else:
        # Unexpected exception; log and return generic error.
        logger.exception("Unhandled exception: %s", exc, exc_info=True)
        response = Response(
            {"detail": "An unexpected error occurred."},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    if response is not None and response.status_code in (401, 403):
        request = context.get("request")
        user = getattr(request, "user", None)
        username = getattr(user, "username", "anonymous") if user and getattr(user, "is_authenticated", False) else "anonymous"
        path = getattr(request, "path", "")
        security_logger.warning(
            "Security-related error user=%s path=%s status=%s detail=%s",
            username,
            path,
            response.status_code,
            response.data,
        )
        if isinstance(exc, AuthenticationFailed) and response.status_code == 401:
            security_logger.warning("Failed login attempt path=%s", path)
    return response

