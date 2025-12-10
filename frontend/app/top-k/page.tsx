"use client";

import { useState } from "react";

type TopKHotel = {
  hotel_name: string;
  review: string;
};

export default function TopKPage() {
  const [query, setQuery] = useState("");
  const [k, setK] = useState(3);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<TopKHotel[]>([]);
  const [error, setError] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setResult([]);

    if (!query.trim()) {
      setError("Please enter a query.");
      return;
    }
    if (k < 1) {
      setError("K must be >= 1");
      return;
    }

    setLoading(true);

    try {
      const res = await fetch("http://localhost:8000/topk", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query, k }),
      });

      const data = await res.json();

      if (!res.ok) {
        setError(data.detail || "Server error");
      } else {
        setResult(data.top_k_hotels);
      }
    } catch (err) {
      setError("Backend not reachable. Start FastAPI!");
      console.error(err);
    }

    setLoading(false);
  };

  return (
    <div className="min-h-screen flex flex-col items-center bg-gray-100 p-6 text-gray-900">
      <div className="bg-white p-6 rounded-xl shadow-md w-full max-w-xl text-gray-900">
        <h1 className="text-2xl font-bold mb-4 text-center">Top-K Hotel Selector</h1>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block font-medium">Query</label>
            <input
              type="text"
              className="w-full border rounded p-2 text-gray-900"
              placeholder="e.g. rooftop pool and city view"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              required
            />
          </div>

          <div>
            <label className="block font-medium">K Value</label>
            <input
              type="number"
              className="w-full border rounded p-2 text-gray-900"
              min={1}
              value={k}
              onChange={(e) => setK(Number(e.target.value))}
              required
            />
          </div>

          {error && <p className="text-red-600 text-sm">{error}</p>}

          <button
            type="submit"
            className="w-full bg-blue-600 text-white py-2 rounded hover:bg-blue-700"
            disabled={loading}
          >
            {loading ? "Finding…" : "Find Top-K"}
          </button>
        </form>

        {result.length > 0 && (
          <div className="mt-6">
            <h2 className="text-xl font-bold mb-2 text-center">Top-K Hotels:</h2>
            <ul className="space-y-3">
              {result.map((h, i) => (
                <li key={i} className="bg-gray-200 p-3 rounded-md">
                  <p className="font-semibold">{i + 1}. {h.hotel_name}</p>
                  <p className="text-sm mt-1">{h.review.slice(0, 150)}...</p>
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </div>
  );
}
