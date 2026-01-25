/**
 * Login Page component.
 */
import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import toast from 'react-hot-toast';
import { useAuthStore } from '@/stores/auth';
import { api } from '@/api/client';
import { Loader2, Building2 } from 'lucide-react';

const loginSchema = z.object({
    email: z.string().email('Invalid email address'),
    password: z.string().min(1, 'Password is required'),
    tenantCode: z.string().min(1, 'Institution code is required'),
});

type LoginForm = z.infer<typeof loginSchema>;

export default function LoginPage() {
    const [isLoading, setIsLoading] = useState(false);
    const navigate = useNavigate();
    const { login } = useAuthStore();

    const {
        register,
        handleSubmit,
        formState: { errors },
    } = useForm<LoginForm>({
        resolver: zodResolver(loginSchema),
        defaultValues: {
            email: '',
            password: '',
            tenantCode: 'default',
        },
    });

    const onSubmit = async (data: LoginForm) => {
        setIsLoading(true);
        try {
            // Login request
            const response = await api.auth.login(data.email, data.password, data.tenantCode);
            
            if (!response.data || !response.data.access_token) {
                throw new Error('Invalid response from server');
            }

            const { access_token, refresh_token } = response.data;

            // Set tokens first so the me() call can use them
            const { setTokens } = useAuthStore.getState();
            setTokens(access_token, refresh_token);

            // Get user info
            const userResponse = await api.auth.me();
            
            if (!userResponse.data) {
                throw new Error('Failed to get user information');
            }

            const user = userResponse.data;

            // Get tenant info
            const tenantResponse = await api.tenants.get(user.tenant_id);
            if (!tenantResponse.data) {
                throw new Error('Failed to get tenant information');
            }
            const tenant = tenantResponse.data;

            // Update auth store
            login(
                {
                    id: user.id,
                    email: user.email,
                    name: user.name,
                    role: user.role,
                    tenantId: user.tenant_id,
                },
                {
                    id: tenant.id,
                    name: tenant.name,
                    code: tenant.code,
                    currency: tenant.currency,
                },
                access_token,
                refresh_token
            );

            toast.success('Welcome back!');

            // Small delay to ensure state is updated before navigation
            setTimeout(() => {
                // Redirect based on role
                if (['student', 'parent'].includes(user.role)) {
                    navigate('/portal', { replace: true });
                } else {
                    navigate('/dashboard', { replace: true });
                }
            }, 100);
        } catch (error: any) {
            console.error('Login error:', error);
            
            let message = 'Invalid credentials';
            
            if (error.message) {
                message = error.message;
            } else if (error.response?.data?.detail) {
                const detail = error.response.data.detail;
                
                if (typeof detail === 'string') {
                    message = detail;
                } else if (Array.isArray(detail)) {
                    // Handle Pydantic/FastAPI validation errors
                    message = detail.map((err: any) => err.msg || err.message || String(err)).join(', ');
                }
            } else if (error.response?.status === 404) {
                message = 'Server not found. Please check your connection.';
            } else if (error.response?.status === 0 || !error.response) {
                message = 'Unable to connect to server. Please check your connection.';
            } else if (error.response?.status >= 500) {
                message = 'Server error. Please try again later.';
            }

            toast.error(message);
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div className="animate-fade-in">
            {/* Mobile Logo */}
            <div className="lg:hidden flex items-center justify-center gap-2 mb-8">
                <Building2 className="w-10 h-10 text-primary" />
                <span className="text-2xl font-bold">APEX</span>
            </div>

            <div className="text-center mb-8">
                <h1 className="text-2xl font-bold text-gray-900">Welcome back</h1>
                <p className="text-gray-500 mt-2">Sign in to your account</p>
            </div>

            <form onSubmit={handleSubmit(onSubmit)} className="space-y-5">
                {/* Institution Code */}
                <div>
                    <label htmlFor="tenantCode" className="label">
                        Institution Code
                    </label>
                    <input
                        id="tenantCode"
                        type="text"
                        {...register('tenantCode')}
                        className={`input ${errors.tenantCode ? 'input-error' : ''}`}
                        placeholder="Enter your institution code"
                    />
                    {errors.tenantCode && (
                        <p className="text-red-500 text-sm mt-1">{errors.tenantCode.message}</p>
                    )}
                </div>

                {/* Email */}
                <div>
                    <label htmlFor="email" className="label">
                        Email Address
                    </label>
                    <input
                        id="email"
                        type="email"
                        {...register('email')}
                        className={`input ${errors.email ? 'input-error' : ''}`}
                        placeholder="you@example.com"
                    />
                    {errors.email && (
                        <p className="text-red-500 text-sm mt-1">{errors.email.message}</p>
                    )}
                </div>

                {/* Password */}
                <div>
                    <div className="flex items-center justify-between mb-1.5">
                        <label htmlFor="password" className="label mb-0">
                            Password
                        </label>
                        <a
                            href="/forgot-password"
                            className="text-sm text-primary hover:underline"
                        >
                            Forgot password?
                        </a>
                    </div>
                    <input
                        id="password"
                        type="password"
                        {...register('password')}
                        className={`input ${errors.password ? 'input-error' : ''}`}
                        placeholder="••••••••"
                    />
                    {errors.password && (
                        <p className="text-red-500 text-sm mt-1">{errors.password.message}</p>
                    )}
                </div>

                {/* Submit */}
                <button
                    type="submit"
                    disabled={isLoading}
                    className="btn btn-primary w-full py-3"
                >
                    {isLoading ? (
                        <>
                            <Loader2 className="w-5 h-5 animate-spin" />
                            Signing in...
                        </>
                    ) : (
                        'Sign in'
                    )}
                </button>
            </form>

            <p className="text-center text-sm text-gray-500 mt-6">
                Need help?{' '}
                <a href="mailto:support@apex.edu" className="text-primary hover:underline">
                    Contact support
                </a>
            </p>
        </div>
    );
}
