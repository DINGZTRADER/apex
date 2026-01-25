/**
 * Tenant Settings - Admin configuration page.
 */
export default function TenantSettings() {
    return (
        <div className="space-y-6 animate-slide-up">
            <div>
                <h1 className="text-2xl font-bold text-gray-900">Institution Settings</h1>
                <p className="text-gray-500">Configure your institution profile and settings</p>
            </div>

            <div className="card p-6">
                <h2 className="text-lg font-semibold text-gray-900 mb-4">General Information</h2>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div>
                        <label className="label">Institution Name</label>
                        <input type="text" className="input" placeholder="Enter name" />
                    </div>
                    <div>
                        <label className="label">Institution Code</label>
                        <input type="text" className="input" placeholder="e.g., ACAD001" disabled />
                    </div>
                    <div>
                        <label className="label">Timezone</label>
                        <select className="input" title="Select timezone">
                            <option>UTC</option>
                            <option>America/New_York</option>
                            <option>Europe/London</option>
                        </select>
                    </div>
                    <div>
                        <label className="label">Currency</label>
                        <select className="input" title="Select currency" defaultValue="UGX">
                            <option>UGX</option>
                            <option>USD</option>
                            <option>EUR</option>
                            <option>GBP</option>
                            <option>NGN</option>
                        </select>
                    </div>
                </div>
                <div className="mt-6 flex justify-end">
                    <button className="btn btn-primary">Save Changes</button>
                </div>
            </div>
        </div>
    );
}
