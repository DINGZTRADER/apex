/**
 * Finance Dashboard - Overview of financial operations.
 */
import { DollarSign, FileText, CreditCard, AlertTriangle } from 'lucide-react';
import { Link } from 'react-router-dom';

export default function FinanceDashboard() {
    return (
        <div className="space-y-6 animate-slide-up">
            <div>
                <h1 className="text-2xl font-bold text-gray-900">Finance</h1>
                <p className="text-gray-500">Manage fees, invoices, and payments</p>
            </div>

            {/* Quick Actions */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                <Link to="/finance/invoices" className="card p-6 hover:shadow-md transition-shadow">
                    <div className="p-3 bg-blue-100 rounded-lg w-fit">
                        <FileText className="w-6 h-6 text-blue-600" />
                    </div>
                    <h3 className="font-semibold text-gray-900 mt-4">Invoices</h3>
                    <p className="text-sm text-gray-500 mt-1">View and manage invoices</p>
                </Link>

                <Link to="/finance/payments" className="card p-6 hover:shadow-md transition-shadow">
                    <div className="p-3 bg-green-100 rounded-lg w-fit">
                        <CreditCard className="w-6 h-6 text-green-600" />
                    </div>
                    <h3 className="font-semibold text-gray-900 mt-4">Payments</h3>
                    <p className="text-sm text-gray-500 mt-1">Record and track payments</p>
                </Link>

                <Link to="/finance/fee-structures" className="card p-6 hover:shadow-md transition-shadow">
                    <div className="p-3 bg-purple-100 rounded-lg w-fit">
                        <DollarSign className="w-6 h-6 text-purple-600" />
                    </div>
                    <h3 className="font-semibold text-gray-900 mt-4">Fee Structures</h3>
                    <p className="text-sm text-gray-500 mt-1">Manage fee types and amounts</p>
                </Link>

                <Link to="/finance/expenses" className="card p-6 hover:shadow-md transition-shadow">
                    <div className="p-3 bg-yellow-100 rounded-lg w-fit">
                        <AlertTriangle className="w-6 h-6 text-yellow-600" />
                    </div>
                    <h3 className="font-semibold text-gray-900 mt-4">Expenses</h3>
                    <p className="text-sm text-gray-500 mt-1">Expense requests and approvals</p>
                </Link>
            </div>
        </div>
    );
}
