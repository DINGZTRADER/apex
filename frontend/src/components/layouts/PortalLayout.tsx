/**
 * Portal Layout - Simplified layout for student/parent portal.
 */
import { Outlet, NavLink, useNavigate } from 'react-router-dom';
import { useAuthStore } from '@/stores/auth';
import { useThemeStore } from '@/stores/theme';
import {
    Home,
    FileText,
    CreditCard,
    GraduationCap,
    LogOut,
    Building2,
    User,
} from 'lucide-react';

const portalNav = [
    { name: 'Home', href: '/portal', icon: Home },
    { name: 'Invoices', href: '/portal/invoices', icon: FileText },
    { name: 'Payments', href: '/portal/payments', icon: CreditCard },
    { name: 'Academic', href: '/portal/academic', icon: GraduationCap },
];

export default function PortalLayout() {
    const { user, tenant, logout } = useAuthStore();
    const { logoUrl } = useThemeStore();
    const navigate = useNavigate();

    const handleLogout = () => {
        logout();
        navigate('/login');
    };

    return (
        <div className="min-h-screen bg-gray-50">
            {/* Header */}
            <header className="bg-white border-b border-gray-200 sticky top-0 z-40">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                    <div className="flex items-center justify-between h-16">
                        {/* Logo */}
                        <div className="flex items-center gap-3">
                            {logoUrl ? (
                                <img src={logoUrl} alt="Logo" className="h-8 w-auto" />
                            ) : (
                                <>
                                    <Building2 className="w-8 h-8 text-primary" />
                                    <span className="text-lg font-bold text-gray-900">
                                        {tenant?.name || 'APEX'}
                                    </span>
                                </>
                            )}
                        </div>

                        {/* Navigation */}
                        <nav className="hidden md:flex items-center gap-1">
                            {portalNav.map((item) => (
                                <NavLink
                                    key={item.name}
                                    to={item.href}
                                    end={item.href === '/portal'}
                                    className={({ isActive }) =>
                                        `flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-colors ${isActive
                                            ? 'bg-primary/10 text-primary'
                                            : 'text-gray-600 hover:bg-gray-100'
                                        }`
                                    }
                                >
                                    <item.icon size={18} />
                                    <span>{item.name}</span>
                                </NavLink>
                            ))}
                        </nav>

                        {/* User Menu */}
                        <div className="flex items-center gap-4">
                            <div className="hidden sm:flex items-center gap-2 text-sm">
                                <User size={16} className="text-gray-400" />
                                <span className="text-gray-900">{user?.name}</span>
                            </div>
                            <button
                                onClick={handleLogout}
                                className="flex items-center gap-2 px-3 py-2 text-sm text-gray-600 hover:text-red-600 transition-colors"
                            >
                                <LogOut size={18} />
                                <span className="hidden sm:inline">Logout</span>
                            </button>
                        </div>
                    </div>
                </div>

                {/* Mobile Navigation */}
                <div className="md:hidden border-t border-gray-100">
                    <div className="flex justify-around py-2">
                        {portalNav.map((item) => (
                            <NavLink
                                key={item.name}
                                to={item.href}
                                end={item.href === '/portal'}
                                className={({ isActive }) =>
                                    `flex flex-col items-center gap-1 px-3 py-2 text-xs transition-colors ${isActive ? 'text-primary' : 'text-gray-500'
                                    }`
                                }
                            >
                                <item.icon size={20} />
                                <span>{item.name}</span>
                            </NavLink>
                        ))}
                    </div>
                </div>
            </header>

            {/* Main Content */}
            <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
                <Outlet />
            </main>

            {/* Footer */}
            <footer className="bg-white border-t border-gray-200 py-6 mt-auto">
                <div className="max-w-7xl mx-auto px-4 text-center text-sm text-gray-500">
                    © {new Date().getFullYear()} {tenant?.name || 'APEX'}. All rights reserved.
                </div>
            </footer>
        </div>
    );
}
