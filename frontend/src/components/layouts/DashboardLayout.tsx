/**
 * Dashboard Layout - Main admin/staff layout with sidebar navigation.
 */
import { useState } from 'react';
import { Outlet, NavLink, useNavigate } from 'react-router-dom';
import { useAuthStore } from '@/stores/auth';
import {
    LayoutDashboard,
    DollarSign,
    Users,
    FileText,
    Settings,
    Palette,
    Shield,
    LogOut,
    Menu,
    X,
    ChevronDown,
    Building2,
} from 'lucide-react';

const navigation = [
    { name: 'Dashboard', href: '/dashboard', icon: LayoutDashboard },
    { name: 'Finance', href: '/finance', icon: DollarSign },
    { name: 'Students', href: '/students', icon: Users },
    { name: 'Reports', href: '/reports', icon: FileText },
];

const adminNavigation = [
    { name: 'Settings', href: '/admin/settings', icon: Settings },
    { name: 'Branding', href: '/admin/branding', icon: Palette },
    { name: 'Roles & Permissions', href: '/admin/roles', icon: Shield },
];

export default function DashboardLayout() {
    const [sidebarOpen, setSidebarOpen] = useState(true);
    const [adminMenuOpen, setAdminMenuOpen] = useState(false);
    const { user, tenant, logout } = useAuthStore();
    const navigate = useNavigate();

    const isAdmin = ['admin', 'superadmin', 'owner'].includes(user?.role || '');

    const handleLogout = () => {
        logout();
        navigate('/login');
    };

    return (
        <div className="min-h-screen bg-gray-50">
            {/* Sidebar */}
            <aside
                className={`fixed inset-y-0 left-0 z-50 bg-white border-r border-gray-200 transition-all duration-300 ${sidebarOpen ? 'w-64' : 'w-16'
                    }`}
            >
                {/* Logo */}
                <div className="flex items-center justify-between h-16 px-4 border-b border-gray-100">
                    {sidebarOpen && (
                        <div className="flex items-center gap-2">
                            <Building2 className="w-8 h-8 text-primary" />
                            <span className="text-lg font-bold text-gray-900">
                                {tenant?.name || 'APEX'}
                            </span>
                        </div>
                    )}
                    <button
                        onClick={() => setSidebarOpen(!sidebarOpen)}
                        className="p-2 rounded-lg hover:bg-gray-100"
                    >
                        {sidebarOpen ? <X size={20} /> : <Menu size={20} />}
                    </button>
                </div>

                {/* Navigation */}
                <nav className="flex flex-col h-[calc(100vh-4rem)] p-4">
                    <div className="flex-1 space-y-1">
                        {navigation.map((item) => (
                            <NavLink
                                key={item.name}
                                to={item.href}
                                className={({ isActive }) =>
                                    `flex items-center gap-3 px-3 py-2.5 rounded-lg transition-colors ${isActive
                                        ? 'bg-primary text-white'
                                        : 'text-gray-600 hover:bg-gray-100'
                                    }`
                                }
                            >
                                <item.icon size={20} />
                                {sidebarOpen && <span>{item.name}</span>}
                            </NavLink>
                        ))}

                        {/* Admin Section */}
                        {isAdmin && sidebarOpen && (
                            <div className="pt-4 mt-4 border-t border-gray-100">
                                <button
                                    onClick={() => setAdminMenuOpen(!adminMenuOpen)}
                                    className="flex items-center justify-between w-full px-3 py-2 text-sm font-medium text-gray-500 uppercase"
                                >
                                    <span>Administration</span>
                                    <ChevronDown
                                        size={16}
                                        className={`transition-transform ${adminMenuOpen ? 'rotate-180' : ''
                                            }`}
                                    />
                                </button>
                                {adminMenuOpen && (
                                    <div className="mt-1 space-y-1">
                                        {adminNavigation.map((item) => (
                                            <NavLink
                                                key={item.name}
                                                to={item.href}
                                                className={({ isActive }) =>
                                                    `flex items-center gap-3 px-3 py-2 rounded-lg transition-colors ${isActive
                                                        ? 'bg-primary/10 text-primary'
                                                        : 'text-gray-600 hover:bg-gray-100'
                                                    }`
                                                }
                                            >
                                                <item.icon size={18} />
                                                <span>{item.name}</span>
                                            </NavLink>
                                        ))}
                                    </div>
                                )}
                            </div>
                        )}
                    </div>

                    {/* User Menu */}
                    <div className="pt-4 border-t border-gray-100">
                        {sidebarOpen ? (
                            <div className="px-3 py-2">
                                <p className="text-sm font-medium text-gray-900">{user?.name}</p>
                                <p className="text-xs text-gray-500 capitalize">{user?.role}</p>
                            </div>
                        ) : null}
                        <button
                            onClick={handleLogout}
                            className="flex items-center gap-3 w-full px-3 py-2.5 text-gray-600 hover:bg-red-50 hover:text-red-600 rounded-lg transition-colors"
                        >
                            <LogOut size={20} />
                            {sidebarOpen && <span>Logout</span>}
                        </button>
                    </div>
                </nav>
            </aside>

            {/* Main Content */}
            <main
                className={`transition-all duration-300 ${sidebarOpen ? 'ml-64' : 'ml-16'
                    }`}
            >
                <div className="p-6">
                    <Outlet />
                </div>
            </main>
        </div>
    );
}
