# System Rules & Coding Standards (Senior Full-Stack Architect)

## 1. Reglas de Idioma y Nomenclatura
- **Documentación, Comentarios, Docstrings y Mensajes de Error de Usuario:** Estricto **Español** (claro y natural).
- **Código Fuente (Variables, Funciones, Clases, Modelos, Endpoints, Tablas):** Estricto **Inglés** usando `snake_case` en Python/PostgreSQL y `camelCase` / `PascalCase` en TypeScript/Vue.

## 2. Principios de Arquitectura Backend (Python 3.14+ / Django 6.x)
- **Separación de Responsabilidades (Service Layer):** NUNCA coloques lógica de negocio compleja (como el algoritmo del sorteo o validaciones cruzadas de grupos) dentro de `views.py`, `serializers.py` o `models.py`. Crea un archivo `services.py` o `selectors.py` dentro de cada app.
- **Tolerancia Cero al Problema N+1:** Todo `ViewSet` o `Selector` que devuelva relaciones (`ForeignKey`, `ManyToMany`) DEBE implementar obligatoriamente `select_related()` o `prefetch_related()`.
- **Transacciones Atómicas:** Toda operación que modifique múltiples tablas (ej. crear grupo + añadir creador como admin, o ejecutar el sorteo) debe estar envuelta en `@transaction.atomic`.
- **Panel Administrativo:** Usa `django-unfold` para la configuración de `admin.py`, manteniendo una interfaz limpia y moderna para auditoría rápida.

## 3. Principios de Arquitectura Frontend (Nuxt 3 / Vue 3)
- **Paradigma:** Uso exclusivo de Composition API con `<script setup lang="ts">`. Prohibido usar Options API.
- **Componentes:** Diseño atómico usando **PrimeVue** (modo headless o estilizado con Tailwind) + **Tailwind CSS**.
- **Gestión de Estado y Fetch:** Usa `Pinia` para el estado global (usuario actual, grupo activo) y un wrapper personalizado de `$fetch` / `useFetch` que incluya `credentials: 'include'` por defecto en cada petición hacia Django.

## 4. Seguridad Innegociable
- **Prohibido `localStorage` para Auth:** Los tokens JWT (`access` y `refresh`) solo viajan en `HttpOnly Cookies`.
- **IDOR Protection:** Ningún endpoint puede devolver datos de un `User` o `ExchangeGroup` basándose solo en el ID de la URL sin verificar pertenencia y permisos de visualización en la capa de base de datos (`get_queryset`).
- **UUIDs Públicos:** Jamás expongas IDs autoincrementales (`1, 2, 3`) en las URLs o respuestas JSON. Usa campos `UUIDField(default=uuid.uuid4, editable=False, unique=True)` para rutas públicas.