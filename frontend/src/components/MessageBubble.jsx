import { Bot, User, AlertTriangle, Tag } from "lucide-react";

const SEVERITY_STYLES = {
  LOW: "bg-emerald-50 text-emerald-700 border-emerald-200",
  MEDIUM: "bg-amber-50 text-amber-700 border-amber-200",
  HIGH: "bg-red-50 text-red-700 border-red-200",
};

export default function MessageBubble({ message }) {
  const { role, text, severity, tags } = message;

  if (role === "error") {
    return (
      <div className="flex gap-2 items-start">
        <div className="w-7 h-7 rounded-full bg-red-100 flex items-center justify-center flex-shrink-0 mt-0.5">
          <AlertTriangle className="w-3.5 h-3.5 text-red-500" />
        </div>
        <div className="bg-red-50 border border-red-200 rounded-2xl rounded-tl-sm px-4 py-2.5 text-sm text-red-700 max-w-[85%]">
          {text}
        </div>
      </div>
    );
  }

  if (role === "user") {
    return (
      <div className="flex gap-2 items-start justify-end">
        <div className="bg-indigo-600 text-white rounded-2xl rounded-tr-sm px-4 py-2.5 text-sm max-w-[85%] whitespace-pre-wrap">
          {text}
        </div>
        <div className="w-7 h-7 rounded-full bg-indigo-100 flex items-center justify-center flex-shrink-0 mt-0.5">
          <User className="w-3.5 h-3.5 text-indigo-600" />
        </div>
      </div>
    );
  }

  return (
    <div className="flex gap-2 items-start">
      <div className="w-7 h-7 rounded-full bg-purple-100 flex items-center justify-center flex-shrink-0 mt-0.5">
        <Bot className="w-3.5 h-3.5 text-purple-600" />
      </div>
      <div className="max-w-[85%]">
        <div className="bg-slate-100 rounded-2xl rounded-tl-sm px-4 py-2.5 text-sm text-slate-800 whitespace-pre-wrap">
          {text}
        </div>

        {(severity || (tags && tags.length > 0)) && (
          <div className="flex flex-wrap items-center gap-1.5 mt-1.5 ml-1">
            {severity && (
              <span className={`inline-flex items-center gap-1 text-xs px-2 py-0.5 rounded-full border font-medium ${SEVERITY_STYLES[severity] || SEVERITY_STYLES.LOW}`}>
                {severity}
              </span>
            )}
            {tags?.map((tag) => (
              <span key={tag} className="inline-flex items-center gap-1 text-xs px-2 py-0.5 rounded-full bg-slate-50 text-slate-500 border border-slate-200">
                <Tag className="w-2.5 h-2.5" />
                {tag}
              </span>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
