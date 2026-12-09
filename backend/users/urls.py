"""Rutas de API para autenticación y perfil de usuario."""
from django.urls import path

from users.views import (
    CookieTokenObtainPairView,
    CookieTokenRefreshView,
    LogoutAPIView,
    MagicLinkLoginAPIView,
    MeGiftProfileAPIView,
    PhoneLoginAPIView,
    RegisterAPIView,
)

urlpatterns = [
    path("auth/register/", RegisterAPIView.as_view(), name="auth-register"),
    path("auth/login/", CookieTokenObtainPairView.as_view(), name="auth-login"),
    path("auth/refresh/", CookieTokenRefreshView.as_view(), name="auth-refresh"),
    path("auth/logout/", LogoutAPIView.as_view(), name="auth-logout"),
    path("auth/magic/<str:token>/", MagicLinkLoginAPIView.as_view(), name="auth-magic"),
    path("auth/phone-login/", PhoneLoginAPIView.as_view(), name="auth-phone-login"),
    path("users/me/profile/", MeGiftProfileAPIView.as_view(), name="user-me-profile"),
]

