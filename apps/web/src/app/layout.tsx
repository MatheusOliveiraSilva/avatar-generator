import type { Metadata } from "next";
import { Inter } from "next/font/google";
import Link from "next/link";
import "./globals.css";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "Avatar Video Generator",
  description: "Generate AI-powered short-form videos with fictional avatars",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className={inter.className}>
        <div className="min-h-screen flex flex-col">
          <header className="border-b bg-white">
            <div className="container mx-auto px-4 py-4">
              <nav className="flex items-center justify-between">
                <Link href="/" className="text-2xl font-bold text-gray-900">
                  🎬 Avatar Video Generator
                </Link>
                <div className="flex gap-6">
                  <Link 
                    href="/" 
                    className="text-gray-600 hover:text-gray-900 transition"
                  >
                    Avatares
                  </Link>
                  <Link 
                    href="/jobs" 
                    className="text-gray-600 hover:text-gray-900 transition"
                  >
                    Vídeos
                  </Link>
                </div>
              </nav>
            </div>
          </header>
          <main className="flex-1 bg-gray-50">
            {children}
          </main>
          <footer className="border-t bg-white py-4">
            <div className="container mx-auto px-4 text-center text-sm text-gray-600">
              Avatar Video Generator - Powered by AI
            </div>
          </footer>
        </div>
      </body>
    </html>
  );
}

