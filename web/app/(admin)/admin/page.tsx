export default function AdminDashboard() {
  return (
    <div>
      <h1 className="text-2xl font-bold text-white mb-6">Organization Dashboard</h1>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <StatCard label="Active Speakers" value="—" />
        <StatCard label="Takes This Month" value="—" />
        <StatCard label="Avg Score" value="—" />
      </div>
      <div className="mt-8">
        <h2 className="text-lg font-semibold text-gray-300 mb-4">Recent Activity</h2>
        <p className="text-gray-500">Connect to the backend to see org activity.</p>
      </div>
    </div>
  );
}

function StatCard({ label, value }: { label: string; value: string }) {
  return (
    <div className="bg-surface rounded-lg p-6 border border-gray-800">
      <p className="text-sm text-gray-400">{label}</p>
      <p className="text-3xl font-bold text-white mt-1">{value}</p>
    </div>
  );
}