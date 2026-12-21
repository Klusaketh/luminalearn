"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { API_BASE, apiFetch, readErrorDetail } from "@/services/apiClient";

type Score = { correct: number; total: number };
type Room = {
  id: string;
  name: string;
  code?: string;
  topics: string[];
  roster?: { name: string; scores: Record<string, Score> }[];
};

const input = "rounded-xl border border-white/15 bg-black/25 px-4 py-3 text-white min-w-0";
const button = "rounded-xl bg-indigo-500 px-5 py-3 font-semibold text-white hover:bg-indigo-400 disabled:opacity-50";

export default function Classrooms({ teacher = false }: { teacher?: boolean }) {
  const [rooms, setRooms] = useState<Room[]>([]);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(true);
  const [name, setName] = useState("");
  const [topics, setTopics] = useState("");
  const refresh = useCallback(async (path = "", body?: object, leave = false) => {
    setBusy(true);
    setError("");
    try {
      const base = API_BASE + "/classrooms";
      if (body || leave) {
        const res = await apiFetch(base + path, {
          method: leave ? "DELETE" : "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(body),
        });
        if (!res.ok) throw new Error(await readErrorDetail(res, "Check your class details."));
        setName("");
        setTopics("");
      }
      const list = await apiFetch(base);
      if (!list.ok) throw new Error("Unable to load classes.");
      setRooms(await list.json());
    } catch (e) {
      setError(e instanceof Error ? e.message : "Please retry.");
    } finally {
      setBusy(false);
    }
  }, []);
  useEffect(() => { void refresh(); }, [refresh]);

  return <section className="glass space-y-5 rounded-3xl p-5 sm:p-7">
    <div className="flex items-center justify-between gap-3">
      <h2 className="text-xl font-semibold">{teacher ? "Build a class plan" : "My classes"}</h2>
      <button className="text-sm text-indigo-300" disabled={busy} onClick={() => void refresh()}>Refresh</button>
    </div>
    <p className="text-sm text-slate-300">{teacher
      ? "Choose up to 16 quiz topics, one per line. Share the invitation code privately. Offline topics include Algorithms, Calculus, Linear Algebra, Probability, SQL JOINs and Python Lists."
      : "Joining shares your name and future quiz accuracy for the listed topics with the teacher, including independent attempts on those topics. Leaving removes access."}</p>
    <form className="flex flex-col gap-3 sm:flex-row sm:items-start" onSubmit={e => {
      e.preventDefault();
      if (teacher) void refresh("", { name: name.trim(), topics: topics.split("\n").map(t => t.trim()).filter(Boolean) });
      else void refresh("/join", { code: name.trim() });
    }}>
      <input className={input} aria-label={teacher ? "Class name" : "Invitation code"} value={name} required maxLength={teacher ? 80 : 32}
        placeholder={teacher ? "Class name" : "Invitation code"} onChange={e => setName(e.target.value)} />
      {teacher && <textarea required aria-label="Quiz topics" className={input + " flex-1"} rows={3} placeholder={"Python Lists\nAlgorithms"} value={topics} onChange={e => setTopics(e.target.value)} />}
      <button disabled={busy || !name.trim() || (teacher && !topics.trim())} className={button}>{teacher ? "Create class" : "Join class"}</button>
    </form>
    {busy && <p role="status">Updating classes…</p>}
    {error && <p role="alert" className="text-rose-300">{error}</p>}
    {rooms.map(room => <article key={room.id} className="min-w-0 space-y-4 border-t border-white/10 pt-5">
      <h3 className="break-words text-lg font-medium">{room.name}</h3>
      {teacher ? <>
        <p className="text-sm text-slate-300">Invitation code <code className="select-all rounded bg-indigo-400/10 px-2 py-1 text-indigo-200">{room.code}</code></p>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <caption className="mb-3 text-left text-slate-400">Quiz accuracy since joining · {room.roster?.length} students · Correct / attempted · — means no data</caption>
            <thead><tr><th className="p-3">Student</th>{room.topics.map(t => <th key={t} className="min-w-32 p-3">{t}</th>)}</tr></thead>
            <tbody>{room.roster?.map((student, i) => <tr key={i}><th className="p-3">{student.name}</th>
              {room.topics.map(t => {
                const s = student.scores[t];
                if (!s) return <td className="p-3 text-slate-500" key={t}>—</td>;
                const pct = Math.round(100 * s.correct / s.total);
                return <td key={t} className={"p-3 tabular-nums " + (pct < 60 ? "bg-rose-400/15 text-rose-200" : pct < 80 ? "bg-amber-400/15 text-amber-200" : "bg-emerald-400/15 text-emerald-200")}>{pct}% ({s.correct}/{s.total})</td>;
              })}</tr>)}</tbody>
          </table>
        </div>
      </> : <>
        <div className="flex flex-wrap gap-2">{room.topics.map(t => <Link key={t} href={"/quiz?topic=" + encodeURIComponent(t)} className="rounded-lg bg-indigo-400/15 px-3 py-2 text-indigo-200">{t} →</Link>)}</div>
        <button type="button" className="text-sm text-slate-400" disabled={busy} onClick={() => { if (window.confirm("Leave this class and stop sharing progress?")) void refresh("/" + room.id, undefined, true); }}>Leave class</button>
      </>}
    </article>)}
  </section>;
}
