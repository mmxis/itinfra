"use client";

import { intelligence, Suggestion } from "@/lib/api";

interface Props {
  suggestions: Suggestion[];
  token: string;
  onUpdate: () => void;
}

export function ContentCalendar({ suggestions, token, onUpdate }: Props) {
  async function updateStatus(id: string, status: string) {
    try {
      await intelligence.updateSuggestionStatus(token, id, status);
      onUpdate();
    } catch (err) {
      console.error("Failed to update status", err);
    }
  }

  const grouped = {
    new: suggestions.filter((s) => s.status === "new"),
    accepted: suggestions.filter((s) => s.status === "accepted"),
    scheduled: suggestions.filter((s) => s.status === "scheduled"),
    dismissed: suggestions.filter((s) => s.status === "dismissed"),
  };

  return (
    <div className="space-y-6">
      <h2 className="text-xl font-bold">Content Suggestions</h2>
      <p className="text-sm text-white/40">
        AI-generated content ideas based on competitive analysis. Accept the ones you like,
        dismiss the rest, and schedule them into your calendar.
      </p>

      {suggestions.length === 0 ? (
        <div className="card text-center">
          <p className="text-white/40">
            No content suggestions yet. Run an intelligence scan to generate personalized ideas.
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
          {/* New / Inbox */}
          <div>
            <h3 className="mb-3 text-sm font-semibold uppercase tracking-wider text-white/40">
              New ({grouped.new.length})
            </h3>
            <div className="space-y-3">
              {grouped.new.map((s) => (
                <SuggestionCard key={s.id} suggestion={s} onStatus={updateStatus} showActions />
              ))}
            </div>
          </div>

          {/* Accepted */}
          <div>
            <h3 className="mb-3 text-sm font-semibold uppercase tracking-wider text-green-400/60">
              Accepted ({grouped.accepted.length})
            </h3>
            <div className="space-y-3">
              {grouped.accepted.map((s) => (
                <SuggestionCard key={s.id} suggestion={s} onStatus={updateStatus} />
              ))}
            </div>
          </div>

          {/* Scheduled */}
          <div>
            <h3 className="mb-3 text-sm font-semibold uppercase tracking-wider text-prism-400/60">
              Scheduled ({grouped.scheduled.length})
            </h3>
            <div className="space-y-3">
              {grouped.scheduled.map((s) => (
                <SuggestionCard key={s.id} suggestion={s} onStatus={updateStatus} />
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function SuggestionCard({
  suggestion: s,
  onStatus,
  showActions = false,
}: {
  suggestion: Suggestion;
  onStatus: (id: string, status: string) => void;
  showActions?: boolean;
}) {
  const priorityColors: Record<string, string> = {
    high: "border-l-amber-400",
    urgent: "border-l-red-400",
    medium: "border-l-prism-400",
    low: "border-l-white/20",
  };

  return (
    <div className={`card border-l-4 ${priorityColors[s.priority] || "border-l-white/10"}`}>
      <div className="flex items-start justify-between gap-2">
        <h4 className="font-medium leading-tight">{s.title}</h4>
        <span className="shrink-0 rounded-full bg-white/10 px-2 py-0.5 text-xs text-white/50">
          {s.platform}
        </span>
      </div>

      {s.description && <p className="mt-2 text-sm text-white/50">{s.description}</p>}

      {s.ai_reasoning && (
        <p className="mt-2 text-xs text-prism-300/60">
          <span className="font-medium">Gap:</span> {s.ai_reasoning}
        </p>
      )}

      {showActions && (
        <div className="mt-3 flex gap-2">
          <button
            onClick={() => onStatus(s.id, "accepted")}
            className="rounded bg-green-600/20 px-2 py-1 text-xs text-green-300 hover:bg-green-600/30"
          >
            Accept
          </button>
          <button
            onClick={() => onStatus(s.id, "scheduled")}
            className="rounded bg-prism-600/20 px-2 py-1 text-xs text-prism-300 hover:bg-prism-600/30"
          >
            Schedule
          </button>
          <button
            onClick={() => onStatus(s.id, "dismissed")}
            className="rounded bg-white/5 px-2 py-1 text-xs text-white/30 hover:bg-white/10"
          >
            Dismiss
          </button>
        </div>
      )}
    </div>
  );
}
