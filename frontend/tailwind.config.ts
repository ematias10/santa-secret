import type { Config } from 'tailwindcss'

export default <Partial<Config>>{
    darkMode: 'class',
    content: [
        './components/**/*.{js,vue,ts}',
        './layouts/**/*.vue',
        './pages/**/*.vue',
        './plugins/**/*.{js,ts}',
        './app.vue',
        './error.vue'
    ],
    theme: {
        extend: {
            colors: {
                // Nordic Editorial Palette (Stitch)
                'nordic': {
                    snow: '#FAF7F2',
                    parchment: '#F4EFE6',
                    linen: '#EDE6DA',
                    card: '#FFFFFF',
                    border: '#DECDB5'
                },
                'gold': {
                    foil: '#C99742',
                    'foil-light': '#EED8A1',
                    glow: '#FEF3C7'
                },
                'wax': {
                    red: '#9E2A2B',
                    'red-dark': '#751819',
                    rose: '#FFE4E6'
                },
                'forest': {
                    moss: '#1E3D31',
                    pine: '#2C5343',
                    sage: '#789D8A',
                    'sage-light': '#DCECE3',
                    charcoal: '#1E2621',
                    muted: '#57534E'
                },
                cinnamon: '#844322',
                'charcoal-ink': '#1E2621',
                'sepia-ink': '#57534E',

                // Aliases de compatibilidad con código anterior
                snow: {
                    cream: '#FAF7F2',
                    oat: '#F4EFE6',
                    card: '#FFFFFF',
                    border: '#DECDB5'
                },
                sage: {
                    50: '#F2F9F6',
                    100: '#DCECE3',
                    200: '#B5DFCA',
                    300: '#88C8AA',
                    400: '#789D8A',
                    500: '#2C5343',
                    600: '#1E3D31',
                    700: '#1B3B2E'
                },
                berry: {
                    50: '#FFF5F6',
                    100: '#FFE4E6',
                    200: '#FECDD3',
                    300: '#FDA4AF',
                    500: '#9E2A2B',
                    600: '#751819',
                    700: '#631213'
                },
                champagne: {
                    100: '#FEF3C7',
                    200: '#FDE68A',
                    500: '#C99742',
                    700: '#844322'
                }
            },
            fontFamily: {
                serif: ["'Cormorant Garamond'", 'Georgia', 'serif'],
                'serif-display': ["'Cormorant Garamond'", 'Georgia', 'serif'],
                heading: ["'Plus Jakarta Sans'", 'sans-serif'],
                body: ["'Plus Jakarta Sans'", 'sans-serif'],
                sans: ["'Plus Jakarta Sans'", 'sans-serif']
            },
            boxShadow: {
                wax: '0 8px 18px -4px rgba(117, 24, 25, 0.45), inset 0 2px 4px rgba(255,255,255,0.4), inset 0 -3px 6px rgba(0,0,0,0.35)',
                stationery: '0 2px 14px -2px rgba(44, 83, 67, 0.06), 0 8px 24px -4px rgba(60, 40, 20, 0.05), inset 0 0 0 1px rgba(255,255,255,0.8)',
                postage: '0 6px 20px -3px rgba(35, 30, 20, 0.08), inset 0 1px 0 rgba(255,255,255,0.9)',
                'gold-glow': '0 0 24px -2px rgba(201, 151, 66, 0.35)',
                'gift-card': '0 4px 20px -2px rgba(30, 45, 36, 0.05), 0 2px 6px -1px rgba(222, 205, 181, 0.4)',
                'floating-nav': '0 -4px 24px -4px rgba(30, 45, 36, 0.06)'
            },
            borderRadius: {
                xl: '0.875rem',
                '2xl': '1.25rem',
                '3xl': '1.75rem'
            }
        }
    },
    plugins: []
}
