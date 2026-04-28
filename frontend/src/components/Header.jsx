import { Headset } from "lucide-react";

export default function Header() {
  return (
    <div className="bg-gradient-to-r from-indigo-600 to-purple-600 px-6 py-4 flex items-center gap-3">
      <div className="w-10 h-10 rounded-full bg-white/20 flex items-center justify-center">
        <Headset className="w-5 h-5 text-white" />
      </div>
      <div>
        <h1 className="text-white font-semibold text-lg leading-tight">xMachina Support</h1>
        <p className="text-indigo-100 text-xs">AI-powered help desk</p>
      </div>
    </div>
  );
}
