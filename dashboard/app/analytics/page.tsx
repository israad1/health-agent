"use client";
import { useEffect, useState } from "react";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, Legend,
} from "recharts";
import { TrendingUp, Phone, Calendar, Clock } from "lucide-react";

const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

const SPECIALTY_COLORS: Record<string, string> = {
  cardiology: "#f87171",
  orthopedics: "#60a5fa",
  neurology: "#a78bfa",
  dermatology: "#fbbf24",
  oncology: "#fb923c",
};

// Mock daily call volume for the last 14 days
const mockDailyCalls = Array.from({ length: 14 }, (_, i) => ({
  day: new Date(Date.now() - (13 - i) * 86400000).toLocaleDateString("en-US", { month: "short", day: "numeric" }),
  calls: Math.floor(Math.random() * 40) + 20,
  booked: Math.floor(Math.random() * 20) + 5,
}));

export default function AnalyticsPage() {
  const [summary, setSummary] = useState<{
    total_calls: number;
    appointments_booked: number;
    by_specialty: Record<string, number>;
  } | null>(null);

  useEffect(() => {
    fetch(`${API}/analytics/summary`)
      .then((r) => {
        if (!r.ok) throw new Error(`analytics/summary returned ${r.status}`);
        return r.json();
      })
      .then(setSummary)
      .catch(() => {
        setSummary({ total_calls: 247, appointments_booked: 183, by_specialty: { cardiology: 78, orthopedics: 62, neurology: 45, dermatology: 38, oncology: 24 } });
      });
  }, []);

  const conversionRate = summary
    ? Math.round((summary.appointments_booked / Math.max(summary.total_calls, 1)) * 100)
    : 0;

  const specialtyData = summary
    ? Object.entries(summary.by_specialty).map(([name, value]) => ({ name, value }))
    : [];

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-semibold text-white">Analytics</h1>
        <p className="text-slate-400 text-sm mt-1">Agent performance and operational metrics</p>
      </div>

      {/* KPI Row */}
      <div className="grid grid-cols-4 gap-4">
        {[
          { label: "Total Calls", value: summary?.total_calls ?? "—", icon: Phone, sub: "all time" },
          { label: "Appointments Booked", value: summary?.appointments_booked ?? "—", icon: Calendar, sub: "all time" },
          { label: "Conversion Rate", value: `${conversionRate}%`, icon: TrendingUp, sub: "call → booking" },
          { label: "Avg Handle Time", value: "3m 42s", icon: Clock, sub: "last 30 days" },
        ].map((kpi) => (
          <div key={kpi.label} className="bg-slate-900 border border-slate-800 rounded-xl p-5">
            <div className="flex items-center justify-between mb-3">
              <span className="text-slate-400 text-sm">{kpi.label}</span>
              <kpi.icon size={15} className="text-slate-600" />
            </div>
            <div className="text-3xl font-semibold text-white">{kpi.value}</div>
            <div className="text-xs text-slate-600 mt-1">{kpi.sub}</div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-3 gap-6">
        {/* Daily Call Volume */}
        <div className="col-span-2 bg-slate-900 border border-slate-800 rounded-xl p-6">
          <h2 className="text-sm font-medium text-white mb-6">Daily Call Volume — Last 14 Days</h2>
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={mockDailyCalls} barGap={2}>
              <XAxis dataKey="day" tick={{ fill: "#64748b", fontSize: 11 }} axisLine={false} tickLine={false} />
              <YAxis tick={{ fill: "#64748b", fontSize: 11 }} axisLine={false} tickLine={false} />
              <Tooltip
                contentStyle={{ background: "#0f172a", border: "1px solid #1e293b", borderRadius: 8, color: "#e2e8f0" }}
                cursor={{ fill: "rgba(255,255,255,0.04)" }}
              />
              <Bar dataKey="calls" fill="#3b82f6" radius={[4, 4, 0, 0]} name="Total Calls" />
              <Bar dataKey="booked" fill="#10b981" radius={[4, 4, 0, 0]} name="Booked" />
            </BarChart>
          </ResponsiveContainer>
          <div className="flex items-center gap-6 mt-3 text-xs text-slate-500">
            <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded bg-blue-500 inline-block" /> Total Calls</span>
            <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded bg-emerald-500 inline-block" /> Appointments Booked</span>
          </div>
        </div>

        {/* Specialty Breakdown */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-6">
          <h2 className="text-sm font-medium text-white mb-6">Calls by Specialty</h2>
          {specialtyData.length > 0 ? (
            <>
              <ResponsiveContainer width="100%" height={160}>
                <PieChart>
                  <Pie
                    data={specialtyData}
                    cx="50%"
                    cy="50%"
                    innerRadius={50}
                    outerRadius={75}
                    dataKey="value"
                    strokeWidth={0}
                  >
                    {specialtyData.map((entry) => (
                      <Cell key={entry.name} fill={SPECIALTY_COLORS[entry.name] ?? "#64748b"} />
                    ))}
                  </Pie>
                  <Tooltip
                    contentStyle={{ background: "#0f172a", border: "1px solid #1e293b", borderRadius: 8, color: "#e2e8f0" }}
                  />
                </PieChart>
              </ResponsiveContainer>
              <div className="space-y-2 mt-4">
                {specialtyData.map((d) => (
                  <div key={d.name} className="flex items-center justify-between text-sm">
                    <div className="flex items-center gap-2">
                      <span
                        className="w-2 h-2 rounded-full inline-block"
                        style={{ background: SPECIALTY_COLORS[d.name] ?? "#64748b" }}
                      />
                      <span className="text-slate-400 capitalize">{d.name}</span>
                    </div>
                    <span className="text-slate-300 font-medium">{d.value}</span>
                  </div>
                ))}
              </div>
            </>
          ) : (
            <div className="flex items-center justify-center h-40 text-slate-600 text-sm">No data yet</div>
          )}
        </div>
      </div>
    </div>
  );
}
