"use client";

import { useState, useEffect } from "react";
import {
  dashboard,
  competitors as competitorsApi,
  intelligence,
  LoginResponse,
  DashboardOverview,
  Competitor,
  Report,
  Suggestion,
} from "@/lib/api";
import { CompetitorList } from "./CompetitorList";
import { ReportViewer } from "./ReportViewer";
import { ContentCalendar } from "./ContentCalendar";

type Tab = "overview" | "competitors" | "reports" | "content";

interface Props {
  token: string;
  user: LoginResponse;
  onLogout: () => void;
}

export function DashboardView({ token, user, onLogout }: Props) {
  const [tab, setTab] = useState<Tab>("overview");
  const [overview, setOverview] = useState<DashboardOverview | null>(null);
  const [comps, setComps] = useState<Competitor[]>([]);
  const [reports, setReports] = useState<Report[]>([]);
  const [suggestions, setSuggestions] = useState<Suggestion[]>([]);
  const [pipelineRunning, setPipelineRunning] = useState(false);

  useEffect(() => {
    loadData();
  }, []);

  async function loadData() {
    try {
      const [ov, cs, rs, sg] = await Promise.all([
        dashboard.overview(token),
        competitorsApi.list(token),
        intelligence.reports(token),
        intelligence.suggestions(token),
      ]);
      setOverview(ov);
      setComps(cs);
      setReports(rs);
      setSuggestions(sg);
    } catch (err) {
      console.error("Failed to load dashboard data", err);
    }
  }

  async function runPipeline() {
    setPipelineRunning(true);
    try {
      await intelligence.runPipeline(token);
      await loadData();
    } catch (err) {
      console.error("Pipeline failed", err);
    } finally {
      setPipelineRunning(false);
    }
  }

  const tabs: { id: Tab; label: string }[] = [
    { id: "overview", label: "Overview" },
    { id: "competitors", label: "Competitors" },
    { id: "reports", label: "Reports" },
    { id: "content", label: "Content Plan" },
  ];

  return (
    <div className="min-h-screen">
      {/* Header */}
      <header className="border-b border-white/5 bg-[var(--bg-secondary)]">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
          <h1 className="text-xl font-bold">
            <span className="text-prism-400">Prism</span>
          </h1>
          <div className="flex items-center gap-4">
            {user.role !== "client" && (
              <button
                onClick={runPipeline}
                disabled={pipelineRunning}
                className="btn-primary text-sm"
              >
                {pipelineRunning ? "Running Analysis..." : "Run Intelligence Scan"}
              </button>
            )}
            <button onClick={onLogout} className="text-sm text-white/40 hover:text-white/70">
              Sign Out
            </button>
          </div>
        </div>

        {/* Tab nav */}
        <div className="mx-auto max-w-7xl px-6">
          <nav className="flex gap-1">
            {tabs.map((t) => (
              <button
                key={t.id}
                onClick={() => setTab(t.id)}
                className={`rounded-t-lg px-4 py-2.5 text-sm font-medium transition-colors ${
                  tab === t.id
                    ? "bg-[var(--bg-primary)] text-white"
                    : "text-white/40 hover:text-white/70"
                }`}
              >
                {t.label}
              </button>
            ))}
          </nav>
        </div>
      </header>

      {/* Content */}
      <main className="mx-auto max-w-7xl px-6 py-8">
        {tab === "overview" && <OverviewTab overview={overview} reports={reports} suggestions={suggestions} />}
        {tab === "competitors" && <CompetitorList competitors={comps} token={token} onUpdate={loadData} />}
        {tab === "reports" && <ReportViewer reports={reports} token={token} />}
        {tab === "content" && <ContentCalendar suggestions={suggestions} token={token} onUpdate={loadData} />}
      </main>
    </div>
  );
}

function OverviewTab({
  overview,
  reports,
  suggestions,
}: {
  overview: DashboardOverview | null;
  reports: Report[];
  suggestions: Suggestion[];
}) {
  if (!overview) return <p className="text-white/40">Loading...</p>;

  return (
    <div className="space-y-8">
      {/* Stat cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard label="Competitors Tracked" value={overview.competitors_tracked} />
        <StatCard label="Pending Content Ideas" value={overview.pending_suggestions} />
        <StatCard label="Reports Generated" value={reports.length} />
        <StatCard
          label="Latest Report"
          value={overview.latest_report.title || "None yet"}
          subtitle={overview.latest_report.created_at?.split("T")[0]}
        />
      </div>

      {/* Latest report summary */}
      {overview.latest_report.summary && (
        <div className="card">
          <h3 className="mb-2 text-lg font-semibold">Latest Intelligence Brief</h3>
          <p className="text-white/60">{overview.latest_report.summary}</p>
        </div>
      )}

      {/* Recent activity */}
      <div className="card">
        <h3 className="mb-4 text-lg font-semibold">Recent Agent Activity</h3>
        {overview.recent_activity.length === 0 ? (
          <p className="text-white/40">No activity yet. Run your first intelligence scan!</p>
        ) : (
          <div className="space-y-2">
            {overview.recent_activity.map((a, i) => (
              <div key={i} className="flex items-center justify-between rounded-lg bg-white/5 px-4 py-3">
                <div className="flex items-center gap-3">
                  <AgentBadge type={a.agent} />
                  <span className="capitalize">{a.agent} Agent</span>
                </div>
                <div className="flex items-center gap-3">
                  <StatusBadge status={a.status} />
                  <span className="text-sm text-white/40">
                    {a.started_at ? new Date(a.started_at).toLocaleString() : ""}
                  </span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Top content suggestions */}
      {suggestions.length > 0 && (
        <div className="card">
          <h3 className="mb-4 text-lg font-semibold">Top Content Suggestions</h3>
          <div className="space-y-3">
            {suggestions.slice(0, 5).map((s) => (
              <div key={s.id} className="rounded-lg bg-white/5 px-4 py-3">
                <div className="flex items-center justify-between">
                  <span className="font-medium">{s.title}</span>
                  <span className="rounded-full bg-prism-600/20 px-2 py-0.5 text-xs text-prism-300">
                    {s.platform}
                  </span>
                </div>
                {s.description && (
                  <p className="mt-1 text-sm text-white/50">{s.description}</p>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function StatCard({ label, value, subtitle }: { label: string; value: string | number; subtitle?: string }) {
  return (
    <div className="card">
      <p className="text-sm text-white/40">{label}</p>
      <p className="mt-1 text-2xl font-bold">{value}</p>
      {subtitle && <p className="mt-1 text-xs text-white/30">{subtitle}</p>}
    </div>
  );
}

function AgentBadge({ type }: { type: string }) {
  const colors: Record<string, string> = {
    scraper: "bg-blue-500/20 text-blue-300",
    analyst: "bg-purple-500/20 text-purple-300",
    strategist: "bg-amber-500/20 text-amber-300",
    reporter: "bg-green-500/20 text-green-300",
  };
  return (
    <span className={`rounded-full px-2 py-0.5 text-xs ${colors[type] || "bg-white/10 text-white/50"}`}>
      {type}
    </span>
  );
}

function StatusBadge({ status }: { status: string }) {
  const colors: Record<string, string> = {
    completed: "text-green-400",
    running: "text-amber-400",
    failed: "text-red-400",
  };
  return <span className={`text-sm ${colors[status] || "text-white/40"}`}>{status}</span>;
}
