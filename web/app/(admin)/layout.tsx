export default function AdminLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="min-h-screen flex">
      {/* Sidebar */}
      <aside className="w-64 bg-surface border-r border-gray-800 p-4">
        <h2 className="text-lg font-bold text-white mb-6">Talq Admin</h2>
        <nav className="space-y-2">
          <a href="/admin" className="block px-3 py-2 text-gray-300 hover:text-white hover:bg-gray-800 rounded-md">
            Dashboard
          </a>
          <a href="/admin/members" className="block px-3 py-2 text-gray-300 hover:text-white hover:bg-gray-800 rounded-md">
            Members
          </a>
          <a href="/admin/briefings" className="block px-3 py-2 text-gray-300 hover:text-white hover:bg-gray-800 rounded-md">
            Briefings
          </a>
          <a href="/admin/analytics" className="block px-3 py-2 text-gray-300 hover:text-white hover:bg-gray-800 rounded-md">
            Analytics
          </a>
          <a href="/admin/settings" className="block px-3 py-2 text-gray-300 hover:text-white hover:bg-gray-800 rounded-md">
            Settings
          </a>
        </nav>
      </aside>
      {/* Main content */}
      <main className="flex-1 p-8">{children}</main>
    </div>
  );
}