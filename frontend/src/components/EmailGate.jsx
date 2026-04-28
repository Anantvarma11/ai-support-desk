import { useState } from "react";
import { Mail, ArrowRight } from "lucide-react";

export default function EmailGate({ onSubmit }) {
  const [email, setEmail] = useState("");
  const [error, setError] = useState("");

  function handleSubmit(e) {
    e.preventDefault();
    const trimmed = email.trim();
    if (!trimmed || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(trimmed)) {
      setError("Please enter a valid email address");
      return;
    }
    onSubmit(trimmed);
  }

  return (
    <div className="flex-1 flex flex-col items-center justify-center px-8 py-12">
      <div className="w-16 h-16 rounded-2xl bg-indigo-50 flex items-center justify-center mb-6">
        <Mail className="w-8 h-8 text-indigo-500" />
      </div>

      <h2 className="text-xl font-semibold text-slate-800 mb-2">Welcome to Support</h2>
      <p className="text-slate-500 text-sm text-center mb-8 max-w-xs">
        Enter your email to start chatting with our AI assistant. If needed, we'll automatically create a support ticket for you.
      </p>

      <form onSubmit={handleSubmit} className="w-full max-w-sm">
        <div className="relative">
          <Mail className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
          <input
            type="email"
            value={email}
            onChange={(e) => { setEmail(e.target.value); setError(""); }}
            placeholder="you@company.com"
            className="w-full pl-10 pr-4 py-3 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition placeholder:text-slate-300"
            autoFocus
          />
        </div>
        {error && <p className="text-red-500 text-xs mt-2">{error}</p>}

        <button
          type="submit"
          className="w-full mt-4 bg-indigo-600 hover:bg-indigo-700 text-white py-3 rounded-xl font-medium text-sm flex items-center justify-center gap-2 transition-colors cursor-pointer"
        >
          Start Chat
          <ArrowRight className="w-4 h-4" />
        </button>
      </form>
    </div>
  );
}
