/**
 * Owner/Executive Dashboard - Main KPI dashboard.
 */
import { useEffect, useState } from 'react';
import {
    AreaChart,
    Area,
    BarChart,
    Bar,
    LineChart,
    Line,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    ResponsiveContainer,
    Cell,
} from 'recharts';
import { api } from '@/api/client';
import {
    DollarSign,
    TrendingUp,
    TrendingDown,
    AlertCircle,
    CreditCard,
    FileText,
} from 'lucide-react';

interface DashboardData {
    revenue: {
        ytd_revenue: number;
        mtd_revenue: number;
        previous_year_revenue: number;
        growth_percentage: number;
    };
    outstanding: {
        total_outstanding: number;
        overdue_30_days: number;
        overdue_60_days: number;
        overdue_90_plus_days: number;
    };
    ar_aging: Array<{ bucket: string; amount: number; count: number }>;
    cash_vs_billed: Array<{
        period: string;
        billed_amount: number;
        cash_collected: number;
        collection_rate: number;
    }>;
}

const formatCurrency = (value: number) => {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'UGX',
        minimumFractionDigits: 0,
        maximumFractionDigits: 0,
    }).format(value);
};

const formatPercentage = (value: number) => {
    return `${value >= 0 ? '+' : ''}${value.toFixed(1)}%`;
};

