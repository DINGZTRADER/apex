/** @type {import('tailwindcss').Config} */
export default {
    content: [
        "./index.html",
        "./src/**/*.{js,ts,jsx,tsx}",
    ],
    theme: {
        extend: {
            colors: {
                // Dynamic theme colors via CSS variables
                primary: {
                    DEFAULT: 'var(--color-primary, #3B82F6)',
                    50: 'var(--color-primary-50, #EFF6FF)',
                    100: 'var(--color-primary-100, #DBEAFE)',
                    200: 'var(--color-primary-200, #BFDBFE)',
                    300: 'var(--color-primary-300, #93C5FD)',
                    400: 'var(--color-primary-400, #60A5FA)',
                    500: 'var(--color-primary-500, #3B82F6)',
                    600: 'var(--color-primary-600, #2563EB)',
                    700: 'var(--color-primary-700, #1D4ED8)',
                    800: 'var(--color-primary-800, #1E40AF)',
                    900: 'var(--color-primary-900, #1E3A8A)',
                },
                secondary: {
                    DEFAULT: 'var(--color-secondary, #1E40AF)',
                },
                accent: {
                    DEFAULT: 'var(--color-accent, #10B981)',
                },
            },
            fontFamily: {
                sans: ['var(--font-family, Inter, sans-serif)'],
            },
            backgroundImage: {
                'login-bg': 'var(--login-background)',
            },
        },
    },
    plugins: [],
};
