/**
 * Invoices List Page.
 */
import { useAuthStore } from '@/stores/auth';

import { useState, useEffect } from 'react';
import { Plus, Search, Filter, Download } from 'lucide-react';
import { api } from '@/api/client';

interface Invoice {
    id: string;
    invoice_number: string;
    student_name: string;
    issued_date: string;
    due_date: string;
    total: number;
    balance_due: number;
    status: string;
}

const statusColors: Record<string, string> = {
    paid: 'badge-success',
    pending: 'badge-warning',
    overdue: 'badge-danger',
    cancelled: 'badge-gray',
};

export default function InvoicesPage() {
    const [invoices, setInvoices] = useState<Invoice[]>([]);
    const [isLoading, setIsLoading] = useState(true);
    const [searchTerm, setSearchTerm] = useState('');
    const { tenant } = useAuthStore();

    useEffect(() => {
        loadInvoices();
    }, []);

    const loadInvoices = async () => {
        try {
            const response = await api.finance.invoices.list();
            setInvoices(response.data);
        } catch (error) {
            console.error('Failed to load invoices:', error);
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

    const formatDate = (date: string) => {
        return new Date(date).toLocaleDateString('en-US', {
            year: 'numeric',
            month: 'short',
            day: 'numeric',
        });
    };

    return (
        <div className="space-y-6 animate-slide-up">
            {/* Header */}
            <div className="flex items-center justify-between">
                <div>
                    <h1 className="text-2xl font-bold text-gray-900">Invoices</h1>
                    <p className="text-gray-500">Manage student invoices and fees</p>
                </div>
                <button className="btn btn-primary">
                    <Plus size={18} />
                    New Invoice
                </button>
            </div>

            {/* Filters */}
            <div className="card p-4">
                <div className="flex flex-col sm:flex-row gap-4">
                    <div className="relative flex-1">
                        <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size={18} />
                        <input
                            type="text"
                            placeholder="Search invoices..."
                            value={searchTerm}
                            onChange={(e) => setSearchTerm(e.target.value)}
                            className="input pl-10"
                        />
                    </div>
                    <button className="btn btn-secondary">
                        <Filter size={18} />
                        Filters
                    </button>
                    <button className="btn btn-secondary">
                        <Download size={18} />
                        Export
                    </button>
                </div>
            </div>

            {/* Table */}
            <div className="card overflow-hidden">
                {isLoading ? (
                    <div className="flex items-center justify-center h-48">
                        <div className="spinner" />
                    </div>
                ) : (
                    <table className="table">
                        <thead>
                            <tr>
                                <th>Invoice #</th>
                                <th>Student</th>
                                <th>Issued</th>
                                <th>Due Date</th>
                                <th>Total</th>
                                <th>Balance</th>
                                <th>Status</th>
                                <th></th>
                            </tr>
                        </thead>
                        <tbody>
                            {invoices.length === 0 ? (
                                <tr>
                                    <td colSpan={8} className="text-center py-8 text-gray-500">
                                        No invoices found
                                    </td>
                                </tr>
                            ) : (
                                invoices.map((invoice) => (
                                    <tr key={invoice.id}>
                                        <td className="font-medium">{invoice.invoice_number}</td>
                                        <td>{invoice.student_name}</td>
                                        <td>{formatDate(invoice.issued_date)}</td>
                                        <td>{formatDate(invoice.due_date)}</td>
                                        <td>{formatCurrency(invoice.total)}</td>
                                        <td>{formatCurrency(invoice.balance_due)}</td>
                                        <td>
                                            <span className={`badge ${statusColors[invoice.status] || ''}`}>
                                                {invoice.status}
                                            </span>
                                        </td>
                                        <td>
                                            <button className="text-primary hover:underline text-sm">View</button>
                                        </td>
                                    </tr>
                                ))
                            )}
                        </tbody>
                    </table>
                )}
            </div>
        </div>
    );
}
