import { useState, useRef, useEffect } from "react";
import { Send, LogOut } from "lucide-react";
import { sendChatMessage } from "../api";
import MessageBubble from "./MessageBubble";
import TicketBanner from "./TicketBanner";
import TypingIndicator from "./TypingIndicator";

const WELCOME_MSG = {
  role: "assistant",
  text: "Hi there! I'm the xMachina AI support assistant. Describe your issue and I'll try to help — or automatically create a ticket if needed.",
};

export default function ChatWindow({ email, onChangeEmail }) {
  const [messages, setMessages] = useState([WELCOME_MSG]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const scrollRef = useRef(null);
  const inputRef = useRef(null);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, loading]);

  useEffect(() => {
    inputRef.current?.focus();
  }, [loading]);

  async function handleSend(e) {
    e.preventDefault();
    const text = input.trim();
    if (!text || loading) return;

    setInput("");
    setMessages((prev) => [...prev, { role: "user", text }]);
    setLoading(true);

    try {
      const data = await sendChatMessage(text, email);
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: data.reply,
          severity: data.severity,
          tags: data.tags,
          ticketCreated: data.ticket_created,
          ticketId: data.ticket_id,
          createTicket: data.create_ticket,
        },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { role: "error", text: err.message || "Something went wrong. Please try again." },
      ]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex flex-col flex-1 overflow-hidden">
      {/* Email bar */}
      <div className="px-4 py-2 bg-slate-50 border-b border-slate-100 flex items-center justify-between text-xs text-slate-500">
        <span>Chatting as <strong className="text-slate-700">{email}</strong></span>
        <button
          onClick={onChangeEmail}
          className="flex items-center gap-1 text-slate-400 hover:text-indigo-600 transition-colors cursor-pointer"
        >
          <LogOut className="w-3 h-3" />
          Switch
        </button>
      </div>

      {/* Messages */}
      <div ref={scrollRef} className="flex-1 overflow-y-auto px-4 py-4 space-y-3">
        {messages.map((msg, i) => (
          <div key={i} className="animate-fade-in-up">
            {msg.ticketCreated && <TicketBanner ticketId={msg.ticketId} />}
            <MessageBubble message={msg} />
          </div>
        ))}
        {loading && (
          <div className="animate-fade-in-up">
            <TypingIndicator />
          </div>
        )}
      </div>

      {/* Input */}
      <form onSubmit={handleSend} className="p-4 border-t border-slate-100 bg-white">
        <div className="flex gap-2">
          <input
            ref={inputRef}
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Describe your issue..."
            disabled={loading}
            className="flex-1 px-4 py-2.5 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition disabled:opacity-50 disabled:cursor-not-allowed placeholder:text-slate-300"
          />
          <button
            type="submit"
            disabled={loading || !input.trim()}
            className="px-4 py-2.5 bg-indigo-600 hover:bg-indigo-700 disabled:bg-slate-200 disabled:cursor-not-allowed text-white rounded-xl transition-colors flex items-center gap-1.5 text-sm font-medium cursor-pointer"
          >
            <Send className="w-4 h-4" />
          </button>
        </div>
      </form>
    </div>
  );
}
