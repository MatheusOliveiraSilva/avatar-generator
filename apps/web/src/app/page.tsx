import Link from "next/link";

export default function HomePage() {
  return (
    <main className="min-h-screen bg-gradient-to-b from-gray-50 to-gray-100 dark:from-gray-900 dark:to-gray-800">
      <div className="container mx-auto px-4 py-16">
        <div className="text-center mb-16">
          <h1 className="text-5xl font-bold mb-4 bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
            Avatar Video Generator
          </h1>
          <p className="text-xl text-gray-600 dark:text-gray-300">
            Generate AI-powered short-form videos with fictional avatars
          </p>
        </div>

        <div className="grid md:grid-cols-3 gap-8 max-w-5xl mx-auto">
          <Link
            href="/agents"
            className="block p-8 bg-white dark:bg-gray-800 rounded-lg shadow-lg hover:shadow-xl transition-shadow"
          >
            <div className="text-4xl mb-4">🤖</div>
            <h2 className="text-2xl font-bold mb-2">Agents</h2>
            <p className="text-gray-600 dark:text-gray-300">
              Create and manage your AI avatars with unique personas
            </p>
          </Link>

          <Link
            href="/voices"
            className="block p-8 bg-white dark:bg-gray-800 rounded-lg shadow-lg hover:shadow-xl transition-shadow"
          >
            <div className="text-4xl mb-4">🎤</div>
            <h2 className="text-2xl font-bold mb-2">Voices</h2>
            <p className="text-gray-600 dark:text-gray-300">
              Register and manage voices for your avatars
            </p>
          </Link>

          <Link
            href="/jobs"
            className="block p-8 bg-white dark:bg-gray-800 rounded-lg shadow-lg hover:shadow-xl transition-shadow"
          >
            <div className="text-4xl mb-4">🎬</div>
            <h2 className="text-2xl font-bold mb-2">Jobs</h2>
            <p className="text-gray-600 dark:text-gray-300">
              View and track your video generation jobs
            </p>
          </Link>
        </div>

        <div className="mt-16 text-center">
          <div className="inline-block p-4 bg-blue-100 dark:bg-blue-900 rounded-lg">
            <p className="text-sm text-gray-700 dark:text-gray-300">
              <strong>Phase 0 Complete:</strong> Frontend scaffold and backend
              API are ready
            </p>
          </div>
        </div>
      </div>
    </main>
  );
}

