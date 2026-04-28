import { Wifi, WifiOff } from "lucide-react";

export default function StatusBadge({ health }) {
  if (!health) {
    return (
      <div className="px-4 py-1.5 bg-slate-50 border-b border-slate-100 flex items-center gap-2 text-xs text-slate-400">
        <div className="w-2 h-2 rounded-full bg-slate-300 animate-pulse" />
        Connecting...
      </div>
    );
  }

  const ok = health.status === "ok";

  return (
    <div className={`px-4 py-1.5 border-b flex items-center gap-2 text-xs ${ok ? "bg-emerald-50 border-emerald-100 text-emerald-700" : "bg-red-50 border-red-100 text-red-600"}`}>
      {ok ? <Wifi className="w-3 h-3" /> : <WifiOff className="w-3 h-3" />}
      {ok ? "Connected" : "Backend offline"}
      {ok && health.gemini_configured && (
        <span className="ml-auto text-emerald-500">AI Ready</span>
      )}
      {ok && !health.gemini_configured && (
        <span className="ml-auto text-amber-500">AI not configured</span>
      )}
    </div>
  );
}
