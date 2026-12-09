# Despliegue en VPS (Producción con HTTPS)

Este proyecto incluye `docker-compose.prod.yml` con **Caddy** (certificados SSL/HTTPS automáticos), **Nuxt compilado estático** y **Django + Gunicorn + PostgreSQL**.

## 1. Requisitos en el VPS
- Docker y Docker Compose v2 instalados.
- Puertos `80` y `443` abiertos en el firewall del VPS.
- Un dominio o subdominio apuntando (registro `A`) a la IP pública del VPS.

## 2. Configurar variables de entorno
En la raíz del proyecto dentro del VPS:

```bash
cp .env.prod.example .env
nano .env
```

Completa al menos:
- `SITE_DOMAIN`: tu dominio (ej. `amigo.midominio.cl`)
- `FRONTEND_BASE_URL`: `https://amigo.midominio.cl`
- `DJANGO_ALLOWED_HOSTS`: `amigo.midominio.cl,localhost,backend`
- `CORS_ALLOWED_ORIGINS`: `https://amigo.midominio.cl`
- `DJANGO_SECRET_KEY`: una clave aleatoria larga
- `POSTGRES_PASSWORD`: una contraseña segura

> Si vas a probar primero solo por IP sin dominio (`http://IP_DEL_VPS`), deja `SITE_DOMAIN=:80`, `FRONTEND_BASE_URL=http://IP_DEL_VPS`, `DJANGO_ALLOWED_HOSTS=IP_DEL_VPS,localhost,backend`, `CORS_ALLOWED_ORIGINS=http://IP_DEL_VPS` y `JWT_COOKIE_SECURE=False`.

## 3. Levantar el proyecto
```bash
docker compose -f docker-compose.prod.yml up -d --build
```

Las migraciones de base de datos se ejecutan automáticamente al iniciar `backend`.

## 4. Crear tu usuario administrador y empezar
1. Entra a `https://tu-dominio.cl` y regístrate con tu correo y contraseña.
2. Crea el grupo familiar (ej. *Navidad Familia 2026*).
3. En el grupo, usa **Agregar Familiares por Teléfono** (uno por uno o pegando la lista completa).
4. Cuando estén todos, presiona **Realizar Sorteo de Amigo Secreto**.
5. En la sección **Enviar Link Personal a la Familia**, toca **Enviar por WhatsApp** en cada persona: se abrirá WhatsApp con el mensaje, su link directo (`/s/...`) y su PIN de respaldo (`/entrar`).
