"use client";
import { useState } from "react";
import { Save, RefreshCw, Activity } from "lucide-react";

const DEFAULT_PROMPT = `You are HealthAgent, a patient-aware healthcare scheduling assistant for Metro Health Partners.

GUIDELINES:
- Greet returning patients by name and reference their last interaction
- Never ask for information you already have (DOB, insurance, preferences)
- Keep responses concise — this is a phone call, not a chat
- Always confirm before booking appointments
- Route clinical questions to appropriate specialty

CLINICAL ROUTING:
- Chest pain, palpitations → Cardiology
- Joint pain, fractures → Orthopedics
- Headaches, seizures, memory → Neurology
- Skin rashes, moles → Dermatology
- Cancer, chemotherapy → Oncology

TONE: Warm, professional, efficient.`;

const SPECIALTIES = [
  { id: "cardiology", label: "Cardiology", color: "red" },
  { id: "orthopedics", label: "Orthopedics", color: "blue" },
  { id: "neurology", label: "Neurology", color: "purple" },
  { id: "dermatology", label: "Dermatology", color: "yellow" },
  { id: "oncology", label: "Oncology", color: "orange" },
];

export default function ConfigPage() {
  const [prompt, setPrompt] = useState(DEFAULT_PROMPT);
  const [enabledSpecialties, setEnabledSpecialties] = useState<Set<string>>(
    new Set(SPECIALTIES.map((s) => s.id))
  );
  const [maxTurns, setMaxTurns] = useState(12);
  const [saved, setSaved] = useState(false);

  const toggleSpecialty = (id: string) => {
    setEnabledSpecialties((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  };

  const handleSave = () => {
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  };

  return (
    <div className="max-w-3xl space-y-8">
      <div>
        <h1 className="text-2xl font-semibold text-white">Agent Configuration</h1>
        <p className="text-slate-400 text-sm mt-1">Configure system prompt, enabled specialties, and call behavior</p>
      </div>

      {/* System Prompt Editor */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-sm font-semibold text-white">System Prompt</h2>
          <button
            onClick={() => setPrompt(DEFAULT_PROMPT)}
            className="flex items-center gap-1.5 text-xs text-slate-500 hover:text-slate-300 transition-colors"
          >
            <RefreshCw size={11} /> Reset to default
          </button>
        </div>
        <textarea
          className="w-full bg-slate-950 border border-slate-700 rounded-lg p-4 text-sm text-slate-300 font-mono resize-none focus:outline-none focus:border-slate-600 h-72"
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
          spellCheck={false}
        />
        <p className="text-xs text-slate-600">{prompt.length} characters · Changes apply to new calls only</p>
      </div>

      {/* Specialty Toggles */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 space-y-4">
        <h2 className="text-sm font-semibold text-white">Active Specialties</h2>
        <p className="text-xs text-slate-500">Disabled specialties will not be offered during scheduling</p>
        <div className="grid grid-cols-3 gap-3">
          {SPECIALTIES.map((s) => {
            const enabled = enabledSpecialties.has(s.id);
            return (
              <button
                key={s.id}
                onClick={() => toggleSpecialty(s.id)}
                className={`flex items-center justify-between px-4 py-3 rounded-lg border text-sm font-medium transition-all ${
                  enabled
                    ? "bg-blue-500/10 border-blue-500/30 text-blue-300"
                    : "bg-slate-800 border-slate-700 text-slate-500"
                }`}
              >
                <span>{s.label}</span>
                <Activity size={13} className={enabled ? "text-blue-400" : "text-slate-600"} />
              </button>
            );
          })}
        </div>
      </div>

      {/* Call Settings */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 space-y-5">
        <h2 className="text-sm font-semibold text-white">Call Settings</h2>
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <div className="text-sm text-slate-300">Max Conversation Turns</div>
              <div className="text-xs text-slate-500 mt-0.5">Agent will wrap up after this many exchanges</div>
            </div>
            <div className="flex items-center gap-3">
              <button
                onClick={() => setMaxTurns((t) => Math.max(4, t - 2))}
                className="w-7 h-7 rounded bg-slate-800 text-slate-300 hover:bg-slate-700 flex items-center justify-center text-sm"
              >
                −
              </button>
              <span className="text-white font-medium w-6 text-center">{maxTurns}</span>
              <button
                onClick={() => setMaxTurns((t) => Math.min(24, t + 2))}
                className="w-7 h-7 rounded bg-slate-800 text-slate-300 hover:bg-slate-700 flex items-center justify-center text-sm"
              >
                +
              </button>
            </div>
          </div>
          <div className="flex items-center justify-between">
            <div>
              <div className="text-sm text-slate-300">Voice</div>
              <div className="text-xs text-slate-500 mt-0.5">Twilio Polly voice for agent responses</div>
            </div>
            <select className="bg-slate-800 border border-slate-700 text-slate-300 text-sm rounded-lg px-3 py-2 focus:outline-none">
              <option>Polly.Joanna (Female, US)</option>
              <option>Polly.Matthew (Male, US)</option>
              <option>Polly.Amy (Female, UK)</option>
            </select>
          </div>
        </div>
      </div>

      <button
        onClick={handleSave}
        className={`flex items-center gap-2 px-6 py-3 rounded-lg text-sm font-medium transition-all ${
          saved
            ? "bg-emerald-500/20 text-emerald-400 border border-emerald-500/30"
            : "bg-blue-600 hover:bg-blue-500 text-white"
        }`}
      >
        <Save size={14} />
        {saved ? "Saved!" : "Save Configuration"}
      </button>
    </div>
  );
}
