export default function HomePage() {
  return (
    <main className="min-h-screen flex flex-col items-center justify-center p-8">
      <h1 className="text-5xl font-bold text-white mb-4">Talq</h1>
      <p className="text-xl text-gray-400 max-w-xl text-center mb-8">
        AI practice studio for high-stakes speaking. Record a take, get
        four-signal scoring and specific coaching cues, rehearse until you
        land it.
      </p>
      <div className="flex gap-4">
        <a
          href="/app"
          className="bg-accent text-white px-6 py-3 rounded-lg font-medium hover:opacity-90 transition"
        >
          Start practicing
        </a>
        <a
          href="/pricing"
          className="border border-gray-600 text-gray-300 px-6 py-3 rounded-lg font-medium hover:border-gray-400 transition"
        >
          View pricing
        </a>
      </div>
    </main>
  );
}