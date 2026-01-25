/**
 * Roles & Permissions - RBAC configuration.
 */
export default function RolesPermissions() {
    const roles = [
        { name: 'Owner', description: 'Full system access', isSystem: true },
        { name: 'Admin', description: 'Administrative access', isSystem: true },
        { name: 'Finance', description: 'Finance module access', isSystem: false },
        { name: 'Teacher', description: 'Academic management', isSystem: false },
        { name: 'Student', description: 'Portal access only', isSystem: true },
        { name: 'Parent', description: 'Portal access only', isSystem: true },
    ];

    return (
        <div className="space-y-6 animate-slide-up">
            <div className="flex items-center justify-between">
                <div>
                    <h1 className="text-2xl font-bold text-gray-900">Roles & Permissions</h1>
                    <p className="text-gray-500">Manage user roles and access control</p>
                </div>
                <button className="btn btn-primary">Add Role</button>
            </div>

            <div className="card overflow-hidden">
                <table className="table">
                    <thead>
                        <tr>
                            <th>Role</th>
                            <th>Description</th>
                            <th>Type</th>
                            <th>Users</th>
                            <th></th>
                        </tr>
                    </thead>
                    <tbody>
                        {roles.map((role) => (
                            <tr key={role.name}>
                                <td className="font-medium">{role.name}</td>
                                <td className="text-gray-500">{role.description}</td>
                                <td>
                                    <span className={`badge ${role.isSystem ? 'badge-info' : 'badge-success'}`}>
                                        {role.isSystem ? 'System' : 'Custom'}
                                    </span>
                                </td>
                                <td>-</td>
                                <td>
                                    <button className="text-primary hover:underline text-sm">
                                        Edit Permissions
                                    </button>
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>
        </div>
    );
}
