"use client";
import { useEffect, useState } from "react";
import { Search, Phone, Calendar, Clock, ChevronRight, User } from "lucide-react";

const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

interface Patient {
  id: string;
  name: string;
  phone_number: string;
  dob: string;
  insurance_provider: string | null;
  preferences: Record<string, string>;
  interaction_count: number;
  last_interaction_at: string | null;
}

interface Interaction {
  id: string;
  intent: string | null;
  outcome: string | null;
  specialty: string | null;
  duration_seconds: number | null;
  appointment_booked: boolean;
  started_at: string;
  transcript: Array<{ role: string; content: string }>;
}

const SPECIALTY_COLORS: Record<string, string> = {
  cardiology: "bg-red-500/10 text-red-400",
  orthopedics: "bg-blue-500/10 text-blue-400",
  neurology: "bg-purple-500/10 text-purple-400",
  dermatology: "bg-yellow-500/10 text-yellow-400",
  oncology: "bg-orange-500/10 text-orange-400",
};

export default function PatientsPage() {
  const [patients, setPatients] = useState<Patient[]>([]);
  const [search, setSearch] = useState("");
  const [selected, setSelected] = useState<Patient | null>(null);
  const [interactions, setInteractions] = useState<Interaction[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch(`${API}/patients`)
      .then((r) => r.json())
      .then((d) => { setPatients(d.patients ?? []); setLoading(false); })
      .catch(() => setLoading(false));
  }, []);

  useEffect(() => {
    if (!selected) return;
    fetch(`${API}/patients/${selected.id}`)
      .then((r) => {
        if (!r.ok) throw new Error(`patients/${selected.id} returned ${r.status}`);
        return r.json();
      })
      .then((d) => setInteractions(d.recent_interactions ?? []))
      .catch(() => setInteractions([]));
  }, [selected]);

  const filtered = patients.filter(
    (p) =>
      p.name.toLowerCase().includes(search.toLowerCase()) ||
      p.phone_number.includes(search)
  );

  return (
    <div className="flex gap-6 h-[calc(100vh-10rem)]">
      {/* Patient List */}
      <div className="w-80 flex-shrink-0 flex flex-col gap-4">
        <div>
          <h1 className="text-xl font-semibold text-white">Patient Explorer</h1>
          <p className="text-slate-400 text-sm mt-0.5">Memory & interaction history</p>
        </div>
        <div className="relative">
          <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500" />
          <input
            className="w-full bg-slate-900 border border-slate-800 rounded-lg pl-8 pr-4 py-2 text-sm text-slate-200 placeholder-slate-600 focus:outline-none focus:border-slate-600"
            placeholder="Search name or phone..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
        <div className="flex-1 overflow-y-auto space-y-1">
          {loading ? (
            Array.from({ length: 5 }).map((_, i) => (
              <div key={i} className="h-16 bg-slate-900 rounded-lg animate-pulse" />
            ))
          ) : (
            filtered.map((p) => (
              <button
                key={p.id}
                onClick={() => setSelected(p)}
                className={`w-full text-left px-4 py-3 rounded-lg border transition-all ${
                  selected?.id === p.id
                    ? "bg-slate-800 border-slate-700"
                    : "bg-slate-900 border-slate-900 hover:border-slate-800"
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className="font-medium text-sm text-white">{p.name}</span>
                  <span className="text-xs text-slate-500">{p.interaction_count} calls</span>
                </div>
                <div className="flex items-center gap-1.5 mt-0.5">
                  <Phone size={11} className="text-slate-600" />
                  <span className="text-xs text-slate-500 font-mono">{p.phone_number}</span>
                </div>
              </button>
            ))
          )}
        </div>
      </div>

      {/* Patient Detail */}
      <div className="flex-1 overflow-y-auto">
        {!selected ? (
          <div className="h-full flex items-center justify-center">
            <div className="text-center">
              <User size={40} className="text-slate-700 mx-auto mb-3" />
              <p className="text-slate-500">Select a patient to view their memory</p>
            </div>
          </div>
        ) : (
          <div className="space-y-6">
            {/* Patient Header */}
            <div className="bg-slate-900 border border-slate-800 rounded-xl p-6">
              <div className="flex items-start gap-4">
                <div className="w-14 h-14 rounded-full bg-blue-500/10 border border-blue-500/20 flex items-center justify-center flex-shrink-0">
                  <User size={24} className="text-blue-400" />
                </div>
                <div className="flex-1">
                  <h2 className="text-xl font-semibold text-white">{selected.name}</h2>
                  <div className="flex items-center gap-4 mt-1 text-sm text-slate-400">
                    <span className="font-mono">{selected.phone_number}</span>
                    <span>·</span>
                    <span>DOB: {selected.dob}</span>
                    <span>·</span>
                    <span>{selected.insurance_provider ?? "No insurance on file"}</span>
                  </div>
                  <div className="flex items-center gap-3 mt-3">
                    <span className="bg-slate-800 text-slate-300 text-xs px-2.5 py-1 rounded-full">
                      {selected.interaction_count} total calls
                    </span>
                    {Object.entries(selected.preferences ?? {}).map(([k, v]) => (
                      <span key={k} className="bg-blue-500/10 text-blue-300 text-xs px-2.5 py-1 rounded-full">
                        {k}: {v}
                      </span>
                    ))}
                  </div>
                </div>
              </div>
            </div>

            {/* Interaction Timeline */}
            <div>
              <h3 className="text-sm font-medium text-slate-400 uppercase tracking-wider mb-4">Interaction History</h3>
              {interactions.length === 0 ? (
                <div className="bg-slate-900 border border-slate-800 rounded-xl p-8 text-center text-slate-500 text-sm">
                  No interactions recorded yet
                </div>
              ) : (
                <div className="space-y-3">
                  {interactions.map((interaction) => (
                    <InteractionCard key={interaction.id} interaction={interaction} />
                  ))}
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

function InteractionCard({ interaction }: { interaction: Interaction }) {
  const [expanded, setExpanded] = useState(false);
  const date = new Date(interaction.started_at);
  const specialtyClass = SPECIALTY_COLORS[interaction.specialty ?? ""] ?? "bg-slate-700 text-slate-400";

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden">
      <button
        className="w-full text-left px-5 py-4 flex items-center gap-4"
        onClick={() => setExpanded(!expanded)}
      >
        <div className="flex-1 grid grid-cols-4 gap-4 text-sm">
          <div className="flex items-center gap-2 text-slate-300">
            <Calendar size={13} className="text-slate-500" />
            {date.toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" })}
          </div>
          <div className="flex items-center gap-2 text-slate-400">
            <Clock size={13} className="text-slate-500" />
            {interaction.duration_seconds ? `${Math.floor(interaction.duration_seconds / 60)}m ${interaction.duration_seconds % 60}s` : "—"}
          </div>
          <div>
            {interaction.specialty ? (
              <span className={`text-xs px-2 py-0.5 rounded-full ${specialtyClass}`}>
                {interaction.specialty}
              </span>
            ) : <span className="text-slate-600 text-xs">—</span>}
          </div>
          <div>
            {interaction.appointment_booked ? (
              <span className="text-xs px-2 py-0.5 rounded-full bg-emerald-500/10 text-emerald-400">Appt booked</span>
            ) : (
              <span className="text-xs text-slate-600">{interaction.intent ?? "—"}</span>
            )}
          </div>
        </div>
        <ChevronRight size={14} className={`text-slate-600 transition-transform ${expanded ? "rotate-90" : ""}`} />
      </button>
      {expanded && interaction.transcript && interaction.transcript.length > 0 && (
        <div className="px-5 pb-4 pt-0 border-t border-slate-800 space-y-2 max-h-60 overflow-y-auto">
          {interaction.transcript.map((t, i) => (
            <div key={i} className={`text-sm px-3 py-1.5 rounded-lg ${t.role === "assistant" ? "bg-blue-500/10 text-blue-300 ml-6" : "bg-slate-800 text-slate-300 mr-6"}`}>
              <span className="text-xs font-medium opacity-60 mr-2">{t.role === "assistant" ? "Agent" : "Patient"}</span>
              {t.content}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
