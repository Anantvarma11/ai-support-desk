import { Bot } from "lucide-react";

export default function TypingIndicator() {
  return (
    <div className="flex gap-2 items-start">
      <div className="w-7 h-7 rounded-full bg-purple-100 flex items-center justify-center flex-shrink-0 mt-0.5">
        <Bot className="w-3.5 h-3.5 text-purple-600" />
      </div>
      <div className="bg-slate-100 rounded-2xl rounded-tl-sm px-4 py-3 flex gap-1.5 items-center">
        <div className="w-2 h-2 rounded-full bg-slate-400 typing-dot" />
        <div className="w-2 h-2 rounded-full bg-slate-400 typing-dot" />
        <div className="w-2 h-2 rounded-full bg-slate-400 typing-dot" />
      </div>
    </div>
  );
}
