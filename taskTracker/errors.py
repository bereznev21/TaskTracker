from django.http import JsonResponse
from rest_framework.exceptions import ValidationError
from rest_framework.views import exception_handler


def api_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is not None and isinstance(exc, ValidationError):
        response.data = {"detail": "Ошибка валидации", "errors": response.data}
    return response


def not_found(request, exception):
    return JsonResponse({"detail": "Не найдено"}, status=404)


def server_error(request):
    return JsonResponse({"detail": "Внутренняя ошибка сервера"}, status=500)