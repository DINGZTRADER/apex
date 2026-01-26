import { Routes, Route, Navigate } from 'react-router-dom';
import { useAuthStore } from '@/stores/auth';

// Layouts
import DashboardLayout from '@/components/layouts/DashboardLayout';
import AuthLayout from '@/components/layouts/AuthLayout';
import PortalLayout from '@/components/layouts/PortalLayout';

// Auth Pages
import LoginPage from '@/pages/auth/LoginPage';

// Dashboard Pages
import OwnerDashboard from '@/pages/dashboard/OwnerDashboard';
import FinanceDashboard from '@/pages/finance/FinanceDashboard';
import InvoicesPage from '@/pages/finance/InvoicesPage';
import StudentsPage from '@/pages/students/StudentsPage';

// Portal Pages
import PortalDashboard from '@/pages/portal/PortalDashboard';
import PortalInvoices from '@/pages/portal/PortalInvoices';
import DocumentsPage from '@/pages/portal/DocumentsPage';

// Admin Pages
import TenantSettings from '@/pages/admin/TenantSettings';
import BrandingEditor from '@/pages/admin/BrandingEditor';
import RolesPermissions from '@/pages/admin/RolesPermissions';

// Route Guards
const ProtectedRoute = ({ children }: { children: React.ReactNode }) => {
    const { isAuthenticated } = useAuthStore();

    if (!isAuthenticated) {
        return <Navigate to="/login" replace />;
    }

    return <>{children}</>;
};

const AdminRoute = ({ children }: { children: React.ReactNode }) => {
    const { isAuthenticated, user } = useAuthStore();
    const adminRoles = ['admin', 'superadmin', 'owner'];

    if (!isAuthenticated) {
        return <Navigate to="/login" replace />;
    }

    if (!adminRoles.includes(user?.role || '')) {
        return <Navigate to="/dashboard" replace />;
    }

    return <>{children}</>;
};

// Root redirect - checks auth and redirects appropriately
const RootRedirect = () => {
    const { isAuthenticated, user } = useAuthStore();

    if (!isAuthenticated) {
        return <Navigate to="/login" replace />;
    }

    // Redirect based on role
    if (['student', 'parent'].includes(user?.role || '')) {
        return <Navigate to="/portal" replace />;
    }

    return <Navigate to="/dashboard" replace />;
};

function App() {
    return (
        <Routes>
            {/* Auth Routes */}
            <Route element={<AuthLayout />}>
                <Route path="/login" element={<LoginPage />} />
            </Route>

            {/* Dashboard Routes */}
            <Route
                element={
                    <ProtectedRoute>
                        <DashboardLayout />
                    </ProtectedRoute>
                }
            >
                <Route path="/dashboard" element={<OwnerDashboard />} />
                <Route path="/finance" element={<FinanceDashboard />} />
                <Route path="/finance/invoices" element={<InvoicesPage />} />
                <Route path="/students" element={<StudentsPage />} />

                {/* Admin Routes */}
                <Route
                    path="/admin/settings"
                    element={
                        <AdminRoute>
                            <TenantSettings />
                        </AdminRoute>
                    }
                />
                <Route
                    path="/admin/branding"
                    element={
                        <AdminRoute>
                            <BrandingEditor />
                        </AdminRoute>
                    }
                />
                <Route
                    path="/admin/roles"
                    element={
                        <AdminRoute>
                            <RolesPermissions />
                        </AdminRoute>
                    }
                />
            </Route>

            {/* Portal Routes (Students/Parents) */}
            <Route
                element={
                    <ProtectedRoute>
                        <PortalLayout />
                    </ProtectedRoute>
                }
            >
                <Route path="/portal" element={<PortalDashboard />} />
                <Route path="/portal/invoices" element={<PortalInvoices />} />
                <Route path="/portal/documents" element={<DocumentsPage />} />
            </Route>

            {/* Redirects */}
            <Route path="/" element={<RootRedirect />} />
            <Route path="*" element={<RootRedirect />} />
        </Routes>
    );
}

export default App;
