import jwt
from django.conf import settings
from drf_spectacular.extensions import OpenApiAuthenticationExtension
from rest_framework.authentication import BaseAuthentication, get_authorization_header
from rest_framework.exceptions import AuthenticationFailed

from taskTracker.models import User


class JWTAuthentication(BaseAuthentication):
    def authenticate(self, request):
        parts = get_authorization_header(request).split()
        if not parts or parts[0].lower() != b"bearer":
            return None
        if len(parts) != 2:
            raise AuthenticationFailed("Недействительный токен")

        try:
            payload = jwt.decode(
                parts[1],
                settings.JWT_SECRET,
                algorithms=[settings.JWT_ALGORITHM],
                options={"require": ["sub", "exp"]},
            )
            user = User.objects.get(pk=int(payload["sub"]))
        except (jwt.InvalidTokenError, ValueError, User.DoesNotExist):
            raise AuthenticationFailed("Недействительный токен")

        return user, None

    def authenticate_header(self, request):
        return "Bearer"


class JWTScheme(OpenApiAuthenticationExtension):
    """Добавляет кнопку Authorize в Swagger."""

    target_class = JWTAuthentication
    name = "BearerAuth"

    def get_security_definition(self, auto_schema):
        return {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"}