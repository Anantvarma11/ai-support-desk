import { useState, useEffect } from "react";
import { checkHealth } from "./api";
import EmailGate from "./components/EmailGate";
import ChatWindow from "./components/ChatWindow";
import Header from "./components/Header";
import StatusBadge from "./components/StatusBadge";

export default function App() {
  const [email, setEmail] = useState(null);
  const [health, setHealth] = useState(null);

  useEffect(() => {
    checkHealth()
      .then(setHealth)
      .catch(() => setHealth({ status: "error" }));
  }, []);

  return (
    <div className="w-full max-w-2xl mx-auto">
      <div className="bg-white rounded-2xl shadow-2xl overflow-hidden flex flex-col" style={{ height: "min(88vh, 720px)" }}>
        <Header />
        <StatusBadge health={health} />

        <div className="flex-1 flex flex-col overflow-hidden">
          {!email ? (
            <EmailGate onSubmit={setEmail} />
          ) : (
            <ChatWindow email={email} onChangeEmail={() => setEmail(null)} />
          )}
        </div>
      </div>
    </div>
  );
}
