"use client";

import Link from "next/link";

export default function Home() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center p-24">
      <div className="z-10 w-full max-w-5xl items-center justify-center text-center">
        <h1 className="text-4xl font-bold mb-4">Speech Translator</h1>
        <p className="text-lg text-gray-600 mb-8">
          End-to-end speech translation application
        </p>
        <Link href="/upload">
          <button className="bg-purple-600 hover:bg-purple-700 text-white font-bold py-3 px-8 rounded-lg text-lg transition-colors">
            Start Translation
          </button>
        </Link>
      </div>
    </main>
  );
}
