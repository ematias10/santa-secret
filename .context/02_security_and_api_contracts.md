# API Contracts, Auth & IDOR Security Specification

## 1. Autenticación (JWT en HttpOnly Cookies)
- Se utiliza `djangorestframework-simplejwt` con una clase personalizada de `TokenObtainPairView` y `CookiesJWTAuthentication`.
- Al hacer login o registro exitoso, el backend NO devuelve el token en el body JSON, sino que inyecta dos cookies:
  - `access_token`: `HttpOnly=True`, `Secure=True` (en prod), `SameSite='Lax'`, `max_age=900` (15 min).
  - `refresh_token`: `HttpOnly=True`, `Secure=True`, `SameSite='Lax'`, `Path='/api/v1/auth/refresh/'`, `max_age=604800` (7 días).
- **CORS & CSRF:** `CORS_ALLOW_CREDENTIALS = True`. Activar protección CSRF de Django para métodos `POST/PUT/PATCH/DELETE` leyendo la cookie `csrftoken` desde el header `X-CSRFToken` en Nuxt.

## 2. Endpoints Principales y Reglas de Acceso

| Método | Endpoint | Permiso Requerido | Descripción y Optimización |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/auth/register/` | `AllowAny` | Registra usuario con email, nombre y password. Setea cookies JWT. |
| `GET/PATCH` | `/api/v1/users/me/profile/` | `IsAuthenticated` | Lee o actualiza las tallas, gustos y wishlist del usuario en sesión. |
| `GET` | `/api/v1/invites/{invite_token}/` | `AllowAny` | **Solo lectura pública mínima:** Devuelve únicamente `group_name`, `created_by_name`, `event_date` y `member_count`. Jamás devuelve miembros ni perfiles. |
| `POST` | `/api/v1/invites/{invite_token}/join/` | `IsAuthenticated` | Une al `request.user` al grupo. Si `requires_approval=True`, queda en `PENDING`. |
| `GET` | `/api/v1/groups/{group_id}/` | `IsApprovedGroupMember` | Devuelve detalles del grupo y la lista básica de participantes (solo nombre, avatar y si ya completó su ficha). Usa `prefetch_related('memberships__user')`. |
| `POST` | `/api/v1/groups/{group_id}/draw/` | `IsGroupAdmin` | Ejecuta el algoritmo de sorteo, cambia estado a `DRAWN` y guarda en `SecretSantaMatch`. |
| `GET` | `/api/v1/groups/{group_id}/my-match/` | `IsApprovedGroupMember` | En grupos `SECRET_SANTA` con estado `DRAWN`, devuelve el perfil completo de regalos del `receiver` asignado al `request.user`. |
| `GET` | `/api/v1/groups/{group_id}/members/{user_public_id}/profile/` | `CanViewGiftProfile` | Devuelve la ficha de tallas y deseos de un integrante específico. |

## 3. Lógica de `CanViewGiftProfile` (Prevención Estricta de IDOR)
El permiso `CanViewGiftProfile` y el selector de base de datos deben evaluar en orden:
1. ¿El `request.user` pertenece al `group_id` con estado `APPROVED` y el objetivo (`target_user`) también? Si no $\rightarrow$ `404 Not Found`.
2. ¿`request.user == target_user`? $\rightarrow$ **PERMITIR** (siempre puede ver su propia ficha).
3. ¿`group.exchange_type == 'ALL_TO_ALL'`? $\rightarrow$ **PERMITIR** (todos se regalan entre todos).
4. ¿`group.exchange_type == 'SECRET_SANTA'` y `group.status == 'DRAWN'`?
   - Hacer query `SecretSantaMatch.objects.filter(group=group, giver=request.user, receiver=target_user).exists()`.
   - Si es `True` $\rightarrow$ **PERMITIR**.
   - Si es `False` $\rightarrow$ **DENEGAR (`403 Forbidden`)** con mensaje: *"En modo Amigo Secreto solo puedes ver la ficha de la persona que te tocó en el sorteo."* (Ni siquiera el Admin del grupo puede ver las asignaciones de otros ni fichas ajenas si es modo Amigo Secreto).