/**
 * Portal Dashboard - Student/Parent home page.
 */
import { useAuthStore } from '@/stores/auth';

import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { FileText, CreditCard, CheckCircle, AlertCircle, UploadCloud } from 'lucide-react';
import { api } from '@/api/client';

export default function PortalDashboard() {
    const [balance, setBalance] = useState({ total_fees: 0, total_paid: 0, balance_due: 0 });
    const [isLoading, setIsLoading] = useState(true);
    const { tenant } = useAuthStore();

    useEffect(() => {
        loadBalance();
    }, []);

    const loadBalance = async () => {
        try {
            const response = await api.students.portal.balance();
            setBalance(response.data);
        } catch (error) {
            console.error('Failed to load balance:', error);
        } finally {
            setIsLoading(false);
        }
    };

    const formatCurrency = (value: number) => {
        return new Intl.NumberFormat('en-US', {
            style: 'currency',
            currency: tenant?.currency || 'UGX',
        }).format(value);
    };

    return (
        <div className="space-y-6 animate-slide-up">
            <div>
                <h1 className="text-2xl font-bold text-gray-900">Welcome back!</h1>
                <p className="text-gray-500">Here's your account summary</p>
            </div>

            {/* Balance Card */}
            <div className="card p-6 bg-gradient-to-r from-primary to-primary-600 text-white">
                <h2 className="text-lg font-medium opacity-90">Current Balance</h2>
                <p className="text-4xl font-bold mt-2">
                    {isLoading ? '...' : formatCurrency(balance.balance_due)}
                </p>
                <div className="flex gap-6 mt-4 text-sm opacity-80">
                    <div>
                        <span>Total Fees: </span>
                        <span className="font-medium">{formatCurrency(balance.total_fees)}</span>
                    </div>
                    <div>
                        <span>Paid: </span>
                        <span className="font-medium">{formatCurrency(balance.total_paid)}</span>
                    </div>
                </div>
                {balance.balance_due > 0 && (
                    <Link
                        to="/portal/payments"
                        className="inline-block mt-4 px-4 py-2 bg-white text-primary font-medium rounded-lg hover:bg-gray-100 transition-colors"
                    >
                        Make a Payment
                    </Link>
                )}
            </div>

            {/* Quick Links */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <Link to="/portal/invoices" className="card p-4 hover:shadow-md transition-shadow flex items-center gap-4">
                    <div className="p-3 bg-blue-100 rounded-lg">
                        <FileText className="w-6 h-6 text-blue-600" />
                    </div>
                    <div>
                        <h3 className="font-medium text-gray-900">View Invoices</h3>
                        <p className="text-sm text-gray-500">See all fee statements</p>
                    </div>
                </Link>

                <Link to="/portal/payments" className="card p-4 hover:shadow-md transition-shadow flex items-center gap-4">
                    <div className="p-3 bg-green-100 rounded-lg">
                        <CreditCard className="w-6 h-6 text-green-600" />
                    </div>
                    <div>
                        <h3 className="font-medium text-gray-900">Payment History</h3>
                        <p className="text-sm text-gray-500">View past payments</p>
                    </div>
                </Link>

                <Link to="/portal/academic" className="card p-4 hover:shadow-md transition-shadow flex items-center gap-4">
                    <div className="p-3 bg-purple-100 rounded-lg">
                        <CheckCircle className="w-6 h-6 text-purple-600" />
                    </div>
                    <div>
                        <h3 className="font-medium text-gray-900">Academic Status</h3>
                        <p className="text-sm text-gray-500">View enrollment details</p>
                    </div>
                </Link>

                <Link to="/portal/documents" className="card p-4 hover:shadow-md transition-shadow flex items-center gap-4">
                    <div className="p-3 bg-orange-100 rounded-lg">
                        <UploadCloud className="w-6 h-6 text-orange-600" />
                    </div>
                    <div>
                        <h3 className="font-medium text-gray-900">Upload Documents</h3>
                        <p className="text-sm text-gray-500">Submit required files</p>
                    </div>
                </Link>
            </div>

            {/* Balance Due Alert */}
            {balance.balance_due > 0 && (
                <div className="card p-4 border-l-4 border-yellow-500 bg-yellow-50 flex items-start gap-3">
                    <AlertCircle className="w-5 h-5 text-yellow-600 flex-shrink-0 mt-0.5" />
                    <div>
                        <h4 className="font-medium text-yellow-800">Payment Due</h4>
                        <p className="text-sm text-yellow-700 mt-1">
                            You have an outstanding balance of {formatCurrency(balance.balance_due)}.
                            Please make a payment to avoid late fees.
                        </p>
                    </div>
                </div>
            )}
        </div>
    );
}
