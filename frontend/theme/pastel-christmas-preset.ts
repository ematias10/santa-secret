import { definePreset } from '@primevue/themes'
import Aura from '@primevue/themes/aura'

export const CozyPastelChristmasPreset = definePreset(Aura, {
    semantic: {
        // 1. Mapeamos el color primario de PrimeVue a nuestra paleta 'sage'
        primary: {
            50: '#F2F9F6',
            100: '#D8EFE3',
            200: '#B5DFCA',
            300: '#88C8AA',
            400: '#64A88B',
            500: '#4A8B71', // Color principal de botones, focus rings, checkboxes
            600: '#3B725C',
            700: '#285A46',
            800: '#214838',
            900: '#1B3B2E',
            950: '#11261E'
        },
        // 2. Configuramos superficies, bordes y textos en modo claro
        colorScheme: {
            light: {
                surface: {
                    0: '#FFFFFF',   // Fondo de Cards, Dialogs y Dropdowns
                    50: '#FDFBF7',  // snow-cream (Fondo general)
                    100: '#F4EFE6', // snow-oat (Hover de listas, fondos secundarios)
                    200: '#E6DEC8', // snow-border (Bordes de inputs y divisores)
                    300: '#D5CBB0',
                    400: '#8FA197', // Iconos deshabilitados / placeholders
                    500: '#5C6E64', // forest-muted (Texto secundario)
                    600: '#43534A',
                    700: '#2F3E35',
                    800: '#1E2D24', // forest-charcoal (Texto principal)
                    900: '#131D17',
                    950: '#0B120E'
                },
                primary: {
                    color: '{primary.500}',
                    contrastColor: '#FFFFFF',
                    hoverColor: '{primary.600}',
                    activeColor: '{primary.700}'
                },
                highlight: {
                    background: '{primary.100}',
                    focusBackground: '{primary.200}',
                    color: '{primary.700}',
                    focusColor: '{primary.800}'
                },
                formField: {
                    background: '#FFFFFF',
                    disabledBackground: '#F4EFE6',
                    filledBackground: '#FDFBF7',
                    filledFocusBackground: '#FFFFFF',
                    borderColor: '#E6DEC8',
                    hoverBorderColor: '#64A88B',
                    focusBorderColor: '#4A8B71',
                    invalidBorderColor: '#E06D75', // berry-500 para errores de formulario
                    color: '#1E2D24',
                    placeholderColor: '#8FA197',
                    shadow: 'none'
                }
            }
        }
    },
    components: {
        button: {
            borderRadius: '0.875rem', // Coincide con rounded-xl
            paddingX: '1.25rem',
            paddingY: '0.75rem'
        },
        card: {
            borderRadius: '1.25rem', // Coincide con rounded-2xl
            shadow: '0 4px 20px -2px rgba(30, 45, 36, 0.05)'
        },
        dialog: {
            borderRadius: '1.5rem',
            background: '#FDFBF7'
        }
    }
})