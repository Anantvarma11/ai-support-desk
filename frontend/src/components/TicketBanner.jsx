import { Ticket } from "lucide-react";

export default function TicketBanner({ ticketId }) {
  return (
    <div className="flex items-center gap-2 bg-indigo-50 border border-indigo-200 rounded-xl px-4 py-2.5 mb-2 text-sm">
      <div className="w-8 h-8 rounded-lg bg-indigo-100 flex items-center justify-center flex-shrink-0">
        <Ticket className="w-4 h-4 text-indigo-600" />
      </div>
      <div>
        <p className="font-medium text-indigo-800">
          Ticket #{ticketId} created
        </p>
        <p className="text-xs text-indigo-500">
          Our team has been notified and will follow up
        </p>
      </div>
    </div>
  );
}
