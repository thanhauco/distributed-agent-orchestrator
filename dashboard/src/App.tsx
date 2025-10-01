import React, { useState, useEffect } from "react";

// Mock types
interface Agent {
  id: string;
  name: string;
  status: "running" | "stopped" | "idle";
}

function App() {
  const [agents, setAgents] = useState<Agent[]>([]);

  useEffect(() => {
    // Simulating API fetch
    setAgents([
      { id: "1", name: "AI-Agent-01", status: "running" },
      { id: "2", name: "Worker-05", status: "idle" },
      { id: "3", name: "Edge-Device-99", status: "stopped" },
    ]);
  }, []);

  return (
    <div className="dashboard">
      <header>
        <h1>Agent Orchestration Dashboard</h1>
      </header>
      <main>
        <div className="stats-card">
          <h2>
            Active Agents: {agents.filter((a) => a.status === "running").length}
          </h2>
        </div>

        <table className="agent-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>Name</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {agents.map((agent) => (
              <tr key={agent.id}>
                <td>{agent.id}</td>
                <td>{agent.name}</td>
                <td>
                  <span className={`status-${agent.status}`}>
                    {agent.status}
                  </span>
                </td>
                <td>
                  <button>Logs</button>
                  <button>Restart</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </main>
    </div>
  );
}

export default App;
