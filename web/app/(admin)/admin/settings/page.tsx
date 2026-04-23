export default function SettingsPage() {
  return (
    <div>
      <h1 className="text-2xl font-bold text-white mb-6">Organization Settings</h1>

      {/* SSO */}
      <section className="bg-surface rounded-lg border border-gray-800 p-6 mb-6">
        <h2 className="text-lg font-semibold text-white mb-4">Single Sign-On (SSO)</h2>
        <p className="text-gray-400 text-sm mb-4">
          Configure SAML/OIDC for your organization.
        </p>
        <button className="bg-gray-700 text-gray-300 px-4 py-2 rounded-md text-sm">
          Configure SSO
        </button>
      </section>

      {/* BYO Keys */}
      <section className="bg-surface rounded-lg border border-gray-800 p-6 mb-6">
        <h2 className="text-lg font-semibold text-white mb-4">AI Provider Keys (BYO)</h2>
        <p className="text-gray-400 text-sm mb-4">
          Provide your own API keys to route scoring through your accounts.
          Keys are encrypted at rest.
        </p>
        <div className="space-y-4">
          <KeyInput label="Claude (Anthropic)" placeholder="sk-ant-..." />
          <KeyInput label="OpenAI" placeholder="sk-..." />
          <KeyInput label="Gemini (Google)" placeholder="AI..." />
        </div>
        <button className="mt-4 bg-accent text-white px-4 py-2 rounded-md text-sm font-medium hover:opacity-90">
          Save Keys
        </button>
      </section>

      {/* Billing */}
      <section className="bg-surface rounded-lg border border-gray-800 p-6">
        <h2 className="text-lg font-semibold text-white mb-4">Billing</h2>
        <p className="text-gray-400 text-sm">
          Enterprise billing is managed via invoice. Contact your account manager
          for changes.
        </p>
      </section>
    </div>
  );
}

function KeyInput({ label, placeholder }: { label: string; placeholder: string }) {
  return (
    <div>
      <label className="block text-sm text-gray-400 mb-1">{label}</label>
      <input
        type="password"
        placeholder={placeholder}
        className="w-full bg-bg border border-gray-700 rounded-md px-3 py-2 text-white text-sm placeholder-gray-600 focus:outline-none focus:border-accent"
      />
    </div>
  );
}
