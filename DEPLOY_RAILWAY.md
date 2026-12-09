# Despliegue en Railway (con dominio gratis `.up.railway.app`)

Esta configuración usa **un solo dominio público** (en el servicio `frontend`), el cual sirve la app y reenvía `/api/*` al `backend` por la red privada de Railway. Así las cookies `HttpOnly` funcionan sin bloqueos en **iPhone (Safari)** y **Android**.

---

## 1. Base de datos (PostgreSQL)
1. En tu proyecto de Railway, haz clic en **+ New -> Database -> Add PostgreSQL**.
2. Railway creará automáticamente la variable `DATABASE_URL`.

---

## 2. Servicio Backend (`backend`)
1. **+ New -> GitHub Repo** (elige este repositorio).
2. En **Settings** del servicio:
   - **Service Name:** `backend` (importante para que la red privada sea `backend.railway.internal`).
   - **Root Directory:** `backend`
   - **Dockerfile Path:** `Dockerfile.railway`
   - **Networking:** **NO** es necesario generar dominio público (puede quedar solo privado). Si el puerto interno pregunta, usa `8000`.
3. En **Variables** del servicio `backend`, agrega:
   - `DATABASE_URL` = `${{Postgres.DATABASE_URL}}`
   - `DJANGO_DEBUG` = `False`
   - `DJANGO_SECRET_KEY` = *(una clave aleatoria de 50+ caracteres)*
   - `DJANGO_BEHIND_PROXY` = `True`
   - `DJANGO_ALLOWED_HOSTS` = `tu-frontend.up.railway.app,backend.railway.internal,localhost`
   - `CORS_ALLOWED_ORIGINS` = `https://tu-frontend.up.railway.app`
   - `FRONTEND_BASE_URL` = `https://tu-frontend.up.railway.app`
   - `JWT_COOKIE_SECURE` = `True`
   - `JWT_COOKIE_SAMESITE` = `Lax`

*(Reemplaza `tu-frontend.up.railway.app` con el dominio que te dará Railway en el paso 3).*

---

## 3. Servicio Frontend (`frontend`)
1. **+ New -> GitHub Repo** (mismo repositorio).
2. En **Settings** del servicio:
   - **Service Name:** `frontend`
   - **Root Directory:** `frontend`
   - **Dockerfile Path:** `Dockerfile.railway`
   - **Networking -> Generate Domain:** genera el dominio gratis (ej. `santa-familiar.up.railway.app`).
3. En **Variables** del servicio `frontend`, agrega:
   - `BACKEND_UPSTREAM` = `backend.railway.internal:8000` *(o el puerto que tenga `PORT` en backend; si no definiste `PORT` en backend, Railway suele usar `8080` o `8000` — para fijarlo sin dudas, agrega `PORT=8000` en las variables del `backend`)*.

> **Tip:** Agrega `PORT=8000` en las variables del servicio **backend** para asegurar que siempre escuche en `backend.railway.internal:8000`.

---

## 4. Verificación rápida
1. Abre `https://tu-frontend.up.railway.app` en tu celular.
2. Regístrate como administrador y crea el grupo.
3. Agrega a tu familia con nombre, apellido y teléfono.
4. Haz el sorteo y prueba **Enviar por WhatsApp**: los links ahora saldrán con `https://tu-frontend.up.railway.app/s/...` en azul y clickeables.
