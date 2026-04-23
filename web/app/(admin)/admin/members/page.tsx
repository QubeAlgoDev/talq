export default function MembersPage() {
  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold text-white">Members</h1>
        <button className="bg-accent text-white px-4 py-2 rounded-md text-sm font-medium hover:opacity-90">
          Invite Member
        </button>
      </div>
      <div className="bg-surface rounded-lg border border-gray-800">
        <table className="w-full">
          <thead>
            <tr className="border-b border-gray-800">
              <th className="text-left p-4 text-sm text-gray-400 font-medium">Email</th>
              <th className="text-left p-4 text-sm text-gray-400 font-medium">Role</th>
              <th className="text-left p-4 text-sm text-gray-400 font-medium">Takes</th>
              <th className="text-left p-4 text-sm text-gray-400 font-medium">Joined</th>
              <th className="p-4"></th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td className="p-4 text-gray-500 text-center" colSpan={5}>
                Connect to the backend to manage members.
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  );
}
