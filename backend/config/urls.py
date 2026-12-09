"""Configuración de rutas principales del proyecto Santa Secret."""
from django.contrib import admin
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.urls import include, path


def health_check(request):
    """Endpoint de verificación de estado y emisión de cookie CSRF."""
    csrf_token = get_token(request)
    return JsonResponse(
        {
            "status": "ok",
            "service": "santa-secret-backend",
            "csrf_token": csrf_token,
        }
    )


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/health/", health_check, name="health-check"),
    path("api/v1/", include("users.urls")),
    path("api/v1/", include("groups.urls")),
]

