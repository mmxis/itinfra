"use client";

import { useState } from "react";
import { intelligence, Report } from "@/lib/api";

interface Props {
  reports: Report[];
  token: string;
}

export function ReportViewer({ reports, token }: Props) {
  const [selectedReport, setSelectedReport] = useState<(Report & { full_content?: Record<string, unknown> }) | null>(null);
  const [loading, setLoading] = useState(false);

  async function viewReport(id: string) {
    setLoading(true);
    try {
      const full = await intelligence.report(token, id);
      setSelectedReport(full);
    } catch (err) {
      console.error("Failed to load report", err);
    } finally {
      setLoading(false);
    }
  }

  if (selectedReport?.full_content) {
    return <ReportDetail report={selectedReport} onBack={() => setSelectedReport(null)} />;
  }

  return (
    <div className="space-y-6">
      <h2 className="text-xl font-bold">Intelligence Reports</h2>

      {reports.length === 0 ? (
        <div className="card text-center">
          <p className="text-white/40">No reports yet. Run your first intelligence scan to generate one.</p>
        </div>
      ) : (
        <div className="space-y-3">
          {reports.map((r) => (
            <div key={r.id} className="card flex items-center justify-between">
              <div>
                <h3 className="font-semibold">{r.title}</h3>
                <div className="mt-1 flex items-center gap-3 text-sm text-white/40">
                  <span className="capitalize">{r.report_type}</span>
                  <span>{r.created_at.split("T")[0]}</span>
                  <span
                    className={
                      r.status === "ready" ? "text-green-400" : r.status === "failed" ? "text-red-400" : "text-amber-400"
                    }
                  >
                    {r.status}
                  </span>
                </div>
                {r.summary && <p className="mt-2 text-sm text-white/60">{r.summary}</p>}
              </div>
              <div className="flex gap-2">
                {r.google_doc_url && (
                  <a
                    href={r.google_doc_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="btn-secondary text-sm"
                  >
                    Google Doc
                  </a>
                )}
                <button onClick={() => viewReport(r.id)} disabled={loading} className="btn-primary text-sm">
                  View
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function ReportDetail({
  report,
  onBack,
}: {
  report: Report & { full_content?: Record<string, unknown> };
  onBack: () => void;
}) {
  const content = report.full_content || {};
  const exec = (content.executive_summary || {}) as Record<string, unknown>;
  const playbook = (content.this_weeks_playbook || []) as Array<Record<string, unknown>>;
  const lookAhead = (content.looking_ahead || {}) as Record<string, unknown>;

  return (
    <div className="space-y-6">
      <button onClick={onBack} className="text-sm text-prism-400 hover:text-prism-300">
        &larr; Back to Reports
      </button>

      <div className="card">
        <h2 className="text-2xl font-bold">{report.title}</h2>
        <p className="mt-1 text-sm text-white/40">{report.created_at.split("T")[0]}</p>
      </div>

      {/* Executive Summary */}
      {exec && (
        <div className="card">
          <h3 className="mb-3 text-lg font-semibold">Executive Summary</h3>
          <p className="text-lg text-prism-300">{exec.headline as string}</p>
          <div className="mt-4 space-y-2">
            {((exec.key_findings || []) as string[]).map((f, i) => (
              <div key={i} className="flex items-start gap-2">
                <span className="mt-1 h-1.5 w-1.5 shrink-0 rounded-full bg-prism-400" />
                <span className="text-white/70">{f}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Playbook */}
      {playbook.length > 0 && (
        <div className="card">
          <h3 className="mb-4 text-lg font-semibold">This Week&#39;s Playbook</h3>
          <div className="space-y-3">
            {playbook.map((item, i) => (
              <div key={i} className="rounded-lg bg-white/5 p-4">
                <div className="flex items-center justify-between">
                  <span className="font-medium">
                    #{item.priority as number} {item.action as string}
                  </span>
                  <span className="rounded-full bg-prism-600/20 px-2 py-0.5 text-xs text-prism-300">
                    {item.platform as string}
                  </span>
                </div>
                <p className="mt-1 text-sm text-white/50">{item.expected_impact as string}</p>
                <p className="mt-1 text-xs text-white/30">Deadline: {item.deadline as string}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Looking Ahead */}
      {lookAhead && (
        <div className="card">
          <h3 className="mb-3 text-lg font-semibold">Looking Ahead</h3>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
            <div>
              <h4 className="mb-2 text-sm font-medium text-white/40">Trends to Watch</h4>
              {((lookAhead.trends_to_watch || []) as string[]).map((t, i) => (
                <p key={i} className="text-sm text-white/60">{t}</p>
              ))}
            </div>
            <div>
              <h4 className="mb-2 text-sm font-medium text-white/40">Opportunities</h4>
              {((lookAhead.upcoming_opportunities || []) as string[]).map((o, i) => (
                <p key={i} className="text-sm text-green-300/70">{o}</p>
              ))}
            </div>
            <div>
              <h4 className="mb-2 text-sm font-medium text-white/40">Risks</h4>
              {((lookAhead.risks || []) as string[]).map((r, i) => (
                <p key={i} className="text-sm text-red-300/70">{r}</p>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
