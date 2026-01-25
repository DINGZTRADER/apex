/**
 * Portal Invoices - Student view of their invoices.
 */
import { useAuthStore } from '@/stores/auth';

import { useState, useEffect } from 'react';
import { Download, FileText } from 'lucide-react';
import { api } from '@/api/client';

interface Invoice {
    id: string;
    invoice_number: string;
    description: string;
    issued_date: string;
    due_date: string;
    balance_due: number;
    status: string;
}

const statusColors: Record<string, string> = {
    paid: 'badge-success',
    pending: 'badge-warning',
    overdue: 'badge-danger',
    cancelled: 'badge-gray',
};

export default function PortalInvoices() {
    const [invoices, setInvoices] = useState<Invoice[]>([]);
    const [isLoading, setIsLoading] = useState(true);
    const { tenant } = useAuthStore();

    useEffect(() => {
        loadInvoices();
    }, []);

    const loadInvoices = async () => {
        try {
            const response = await api.students.portal.invoices();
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
            <div>
                <h1 className="text-2xl font-bold text-gray-900">My Invoices</h1>
                <p className="text-gray-500">View your fee statements and invoices</p>
            </div>

            {isLoading ? (
                <div className="flex items-center justify-center h-48">
                    <div className="spinner" />
                </div>
            ) : invoices.length === 0 ? (
                <div className="card p-12 text-center">
                    <FileText className="w-12 h-12 text-gray-300 mx-auto" />
                    <h3 className="text-lg font-medium text-gray-900 mt-4">No invoices yet</h3>
                    <p className="text-gray-500 mt-1">Your invoices will appear here when issued</p>
                </div>
            ) : (
                <div className="space-y-4">
                    {invoices.map((invoice) => (
                        <div key={invoice.id} className="card p-4 sm:p-6">
                            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                                <div>
                                    <div className="flex items-center gap-2">
                                        <h3 className="font-semibold text-gray-900">{invoice.invoice_number}</h3>
                                        <span className={`badge ${statusColors[invoice.status] || ''}`}>
                                            {invoice.status}
                                        </span>
                                    </div>
                                    <p className="text-sm text-gray-500 mt-1">{invoice.description}</p>
                                    <div className="flex gap-4 mt-2 text-sm text-gray-500">
                                        <span>Issued: {formatDate(invoice.issued_date)}</span>
                                        <span>Due: {formatDate(invoice.due_date)}</span>
                                    </div>
                                </div>

                                <div className="flex items-center gap-4">
                                    <div className="text-right">
                                        <p className="text-2xl font-bold text-gray-900">
                                            {formatCurrency(invoice.balance_due)}
                                        </p>
                                        <p className="text-sm text-gray-500">Balance Due</p>
                                    </div>
                                    <button className="btn btn-secondary p-2" title="Download invoice">
                                        <Download size={18} />
                                    </button>
                                </div>
                            </div>

                            {invoice.balance_due > 0 && (
                                <div className="mt-4 pt-4 border-t border-gray-100 flex justify-end">
                                    <button className="btn btn-primary">Pay Now</button>
                                </div>
                            )}
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
}