const COLORS = ['#3B82F6', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6'];

export default function OwnerDashboard() {
    const [data, setData] = useState<DashboardData | null>(null);
    const [isLoading, setIsLoading] = useState(true);

    useEffect(() => {
        loadDashboard();
    }, []);

    const loadDashboard = async () => {
        try {
            const response = await api.dashboard.overview();
            setData(response.data);
        } catch (error) {
            console.error('Failed to load dashboard:', error);
        } finally {
            setIsLoading(false);
        }
    };

    if (isLoading) {
        return (
            <div className="flex items-center justify-center h-64">
                <div className="spinner w-8 h-8" />
            </div>
        );
    }

    // Mock data for demo if API returns null or empty
    const dashboard = {
        revenue: {
            ytd_revenue: 1250000,
            mtd_revenue: 125000,
            previous_year_revenue: 1100000,
            growth_percentage: 13.6,
            ...(data?.revenue || {})
        },
        outstanding: {
            total_outstanding: 245000,
            overdue_30_days: 85000,
            overdue_60_days: 42000,
            overdue_90_plus_days: 28000,
            ...(data?.outstanding || {})
        },
        ar_aging: data?.ar_aging || [
            { bucket: 'Current', amount: 90000, count: 45 },
            { bucket: '1-30 Days', amount: 85000, count: 32 },
            { bucket: '31-60 Days', amount: 42000, count: 18 },
            { bucket: '61-90 Days', amount: 28000, count: 12 },
            { bucket: '90+ Days', amount: 0, count: 0 },
        ],
        cash_vs_billed: data?.cash_vs_billed || [
            { period: '2024-01', billed_amount: 120000, cash_collected: 95000, collection_rate: 79 },
            { period: '2024-02', billed_amount: 135000, cash_collected: 128000, collection_rate: 95 },
            { period: '2024-03', billed_amount: 145000, cash_collected: 130000, collection_rate: 90 },
            { period: '2024-04', billed_amount: 155000, cash_collected: 140000, collection_rate: 90 },
            { period: '2024-05', billed_amount: 140000, cash_collected: 138000, collection_rate: 99 },
            { period: '2024-06', billed_amount: 160000, cash_collected: 142000, collection_rate: 89 },
        ],
    };

    return (
        <div className="space-y-6 animate-slide-up">
            {/* Header */}
            <div>
                <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
                <p className="text-gray-500">Overview of your institution's financial health</p>
            </div>

            {/* KPI Cards */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                {/* YTD Revenue */}
                <div className="stat-card">
                    <div className="flex items-center justify-between">
                        <div className="p-2 bg-blue-100 rounded-lg">
                            <DollarSign className="w-6 h-6 text-blue-600" />
                        </div>
                        <span
                            className={`stat-change ${dashboard.revenue.growth_percentage >= 0
                                ? 'stat-change-positive'
                                : 'stat-change-negative'
                                }`}
                        >
                            {dashboard.revenue.growth_percentage >= 0 ? (
                                <TrendingUp className="w-4 h-4 inline mr-1" />
                            ) : (
                                <TrendingDown className="w-4 h-4 inline mr-1" />
                            )}
                            {formatPercentage(dashboard.revenue.growth_percentage)}
                        </span>
                    </div>
                    <div className="mt-4">
                        <p className="stat-value">{formatCurrency(dashboard.revenue.ytd_revenue)}</p>
                        <p className="stat-label">YTD Revenue</p>
                    </div>
                </div>

                {/* MTD Revenue */}
                <div className="stat-card">
                    <div className="flex items-center justify-between">
                        <div className="p-2 bg-green-100 rounded-lg">
                            <CreditCard className="w-6 h-6 text-green-600" />
                        </div>
                    </div>
                    <div className="mt-4">
                        <p className="stat-value">{formatCurrency(dashboard.revenue.mtd_revenue)}</p>
                        <p className="stat-label">This Month</p>
                    </div>
                </div>

                {/* Outstanding */}
                <div className="stat-card">
                    <div className="flex items-center justify-between">
                        <div className="p-2 bg-yellow-100 rounded-lg">
                            <FileText className="w-6 h-6 text-yellow-600" />
                        </div>
                    </div>
                    <div className="mt-4">
                        <p className="stat-value">{formatCurrency(dashboard.outstanding.total_outstanding)}</p>
                        <p className="stat-label">Outstanding Fees</p>
                    </div>
                </div>

                {/* Overdue */}
                <div className="stat-card">
                    <div className="flex items-center justify-between">
                        <div className="p-2 bg-red-100 rounded-lg">
                            <AlertCircle className="w-6 h-6 text-red-600" />
                        </div>
                    </div>
                    <div className="mt-4">
                        <p className="stat-value">
                            {formatCurrency(
                                dashboard.outstanding.overdue_30_days +
                                dashboard.outstanding.overdue_60_days +
                                dashboard.outstanding.overdue_90_plus_days
                            )}
                        </p>
                        <p className="stat-label">Total Overdue</p>
                    </div>
                </div>
            </div>

            {/* Charts Row */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                {/* Cash vs Billed */}
                <div className="card">
                    <div className="card-header">
                        <h3 className="font-semibold text-gray-900">Cash vs Billed</h3>
                    </div>
                    <div className="card-body">
                        <div className="h-64">
                            <ResponsiveContainer width="100%" height="100%">
                                <AreaChart data={dashboard.cash_vs_billed}>
                                    <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" />
                                    <XAxis
                                        dataKey="period"
                                        tick={{ fontSize: 12 }}
                                        tickFormatter={(value) => value.slice(5)}
                                    />
                                    <YAxis
                                        tick={{ fontSize: 12 }}
                                        tickFormatter={(value) => `UGX ${value / 1000}k`}
                                    />
                                    <Tooltip
                                        formatter={(value: number) => formatCurrency(value)}
                                        labelFormatter={(label) => `Month: ${label}`}
                                    />
                                    <Area
                                        type="monotone"
                                        dataKey="billed_amount"
                                        name="Billed"
                                        stroke="#3B82F6"
                                        fill="#3B82F6"
                                        fillOpacity={0.2}
                                    />
                                    <Area
                                        type="monotone"
                                        dataKey="cash_collected"
                                        name="Collected"
                                        stroke="#10B981"
                                        fill="#10B981"
                                        fillOpacity={0.2}
                                    />
                                </AreaChart>
                            </ResponsiveContainer>
                        </div>
                    </div>
                </div>

                {/* AR Aging */}
                <div className="card">
                    <div className="card-header">
                        <h3 className="font-semibold text-gray-900">Accounts Receivable Aging</h3>
                    </div>
                    <div className="card-body">
                        <div className="h-64">
                            <ResponsiveContainer width="100%" height="100%">
                                <BarChart data={dashboard.ar_aging} layout="vertical">
                                    <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" />
                                    <XAxis
                                        type="number"
                                        tick={{ fontSize: 12 }}
                                        tickFormatter={(value) => `UGX ${value / 1000}k`}
                                    />
                                    <YAxis
                                        type="category"
                                        dataKey="bucket"
                                        tick={{ fontSize: 12 }}
                                        width={80}
                                    />
                                    <Tooltip formatter={(value: number) => formatCurrency(value)} />
                                    <Bar dataKey="amount" fill="#3B82F6" radius={[0, 4, 4, 0]}>
                                        {dashboard.ar_aging.map((_, index) => (
                                            <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                                        ))}
                                    </Bar>
                                </BarChart>
                            </ResponsiveContainer>
                        </div>
                    </div>
                </div>
            </div>

            {/* Collection Rate Trend */}
            <div className="card">
                <div className="card-header">
                    <h3 className="font-semibold text-gray-900">Collection Rate Trend</h3>
                </div>
                <div className="card-body">
                    <div className="h-64">
                        <ResponsiveContainer width="100%" height="100%">
                            <LineChart data={dashboard.cash_vs_billed}>
                                <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" />
                                <XAxis
                                    dataKey="period"
                                    tick={{ fontSize: 12 }}
                                    tickFormatter={(value) => value.slice(5)}
                                />
                                <YAxis
                                    tick={{ fontSize: 12 }}
                                    domain={[0, 100]}
                                    tickFormatter={(value) => `${value}%`}
                                />
                                <Tooltip formatter={(value: number) => `${value}%`} />
                                <Line
                                    type="monotone"
                                    dataKey="collection_rate"
                                    name="Collection Rate"
                                    stroke="#10B981"
                                    strokeWidth={2}
                                    dot={{ fill: '#10B981' }}
                                />
                            </LineChart>
                        </ResponsiveContainer>
                    </div>
                </div>
            </div>
        </div>
    );
}
