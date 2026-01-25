/**
 * Theme store for dynamic tenant theming.
 */
import { create } from 'zustand';

interface ThemeColors {
    primary: string;
    primaryLight: string;
    secondary: string;
    accent: string;
}

interface ThemeState {
    logoUrl: string | null;
    colors: ThemeColors;
    fontFamily: string;
    loginBackgroundUrl: string | null;
    isDarkMode: boolean;

    // Actions
    setTheme: (theme: Partial<ThemeState>) => void;
    setDarkMode: (isDark: boolean) => void;
    applyTheme: () => void;
}

const defaultColors: ThemeColors = {
    primary: '#3B82F6',
    primaryLight: '#EFF6FF',
    secondary: '#1E40AF',
    accent: '#10B981',
};

export const useThemeStore = create<ThemeState>((set, get) => ({
    logoUrl: null,
    colors: defaultColors,
    fontFamily: 'Inter, sans-serif',
    loginBackgroundUrl: null,
    isDarkMode: false,

    setTheme: (theme) => {
        set((state) => ({
            ...state,
            ...theme,
            colors: theme.colors ? { ...state.colors, ...theme.colors } : state.colors,
        }));
        get().applyTheme();
    },

    setDarkMode: (isDark) => {
        set({ isDarkMode: isDark });
        if (isDark) {
            document.documentElement.classList.add('dark');
        } else {
            document.documentElement.classList.remove('dark');
        }
    },

    applyTheme: () => {
        const { colors, fontFamily } = get();
        const root = document.documentElement;

        // Apply CSS variables
        root.style.setProperty('--color-primary', colors.primary);
        root.style.setProperty('--color-primary-50', colors.primaryLight);
        root.style.setProperty('--color-secondary', colors.secondary);
        root.style.setProperty('--color-accent', colors.accent);
        root.style.setProperty('--font-family', fontFamily);
    },
}));

// Helper to generate color shades
export function generateColorShades(hex: string): Record<string, string> {
    const shades: Record<string, string> = {};
    const rgb = hexToRgb(hex);

    if (!rgb) return {};

    const shadeFactors = [
        { name: '50', factor: 0.95 },
        { name: '100', factor: 0.9 },
        { name: '200', factor: 0.8 },
        { name: '300', factor: 0.65 },
        { name: '400', factor: 0.5 },
        { name: '500', factor: 0 },
        { name: '600', factor: -0.1 },
        { name: '700', factor: -0.25 },
        { name: '800', factor: -0.4 },
        { name: '900', factor: -0.55 },
    ];

    shadeFactors.forEach(({ name, factor }) => {
        if (factor >= 0) {
            // Lighter shades
            const r = Math.round(rgb.r + (255 - rgb.r) * factor);
            const g = Math.round(rgb.g + (255 - rgb.g) * factor);
            const b = Math.round(rgb.b + (255 - rgb.b) * factor);
            shades[name] = `#${((1 << 24) + (r << 16) + (g << 8) + b).toString(16).slice(1)}`;
        } else {
            // Darker shades
            const f = Math.abs(factor);
            const r = Math.round(rgb.r * (1 - f));
            const g = Math.round(rgb.g * (1 - f));
            const b = Math.round(rgb.b * (1 - f));
            shades[name] = `#${((1 << 24) + (r << 16) + (g << 8) + b).toString(16).slice(1)}`;
        }
    });

    return shades;
}

function hexToRgb(hex: string): { r: number; g: number; b: number } | null {
    const result = /^#?([a-f\d]{2})([a-f\d]{2})([a-f\d]{2})$/i.exec(hex);
    return result
        ? {
            r: parseInt(result[1], 16),
            g: parseInt(result[2], 16),
            b: parseInt(result[3], 16),
        }
        : null;
}
