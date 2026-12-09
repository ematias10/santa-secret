"""Vistas de API para autenticación con cookies HttpOnly y gestión de perfil."""
from django.conf import settings
from django.middleware.csrf import get_token
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView

from users.authentication import clear_jwt_cookies, set_jwt_cookies
from users.serializers import (
    LoginSerializer,
    PhoneLoginSerializer,
    RegisterSerializer,
    UserGiftProfileSerializer,
)
from users.services import (
    authenticate_by_access_token,
    authenticate_by_phone_and_pin,
    register_user,
    update_user_gift_profile,
)


def _login_response(request: Request, user, message: str) -> Response:
    """Construye la respuesta de inicio de sesión con cookies JWT HttpOnly."""
    refresh = RefreshToken.for_user(user)
    get_token(request)
    response = Response(
        {"message": message, "user": UserGiftProfileSerializer(user).data},
        status=status.HTTP_200_OK,
    )
    return set_jwt_cookies(response, str(refresh.access_token), str(refresh))


class MagicLinkLoginAPIView(APIView):
    """Inicia sesión con el link personal enviado por WhatsApp (`/auth/magic/{token}/`)."""

    permission_classes = [AllowAny]
    throttle_scope = "magic_login"
    throttle_classes = [ScopedRateThrottle]

    def get(self, request: Request, token: str) -> Response:
        user = authenticate_by_access_token(token)
        return _login_response(request, user, "¡Hola! Ya entraste.")


class PhoneLoginAPIView(APIView):
    """Inicia sesión con teléfono + PIN, con límite de intentos por IP y por cuenta."""

    permission_classes = [AllowAny]
    throttle_scope = "phone_login"
    throttle_classes = [ScopedRateThrottle]

    def post(self, request: Request) -> Response:
        serializer = PhoneLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = authenticate_by_phone_and_pin(**serializer.validated_data)
        return _login_response(request, user, "¡Hola! Ya entraste.")


class RegisterAPIView(APIView):
    """Registra un usuario nuevo e inyecta los tokens JWT en cookies HttpOnly."""

    permission_classes = [AllowAny]

    def post(self, request: Request) -> Response:
        """Procesa el registro y autentica automáticamente mediante cookies seguras."""
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = register_user(**serializer.validated_data)
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        refresh_token = str(refresh)

        get_token(request)
        response_data = {
            "message": "¡Registro exitoso! Bienvenido al intercambio navideño.",
            "user": UserGiftProfileSerializer(user).data,
        }
        response = Response(response_data, status=status.HTTP_201_CREATED)
        return set_jwt_cookies(response, access_token, refresh_token)


class CookieTokenObtainPairView(TokenObtainPairView):
    """Vista de login personalizada que inyecta cookies JWT HttpOnly sin exponerlas en el JSON."""

    permission_classes = [AllowAny]
    serializer_class = LoginSerializer

    def post(self, request: Request, *args, **kwargs) -> Response:
        """Autentica al usuario y establece `access_token` y `refresh_token` en cookies."""
        serializer = self.get_serializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]

        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        refresh_token = str(refresh)

        get_token(request)
        response_data = {
            "message": "Sesión iniciada correctamente.",
            "user": UserGiftProfileSerializer(user).data,
        }
        response = Response(response_data, status=status.HTTP_200_OK)
        return set_jwt_cookies(response, access_token, refresh_token)


class CookieTokenRefreshView(APIView):
    """Renueva el `access_token` leyendo el `refresh_token` desde la cookie HttpOnly."""

    permission_classes = [AllowAny]

    def post(self, request: Request) -> Response:
        """Valida el refresh token de la cookie y emite nuevas cookies HttpOnly."""
        raw_refresh = request.COOKIES.get(settings.JWT_REFRESH_COOKIE_NAME)
        if not raw_refresh:
            return Response(
                {"detail": "No se encontró el token de actualización en las cookies."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        serializer = TokenRefreshSerializer(data={"refresh": raw_refresh})
        try:
            serializer.is_valid(raise_exception=True)
        except (InvalidToken, TokenError):
            response = Response(
                {"detail": "La sesión ha expirado. Por favor, vuelve a iniciar sesión."},
                status=status.HTTP_401_UNAUTHORIZED,
            )
            return clear_jwt_cookies(response)

        access_token = serializer.validated_data["access"]
        new_refresh_token = serializer.validated_data.get("refresh")

        response = Response(
            {"message": "Token actualizado correctamente."},
            status=status.HTTP_200_OK,
        )
        return set_jwt_cookies(response, access_token, new_refresh_token)


class LogoutAPIView(APIView):
    """Cierra la sesión del usuario eliminando las cookies JWT HttpOnly."""

    permission_classes = [AllowAny]

    def post(self, request: Request) -> Response:
        """Limpia las cookies de acceso y refresco."""
        response = Response(
            {"message": "Has cerrado sesión correctamente."},
            status=status.HTTP_200_OK,
        )
        return clear_jwt_cookies(response)


class MeGiftProfileAPIView(APIView):
    """Permite leer o actualizar la ficha de tallas, gustos y deseos del usuario autenticado."""

    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        """Devuelve el perfil completo del usuario en sesión."""
        get_token(request)
        serializer = UserGiftProfileSerializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request: Request) -> Response:
        """Actualiza parcialmente los campos de regalo y recalcula `is_profile_complete`."""
        serializer = UserGiftProfileSerializer(
            request.user, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        updated_user = update_user_gift_profile(
            user=request.user,
            profile_data=request.data,
        )
        return Response(
            UserGiftProfileSerializer(updated_user).data,
            status=status.HTTP_200_OK,
        )

