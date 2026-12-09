# UI/UX & Frontend Architecture Specification (Nuxt 3 + Tailwind + PrimeVue)

## 1. Dirección de Arte: "Cozy Pastel Christmas" (Navidad Escandinava & Cálida)
Diseño luminoso, acogedor, familiar y moderno. Evita los colores primarios saturados (#FF0000 / #00FF00) en favor de tonos apastelados empolvados, fondos crema cálidos y bordes suaves tipo papelería fina o tarjeta de regalo.

### Paleta de Colores (Configurar en `tailwind.config.ts`)
- **Background Principal (`bg-snow-cream`):** `#FDFBF7` (Blanco nieve cálido / Crema suave, evita el blanco puro #FFFFFF que deslumbra).
- **Background Secundario / Secciones (`bg-oat-milk`):** `#F4EFE6` (Beige avena muy sutil para diferenciar el fondo de las tarjetas).
- **Superficies / Cards (`bg-white`):** `#FFFFFF` con bordes `#E6DEC8` y sombras suaves color tierra (`shadow-sm`).
- **Verde Pino Pastel / Salvia (`sage-festive`):**
  - Surface/Badge: `#D8EFE3` (Menta empolvado suave)
  - Primary CTA / Botones: `#4A8B71` (Verde salvia profundo — garantiza contraste legible con texto blanco)
  - Hover: `#3B725C`
- **Rojo Baya / Coral Pastel (`berry-pastel`):**
  - Surface/Badge: `#FFE4E6` (Rosa nieve / Rubor navideño)
  - Accent / Alertas / Botón Sorteo: `#E06D75` (Rojo frambuesa apastelado / Terracota suave)
  - Hover: `#C8565E`
- **Dorado Champán / Estrella (`gold-champagne`):**
  - Surface/Highlight: `#FEF3C7` (Vainilla suave para destacar el presupuesto o el Amigo Secreto)
  - Accent/Iconos: `#D4A359` (Dorado ocre cálido)
- **Tipografía y Contraste (Crítico en temas pastel):**
  - Texto Principal (`text-forest-charcoal`): `#1E2D24` (Verde bosque casi negro; reemplaza al negro puro para armonizar con los pasteles).
  - Texto Secundario (`text-muted-pine`): `#5C6E64` (Gris verdoso suave para subtítulos y labels).

## 2. Estética de Componentes y Micro-interacciones
- **Bordes y Sombras (Estilo "Gift Card"):** Usar `rounded-2xl` en tarjetas y `rounded-xl` en botones. Añadir bordes finos (`border border-[#E6DEC8]`) que den la sensación de papel de regalo o tarjeta física.
- **Tipografía:**
  - *Títulos:* Fuente redondeada y amigable como **'Plus Jakarta Sans'** o **'Fredoka'** (da un toque festivo y cercano).
  - *Cuerpo y Datos:* **'Inter'** o **'DM Sans'** para lectura limpia de tallas y listas.
- **Estados de Ficha (Badges):**
  - *Ficha Completa:* Fondo `#D8EFE3` con texto `#285A46` ("Lista para regalar 🎄").
  - *Ficha Incompleta:* Fondo `#FFE4E6` con texto `#9E3B42` ("Faltan tus tallas 🎁").

## 3. Arquitectura de Navegación (Mobile-First PWA)
- Diseño centrado en contenedor móvil (`max-w-md mx-auto min-h-screen bg-[#FDFBF7]`).
- **Bottom Navigation Bar** flotante o fija inferior con fondo blanco translúcido (`bg-white/90 backdrop-blur-md border-t border-[#E6DEC8]`):
  1. **Mis Grupos** (Icono de regalo en tono `sage-festive`)
  2. **Mi Ficha de Regalo** (Icono de etiqueta/camiseta con indicador `berry-pastel` si faltan datos)
  3. **Mi Perfil** (Avatar ilustrado)

## 4. Pantallas Clave y Experiencia de Usuario (UX)
1. **Vista de Invitación (`/invite/[token].vue`):**
   - Simula un sobre o tarjeta de invitación navideña en tonos crema y salvia, mostrando quién invita, la fecha y el rango de presupuesto en una píldora color `gold-champagne`.
   - CTA principal en `#4A8B71`: *"Unirme al Intercambio"*.
2. **Onboarding Gamificado (`ProfileWizardModal.vue`):**
   - **Stepper de 3 pasos** con barra de progreso en tono `berry-pastel`:
     - *Paso 1 (Mis Tallas):* Botones seleccionables tipo "Pills" que al activarse cambian a fondo `#D8EFE3` y borde `#4A8B71`.
     - *Paso 2 (Gustos y Restricciones):* Chips de intereses y campo destacado para alergias o qué NO regalar.
     - *Paso 3 (Mi Cartita):* Textarea con estilo de papel pautado suave para dejar ideas o links.
3. **La Revelación del Sorteo (`SecretRevealCard.vue`):**
   - Tarjeta interactiva con estética de regalo envuelto en papel pastel (`#FFE4E6` con cinta `#D4A359`).
   - Al tocar *"Desenvolver mi Amigo Secreto"*, ejecuta una transición suave (con confeti en colores pastel usando `canvas-confetti`) y despliega la ficha completa de tallas y deseos del asignado.