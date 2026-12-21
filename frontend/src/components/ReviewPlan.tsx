import Link from "next/link";
import type { TopicMasterySummary } from "@/services/quizService";

export function ReviewPlan({ items }: { items: TopicMasterySummary[] }) {
  const now = Date.now();
  const reviews = items.filter(t => t.next_review_at).map(t => ({ ...t, due: Date.parse(t.next_review_at!) }))
    .sort((a, b) => a.due - b.due || a.current_mastery - b.current_mastery).slice(0, 3);
  if (!reviews.length) return null;
  return <section className="glass rounded-3xl p-6">
    <h2 className="text-xl font-semibold">Your next reviews</h2>
    <p className="mt-1 text-sm text-slate-400">Based on your last attempt and estimated memory retention. Complete a quiz to update the schedule.</p>
    {reviews.map(r => <div key={r.topic_title} className="mt-4 flex flex-wrap items-center gap-4 border-t border-white/10 pt-4">
      <div className="mr-auto"><h3 className="font-medium">{r.topic_title}</h3>
        <span className="text-sm text-slate-400">{Math.round(100*r.current_mastery)}% mastery · {r.due <= now ? "Due now" : new Date(r.due).toLocaleString()}</span>
      </div>
      <Link className="text-indigo-200" href={"/tutor?topic=" + encodeURIComponent(r.topic_title)}>Review concept</Link>
      <Link className="rounded-lg bg-indigo-500 px-3 py-2 text-white" href={"/quiz?topic=" + encodeURIComponent(r.topic_title)}>Retake quiz →</Link>
    </div>)}
  </section>;
}
