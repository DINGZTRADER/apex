/**
 * Students List Page.
 */
import { useState, useEffect } from 'react';
import { Plus, Search, Filter, MoreHorizontal } from 'lucide-react';
import { api } from '@/api/client';

interface Student {
    id: string;
    student_id: string;
    first_name: string;
    last_name: string;
    email: string;
    program: string;
    class_level: string;
    status: string;
}

const statusColors: Record<string, string> = {
    active: 'badge-success',
    inactive: 'badge-warning',
    graduated: 'badge-info',
    withdrawn: 'badge-danger',
};

export default function StudentsPage() {
    const [students, setStudents] = useState<Student[]>([]);
    const [isLoading, setIsLoading] = useState(true);
    const [searchTerm, setSearchTerm] = useState('');

    useEffect(() => {
        loadStudents();
    }, []);

    const loadStudents = async () => {
        try {
            const response = await api.students.list({ search: searchTerm });
            setStudents(response.data);
        } catch (error) {
            console.error('Failed to load students:', error);
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div className="space-y-6 animate-slide-up">
            {/* Header */}
            <div className="flex items-center justify-between">
                <div>
                    <h1 className="text-2xl font-bold text-gray-900">Students</h1>
                    <p className="text-gray-500">Manage student records and enrollment</p>
                </div>
                <button className="btn btn-primary">
                    <Plus size={18} />
                    Add Student
                </button>
            </div>

            {/* Filters */}
            <div className="card p-4">
                <div className="flex flex-col sm:flex-row gap-4">
                    <div className="relative flex-1">
                        <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size={18} />
                        <input
                            type="text"
                            placeholder="Search by name, ID, or email..."
                            value={searchTerm}
                            onChange={(e) => setSearchTerm(e.target.value)}
                            className="input pl-10"
                        />
                    </div>
                    <button className="btn btn-secondary">
                        <Filter size={18} />
                        Filters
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
                                <th>Student ID</th>
                                <th>Name</th>
                                <th>Email</th>
                                <th>Program</th>
                                <th>Class</th>
                                <th>Status</th>
                                <th></th>
                            </tr>
                        </thead>
                        <tbody>
                            {students.length === 0 ? (
                                <tr>
                                    <td colSpan={7} className="text-center py-8 text-gray-500">
                                        No students found
                                    </td>
                                </tr>
                            ) : (
                                students.map((student) => (
                                    <tr key={student.id}>
                                        <td className="font-medium">{student.student_id}</td>
                                        <td>{`${student.first_name} ${student.last_name}`}</td>
                                        <td>{student.email}</td>
                                        <td>{student.program || '-'}</td>
                                        <td>{student.class_level || '-'}</td>
                                        <td>
                                            <span className={`badge ${statusColors[student.status] || ''}`}>
                                                {student.status}
                                            </span>
                                        </td>
                                        <td>
                                            <button className="p-1 hover:bg-gray-100 rounded" title="More options">
                                                <MoreHorizontal size={18} className="text-gray-400" />
                                            </button>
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
