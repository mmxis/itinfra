"use client";

import { useState } from "react";
import { competitors as api, Competitor } from "@/lib/api";

interface Props {
  competitors: Competitor[];
  token: string;
  onUpdate: () => void;
}

export function CompetitorList({ competitors, token, onUpdate }: Props) {
  const [showAdd, setShowAdd] = useState(false);
  const [name, setName] = useState("");
  const [instagram, setInstagram] = useState("");
  const [linkedin, setLinkedin] = useState("");
  const [adding, setAdding] = useState(false);

  async function handleAdd(e: React.FormEvent) {
    e.preventDefault();
    setAdding(true);
    try {
      await api.add(token, {
        name,
        instagram_handle: instagram || null,
        linkedin_url: linkedin || null,
      });
      setName("");
      setInstagram("");
      setLinkedin("");
      setShowAdd(false);
      onUpdate();
    } catch (err) {
      console.error("Failed to add competitor", err);
    } finally {
      setAdding(false);
    }
  }

  async function handleRemove(id: string) {
    try {
      await api.remove(token, id);
      onUpdate();
    } catch (err) {
      console.error("Failed to remove competitor", err);
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-xl font-bold">Tracked Competitors</h2>
        <button onClick={() => setShowAdd(!showAdd)} className="btn-primary text-sm">
          + Add Competitor
        </button>
      </div>

      {/* Add form */}
      {showAdd && (
        <form onSubmit={handleAdd} className="card space-y-4">
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
            <div>
              <label className="mb-1 block text-sm text-white/60">Name *</label>
              <input
                value={name}
                onChange={(e) => setName(e.target.value)}
                className="w-full rounded-lg border border-white/10 bg-white/5 px-3 py-2 text-white outline-none focus:border-prism-500"
                required
              />
            </div>
            <div>
              <label className="mb-1 block text-sm text-white/60">Instagram Handle</label>
              <input
                value={instagram}
                onChange={(e) => setInstagram(e.target.value)}
                placeholder="@handle"
                className="w-full rounded-lg border border-white/10 bg-white/5 px-3 py-2 text-white outline-none focus:border-prism-500"
              />
            </div>
            <div>
              <label className="mb-1 block text-sm text-white/60">LinkedIn URL</label>
              <input
                value={linkedin}
                onChange={(e) => setLinkedin(e.target.value)}
                placeholder="https://linkedin.com/in/..."
                className="w-full rounded-lg border border-white/10 bg-white/5 px-3 py-2 text-white outline-none focus:border-prism-500"
              />
            </div>
          </div>
          <div className="flex gap-2">
            <button type="submit" disabled={adding} className="btn-primary text-sm">
              {adding ? "Adding..." : "Add Competitor"}
            </button>
            <button type="button" onClick={() => setShowAdd(false)} className="btn-secondary text-sm">
              Cancel
            </button>
          </div>
        </form>
      )}

      {/* Competitor list */}
      {competitors.length === 0 ? (
        <div className="card text-center">
          <p className="text-white/40">No competitors tracked yet. Add your first competitor to get started.</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {competitors.map((comp) => (
            <div key={comp.id} className="card">
              <div className="flex items-start justify-between">
                <h3 className="font-semibold">{comp.name}</h3>
                <button
                  onClick={() => handleRemove(comp.id)}
                  className="text-xs text-white/30 hover:text-red-400"
                >
                  Remove
                </button>
              </div>
              <div className="mt-3 space-y-1 text-sm text-white/50">
                {comp.instagram_handle && (
                  <p>IG: @{comp.instagram_handle}</p>
                )}
                {comp.linkedin_url && (
                  <p>LI: {comp.linkedin_url.replace("https://linkedin.com/in/", "").slice(0, 30)}</p>
                )}
                {!comp.instagram_handle && !comp.linkedin_url && (
                  <p>No social profiles configured</p>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
