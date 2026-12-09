# 🎄 Amigo Secreto — Cozy Pastel Christmas

Plataforma web (PWA Mobile-First preparada para Capacitor/Android) para organizar intercambios de regalos navideños (**Amigo Secreto** y **Regalos para Todos**) con fichas de tallas, gustos, restricciones y sorteo criptográfico.

---

## 🚀 Puertos Dedicados (Docker)

Para no colisionar con otros contenedores o servicios locales (`5432`, `8000`, `5173`, `3000`), el proyecto está configurado con los siguientes puertos de host en `docker-compose.yml` y `.env`:

| Servicio | Contenedor | Puerto Host -> Contenedor | URL Local |
| :--- | :--- | :--- | :--- |
| **Frontend (Nuxt 3 SPA/PWA)** | `santa-secret-frontend` | `3045 -> 3000` | http://localhost:3045 |
| **Backend API (Django 6 / DRF)** | `santa-secret-backend` | `8045 -> 8000` | http://localhost:8045/api/v1/health/ |
| **Panel Admin (Django Unfold)** | `santa-secret-backend` | `8045 -> 8000` | http://localhost:8045/admin/ |
| **PostgreSQL 16** | `santa-secret-db` | `5439 -> 5432` | `localhost:5439` |

---

## 🛠️ Comandos de Ejecución

```bash
# Construir y levantar todos los servicios en segundo plano
docker compose up -d --build

# Ejecutar pruebas unitarias del backend (Sorteo Hamiltoniano/Backtracking + Protección IDOR)
docker compose exec backend python manage.py test

# Crear un superusuario para el panel administrativo Unfold
docker compose exec backend python manage.py createsuperuser
```

