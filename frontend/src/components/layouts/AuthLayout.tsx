/**
 * Auth Layout - Clean layout for login/authentication pages.
 */
import { Outlet } from 'react-router-dom';
import { useThemeStore } from '@/stores/theme';
import { Building2 } from 'lucide-react';

export default function AuthLayout() {
    const { logoUrl, loginBackgroundUrl } = useThemeStore();

    return (
        <div className="min-h-screen flex">
            {/* Left Side - Branding */}
            <div
                className="hidden lg:flex lg:w-1/2 flex-col justify-between p-12 bg-gradient-to-br from-primary-600 to-primary-900"
                style={
                    loginBackgroundUrl
                        ? { backgroundImage: `url(${loginBackgroundUrl})`, backgroundSize: 'cover' }
                        : undefined
                }
            >
                <div>
                    {logoUrl ? (
                        <img src={logoUrl} alt="Logo" className="h-12 w-auto" />
                    ) : (
                        <div className="flex items-center gap-3">
                            <Building2 className="w-10 h-10 text-white" />
                            <span className="text-2xl font-bold text-white">APEX</span>
                        </div>
                    )}
                </div>

                <div className="text-white">
                    <h1 className="text-4xl font-bold mb-4">
                        Modern Education Management
                    </h1>
                    <p className="text-lg text-white/80">
                        Streamline your institution with powerful tools for finance,
                        student management, and more.
                    </p>
                </div>

                <div className="text-white/60 text-sm">
                    © {new Date().getFullYear()} APEX Education Management System
                </div>
            </div>

            {/* Right Side - Auth Form */}
            <div className="w-full lg:w-1/2 flex items-center justify-center p-8 bg-white">
                <div className="w-full max-w-md">
                    <Outlet />
                </div>
            </div>
        </div>
    );
}
