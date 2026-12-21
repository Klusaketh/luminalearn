"use client";

import Link from "next/link";
import { useState } from "react";
import { API_BASE, apiFetch, readErrorDetail } from "@/services/apiClient";

export function TopicGuide({ id, title }: { id: string; title: string }) {
  const [guide, setGuide] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  async function load() {
    setBusy(true);
    setError("");
    try {
      const response = await apiFetch(API_BASE + "/content/topics/" + id + "/guide", { method: "POST", timeoutMs: 32000 });
      if (!response.ok) throw new Error(await readErrorDetail(response, "Guide unavailable."));
      setGuide((await response.json()).guide);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Try again later.");
    } finally {
      setBusy(false);
    }
  }
  const params = new URLSearchParams({ topic: title, q: "Teach me " + title + " with one worked example. Then ask me a question and wait for my answer." });
  return <div className="mt-3 space-y-4 rounded-2xl border border-indigo-400/25 bg-indigo-500/5 p-5">
    <p className="text-sm text-slate-300">The full lesson is pending. You can study with an AI guide now. Check its examples against your course notes.</p>
    {guide && <div className="whitespace-pre-wrap break-words leading-7">{guide}</div>}
    {error && <p role="alert" className="text-rose-300">{error}</p>}
    <div className="flex flex-wrap items-center gap-4">
      {!guide && <button className="rounded-xl bg-indigo-500 px-4 py-2 font-semibold text-white disabled:opacity-50" disabled={busy} onClick={load}>{busy ? "Preparing guide…" : "Generate AI guide"}</button>}
      <Link className="text-indigo-200" href={"/tutor?" + params}>Study with tutor →</Link>
    </div>
  </div>;
}
