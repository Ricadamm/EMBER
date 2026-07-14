"use client";
import { useState } from "react";
import UploadPanel from "@/components/UploadPanel";
import ResultsDashboard from "@/components/ResultsDashboard";
import type { AnalysisResponse } from "@/lib/types";

export default function Home() {
  const [result, setResult] = useState<AnalysisResponse | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleAnalyze(content: string, contentType: string) {
    setLoading(true);
    try {
      const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/v1/analyze/text`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ content, content_type: contentType }),
      });
      if (!res.ok) throw new Error(await res.text());
      setResult(await res.json());
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="min-h-screen bg-[#070711] text-white">
      {result ? (
        <ResultsDashboard result={result} onReset={() => setResult(null)} />
      ) : (
        <UploadPanel onAnalyze={handleAnalyze} loading={loading} />
      )}
    </main>
  );
}
