/**
 * Branding Editor - Customize tenant appearance.
 */
import { useState } from 'react';
import { useThemeStore } from '@/stores/theme';

export default function BrandingEditor() {
    const { colors, setTheme, logoUrl } = useThemeStore();
    const [primaryColor, setPrimaryColor] = useState(colors.primary);
    const [secondaryColor, setSecondaryColor] = useState(colors.secondary);

    const handleSave = () => {
        setTheme({
            colors: {
                ...colors,
                primary: primaryColor,
                secondary: secondaryColor,
            },
        });
    };

    return (
        <div className="space-y-6 animate-slide-up">
            <div>
                <h1 className="text-2xl font-bold text-gray-900">Branding</h1>
                <p className="text-gray-500">Customize your institution's appearance</p>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                {/* Editor */}
                <div className="card p-6 space-y-6">
                    <div>
                        <label className="label">Logo</label>
                        <div className="flex items-center gap-4">
                            <div className="w-16 h-16 bg-gray-100 rounded-lg flex items-center justify-center">
                                {logoUrl ? (
                                    <img src={logoUrl} alt="Logo" className="w-12 h-12" />
                                ) : (
                                    <span className="text-gray-400">No logo</span>
                                )}
                            </div>
                            <button className="btn btn-secondary">Upload Logo</button>
                        </div>
                    </div>

                    <div>
                        <label className="label">Primary Color</label>
                        <div className="flex items-center gap-3">
                            <input
                                type="color"
                                value={primaryColor}
                                onChange={(e) => setPrimaryColor(e.target.value)}
                                className="w-12 h-12 rounded cursor-pointer"
                                title="Primary color picker"
                            />
                            <input
                                type="text"
                                value={primaryColor}
                                onChange={(e) => setPrimaryColor(e.target.value)}
                                className="input w-32"
                                placeholder="#3B82F6"
                            />
                        </div>
                    </div>

                    <div>
                        <label className="label">Secondary Color</label>
                        <div className="flex items-center gap-3">
                            <input
                                type="color"
                                value={secondaryColor}
                                onChange={(e) => setSecondaryColor(e.target.value)}
                                className="w-12 h-12 rounded cursor-pointer"
                                title="Secondary color picker"
                            />
                            <input
                                type="text"
                                value={secondaryColor}
                                onChange={(e) => setSecondaryColor(e.target.value)}
                                className="input w-32"
                                placeholder="#1E40AF"
                            />
                        </div>
                    </div>

                    <div>
                        <label className="label">Font Family</label>
                        <select className="input" title="Select font family">
                            <option value="Inter, sans-serif">Inter</option>
                            <option value="Roboto, sans-serif">Roboto</option>
                            <option value="Open Sans, sans-serif">Open Sans</option>
                        </select>
                    </div>

                    <div className="flex justify-end">
                        <button onClick={handleSave} className="btn btn-primary">
                            Save Changes
                        </button>
                    </div>
                </div>

                {/* Preview */}
                <div className="card p-6">
                    <h3 className="text-lg font-semibold text-gray-900 mb-4">Preview</h3>
                    <div className="border rounded-lg p-4 space-y-4">
                        <div
                            className="h-12 rounded flex items-center justify-center text-white font-medium"
                            style={{ backgroundColor: primaryColor }}
                        >
                            Primary Button
                        </div>
                        <div
                            className="h-12 rounded flex items-center justify-center text-white font-medium"
                            style={{ backgroundColor: secondaryColor }}
                        >
                            Secondary Button
                        </div>
                        <div className="p-4 rounded" style={{ backgroundColor: primaryColor + '20' }}>
                            <span style={{ color: primaryColor }}>Accent text and backgrounds</span>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
}
