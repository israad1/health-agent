"use client";
import { useEffect, useRef, useState } from "react";
import { Send, RotateCcw, Bot, User, CalendarCheck, Phone } from "lucide-react";

const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

interface Message {
  role: "agent" | "patient";
  text: string;
  booked?: boolean;
}

export default function TryItPage() {
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [patientName, setPatientName] = useState<string | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [phoneNumber, setPhoneNumber] = useState("");
  const [loading, setLoading] = useState(false);
  const [starting, setStarting] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const startChat = async () => {
    setStarting(true);
    setMessages([]);
    setPatientName(null);
    try {
      const r = await fetch(`${API}/chat/start`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ phone_number: phoneNumber.trim() || null }),
      });
      if (!r.ok) throw new Error(`chat/start returned ${r.status}`);
      const d = await r.json();
      setSessionId(d.session_id);
      setPatientName(d.patient_name);
      setMessages([{ role: "agent", text: d.greeting }]);
    } catch {
      setMessages([{ role: "agent", text: "Couldn't reach the agent — check that the backend is running and try again." }]);
    } finally {
      setStarting(false);
    }
  };

  useEffect(() => {
    startChat();
    return () => {
      // best-effort cleanup; ignore failures
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const send = async () => {
    const text = input.trim();
    if (!text || !sessionId || loading) return;
    setInput("");
    setMessages((prev) => [...prev, { role: "patient", text }]);
    setLoading(true);
    try {
      const r = await fetch(`${API}/chat/message`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session_id: sessionId, message: text }),
      });
      if (!r.ok) throw new Error(`chat/message returned ${r.status}`);
      const d = await r.json();
      if (d.error) {
        setMessages((prev) => [...prev, { role: "agent", text: d.error }]);
      } else {
        setMessages((prev) => [...prev, { role: "agent", text: d.response, booked: d.booked }]);
      }
    } catch {
      setMessages((prev) => [...prev, { role: "agent", text: "Something went wrong reaching the agent. Try again." }]);
    } finally {
      setLoading(false);
    }
  };

  const endAndRestart = async () => {
    if (sessionId) {
      fetch(`${API}/chat/end`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session_id: sessionId }),
      }).catch(() => {});
    }
    startChat();
  };

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-white">Try the Agent</h1>
        <p className="text-slate-400 text-sm mt-1">
          Talk to the real conversation engine over text — same Claude model, same patient memory, same booking
          logic as a phone call. No Twilio number needed.
        </p>
      </div>

      <div className="bg-slate-900 border border-slate-800 rounded-xl p-4 flex items-center gap-3">
        <Phone size={14} className="text-slate-500 flex-shrink-0" />
        <input
          className="flex-1 bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-sm text-slate-200 placeholder-slate-600 focus:outline-none focus:border-slate-600"
          placeholder="Optional: enter an existing patient's phone number to test as a returning caller"
          value={phoneNumber}
          onChange={(e) => setPhoneNumber(e.target.value)}
        />
        <button
          onClick={startChat}
          disabled={starting}
          className="flex items-center gap-1.5 text-xs text-slate-400 hover:text-white transition-colors px-3 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 disabled:opacity-50 flex-shrink-0"
        >
          <RotateCcw size={12} />
          {starting ? "Starting…" : "New conversation"}
        </button>
      </div>

      {patientName && (
        <div className="text-xs text-emerald-400 bg-emerald-500/10 border border-emerald-500/20 rounded-lg px-3 py-2">
          Recognized as returning patient: <span className="font-medium">{patientName}</span>
        </div>
      )}

      <div className="bg-slate-900 border border-slate-800 rounded-xl flex flex-col h-[60vh]">
        <div className="flex-1 overflow-y-auto p-5 space-y-3">
          {messages.map((m, i) => (
            <div key={i} className={`flex items-start gap-2.5 ${m.role === "patient" ? "flex-row-reverse" : ""}`}>
              <div
                className={`w-7 h-7 rounded-full flex items-center justify-center flex-shrink-0 ${
                  m.role === "agent" ? "bg-blue-500/10 border border-blue-500/20" : "bg-slate-800 border border-slate-700"
                }`}
              >
                {m.role === "agent" ? <Bot size={13} className="text-blue-400" /> : <User size={13} className="text-slate-400" />}
              </div>
              <div
                className={`max-w-[75%] text-sm px-4 py-2.5 rounded-2xl whitespace-pre-wrap ${
                  m.role === "agent"
                    ? "bg-slate-800 text-slate-200 rounded-tl-sm"
                    : "bg-blue-600 text-white rounded-tr-sm"
                }`}
              >
                {m.text}
                {m.booked && (
                  <div className="flex items-center gap-1.5 mt-2 text-emerald-300 text-xs font-medium">
                    <CalendarCheck size={13} />
                    Appointment booked
                  </div>
                )}
              </div>
            </div>
          ))}
          {loading && (
            <div className="flex items-center gap-2.5">
              <div className="w-7 h-7 rounded-full bg-blue-500/10 border border-blue-500/20 flex items-center justify-center flex-shrink-0">
                <Bot size={13} className="text-blue-400" />
              </div>
              <div className="bg-slate-800 text-slate-500 text-sm px-4 py-2.5 rounded-2xl rounded-tl-sm italic">
                thinking…
              </div>
            </div>
          )}
          <div ref={bottomRef} />
        </div>

        <div className="border-t border-slate-800 p-3 flex items-center gap-2">
          <input
            className="flex-1 bg-slate-950 border border-slate-800 rounded-lg px-4 py-2.5 text-sm text-slate-200 placeholder-slate-600 focus:outline-none focus:border-slate-600"
            placeholder="Type what you'd say on the phone…"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && send()}
            disabled={!sessionId || loading}
          />
          <button
            onClick={send}
            disabled={!sessionId || loading || !input.trim()}
            className="w-10 h-10 rounded-lg bg-blue-600 hover:bg-blue-500 disabled:bg-slate-800 disabled:text-slate-600 text-white flex items-center justify-center transition-colors flex-shrink-0"
          >
            <Send size={15} />
          </button>
        </div>
      </div>

      <button
        onClick={endAndRestart}
        className="text-xs text-slate-500 hover:text-slate-300 transition-colors"
      >
        End conversation &amp; start over
      </button>
    </div>
  );
}
