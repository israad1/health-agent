"use client";
import { useEffect, useState } from "react";
import { Phone, PhoneCall, PhoneOff, Clock, Calendar, User } from "lucide-react";

const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

interface CallEvent {
  type: "call_start" | "call_end" | "transcript";
  call_sid: string;
  patient?: string;
  role?: "patient" | "agent";
  text?: string;
  duration?: string;
  status?: string;
}

interface ActiveCall {
  call_sid: string;
  patient: string;
  started_at: Date;
  transcript: Array<{ role: string; text: string }>;
}

export default function LiveCallsPage() {
  const [activeCalls, setActiveCalls] = useState<Record<string, ActiveCall>>({});
  const [recentCalls, setRecentCalls] = useState<CallEvent[]>([]);
  const [connected, setConnected] = useState(false);

  useEffect(() => {
    const es = new EventSource(`${API}/voice/stream`);
    es.onopen = () => setConnected(true);
    es.onerror = () => setConnected(false);

    es.onmessage = (e) => {
      const event: CallEvent = JSON.parse(e.data);
      if (event.type === "call_start") {
        setActiveCalls((prev) => ({
          ...prev,
          [event.call_sid]: {
            call_sid: event.call_sid,
            patient: event.patient ?? "Unknown",
            started_at: new Date(),
            transcript: [],
          },
        }));
      } else if (event.type === "transcript") {
        setActiveCalls((prev) => {
          const call = prev[event.call_sid];
          if (!call) return prev;
          return {
            ...prev,
            [event.call_sid]: {
              ...call,
              transcript: [...call.transcript, { role: event.role ?? "unknown", text: event.text ?? "" }],
            },
          };
        });
      } else if (event.type === "call_end") {
        setActiveCalls((prev) => {
          const next = { ...prev };
          delete next[event.call_sid];
          return next;
        });
        setRecentCalls((prev) => [event, ...prev].slice(0, 10));
      }
    };

    return () => es.close();
  }, []);

  const calls = Object.values(activeCalls);

  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-white">Live Call Monitor</h1>
          <p className="text-slate-400 text-sm mt-1">Real-time patient voice interactions</p>
        </div>
        <div className={`flex items-center gap-2 text-sm px-3 py-1.5 rounded-full ${connected ? "bg-emerald-500/10 text-emerald-400 border border-emerald-500/20" : "bg-red-500/10 text-red-400 border border-red-500/20"}`}>
          <span className={`w-1.5 h-1.5 rounded-full ${connected ? "bg-emerald-400 animate-pulse" : "bg-red-400"}`} />
          {connected ? "Connected" : "Disconnected"}
        </div>
      </div>

      {/* Stats Row */}
      <div className="grid grid-cols-3 gap-4">
        {[
          { label: "Active Calls", value: calls.length, icon: PhoneCall, color: "emerald" },
          { label: "Calls Today", value: 47, icon: Phone, color: "blue" },
          { label: "Avg Handle Time", value: "3m 42s", icon: Clock, color: "violet" },
        ].map((stat) => (
          <div key={stat.label} className="bg-slate-900 border border-slate-800 rounded-xl p-5">
            <div className="flex items-center justify-between">
              <span className="text-slate-400 text-sm">{stat.label}</span>
              <stat.icon size={16} className="text-slate-600" />
            </div>
            <div className="text-3xl font-semibold text-white mt-2">{stat.value}</div>
          </div>
        ))}
      </div>

      {/* Active Calls */}
      <div>
        <h2 className="text-sm font-medium text-slate-400 uppercase tracking-wider mb-4">Active Calls</h2>
        {calls.length === 0 ? (
          <div className="bg-slate-900 border border-slate-800 border-dashed rounded-xl p-12 text-center">
            <PhoneOff size={32} className="text-slate-700 mx-auto mb-3" />
            <p className="text-slate-500">No active calls right now</p>
            <p className="text-slate-600 text-sm mt-1">New calls will appear here automatically</p>
          </div>
        ) : (
          <div className="grid gap-4">
            {calls.map((call) => (
              <CallCard key={call.call_sid} call={call} />
            ))}
          </div>
        )}
      </div>

      {/* Recent Ended Calls */}
      {recentCalls.length > 0 && (
        <div>
          <h2 className="text-sm font-medium text-slate-400 uppercase tracking-wider mb-4">Recently Ended</h2>
          <div className="space-y-2">
            {recentCalls.map((c, i) => (
              <div key={i} className="bg-slate-900 border border-slate-800 rounded-lg px-4 py-3 flex items-center gap-4 text-sm">
                <PhoneOff size={14} className="text-slate-600" />
                <span className="text-slate-300">{c.call_sid}</span>
                <span className="text-slate-500">·</span>
                <span className="text-slate-400">{c.duration}s</span>
                <span className={`ml-auto px-2 py-0.5 rounded text-xs ${c.status === "completed" ? "bg-emerald-500/10 text-emerald-400" : "bg-slate-700 text-slate-400"}`}>
                  {c.status}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function CallCard({ call }: { call: ActiveCall }) {
  const elapsed = Math.floor((Date.now() - call.started_at.getTime()) / 1000);
  const mins = Math.floor(elapsed / 60);
  const secs = elapsed % 60;

  return (
    <div className="bg-slate-900 border border-emerald-500/20 rounded-xl p-5">
      <div className="flex items-start justify-between mb-4">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-full bg-emerald-500/10 border border-emerald-500/20 flex items-center justify-center">
            <User size={16} className="text-emerald-400" />
          </div>
          <div>
            <div className="font-medium text-white">{call.patient}</div>
            <div className="text-xs text-slate-500 font-mono">{call.call_sid}</div>
          </div>
        </div>
        <div className="flex items-center gap-2 text-emerald-400 text-sm">
          <PhoneCall size={14} className="animate-pulse" />
          <span className="font-mono">{mins}:{secs.toString().padStart(2, "0")}</span>
        </div>
      </div>
      <div className="space-y-2 max-h-40 overflow-y-auto">
        {call.transcript.map((t, i) => (
          <div key={i} className={`text-sm px-3 py-1.5 rounded-lg ${t.role === "agent" ? "bg-blue-500/10 text-blue-300 ml-6" : "bg-slate-800 text-slate-300 mr-6"}`}>
            <span className="text-xs font-medium opacity-60 mr-2">{t.role === "agent" ? "Agent" : "Patient"}</span>
            {t.text}
          </div>
        ))}
        {call.transcript.length === 0 && (
          <div className="text-slate-600 text-sm italic text-center py-2">Connecting...</div>
        )}
      </div>
    </div>
  );
}
