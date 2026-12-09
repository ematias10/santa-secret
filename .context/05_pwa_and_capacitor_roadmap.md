# Multi-Platform Strategy: From Nuxt 3 PWA to Google Play Store (Capacitor)

## 1. Reglas de Codificación para Compatibilidad Futura con Capacitor
Para que el empaquetado futuro en Android (`.aab`) funcione a la primera sin reescribir código:
- **Modo de Renderizado:** Configurar `ssr: false` (SPA Mode) en `nuxt.config.ts` o asegurar que la app pueda compilarse con `npx nuxi generate` (Static Site Generation), ya que Capacitor necesita empaquetar los archivos estáticos (`dist/` o `.output/public`) dentro del APK/AAB.
- **Variables de Entorno para API:** Nunca usar rutas relativas asumiendo que el frontend y el backend viven en el mismo dominio. Usar siempre `useRuntimeConfig().public.apiBaseUrl`.
- **Enrutamiento de Invitaciones (Deep Links / Web Intent):** Soportar tanto el clic en el link `/invite/{token}` como un botón en la pantalla principal que diga *"¿Tienes un código de grupo?"* (permitiendo pegar los primeros 8 caracteres del UUID o el link completo), muy útil cuando el usuario descarga la app desde la Play Store.
- **Compartir Nativo:** Para enviar el link del grupo por WhatsApp, usar `navigator.share()` (Web Share API) con fallback a "Copiar al portapapeles". Esto abre el menú nativo de compartir tanto en móviles web como dentro de Capacitor.

## 2. Configuración PWA Inicial (Fase 1 - Lanzamiento Navideño)
- Usar `@vite-pwa/nuxt`.
- Configurar `manifest.webmanifest` con `display: 'standalone'`, `background_color: '#FDFBF7'` y `theme_color: '#4A8B71'`.
- Incluir un banner sutil en la app móvil: *"Instala la app en tu inicio para ver tu Amigo Secreto cuando estés comprando"*.

## 3. Comandos de Transición a Play Store (Fase 2)
Cuando el MVP web esté validado:
1. `npm install @capacitor/core @capacitor/cli @capacitor/android`
2. `npx cap init "Amigo Secreto" "cl.matiasaguilar.amigosecreto" --web-dir .output/public`
3. Ajustar en Django las cookies JWT a `SameSite='None'` y `Secure=True` para permitir peticiones desde el esquema `https://localhost` interno del WebView de Capacitor hacia tu VPS con Nginx.
4. `npx nuxi generate && npx cap sync android && npx cap open android` para firmar el bundle en Android Studio.