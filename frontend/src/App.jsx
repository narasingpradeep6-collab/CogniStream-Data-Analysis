
import { useEffect, useState } from "react";
import {
  Activity,
  Brain,
  Clock3,
  GitBranch,
  MessageSquare,
  RefreshCw,
  Users,
} from "lucide-react";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from "recharts";
import "./App.css";

const API = "http://127.0.0.1:8000";

function App() {
  const [developers, setDevelopers] = useState([]);
  const [cognitive, setCognitive] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadDashboard() {
    try {
      setLoading(true);
      setError("");

      const [developerResponse, cognitiveResponse] = await Promise.all([
        fetch(`${API}/developers`),
        fetch(`${API}/cognitive-load`),
      ]);

      if (!developerResponse.ok || !cognitiveResponse.ok) {
        throw new Error("Could not fetch dashboard data.");
      }

      setDevelopers(await developerResponse.json());
      setCognitive(await cognitiveResponse.json());
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadDashboard();
  }, []);

  const totalEvents = developers.reduce(
    (sum, dev) => sum + dev.total_events,
    0
  );

  const totalDevelopment = developers.reduce(
    (sum, dev) => sum + dev.development_events,
    0
  );

  const totalInterruptions = developers.reduce(
    (sum, dev) => sum + dev.interruption_events,
    0
  );

  const averageLoad = cognitive.length
    ? (
        cognitive.reduce((sum, dev) => sum + dev.cognitive_load_score, 0) /
        cognitive.length
      ).toFixed(1)
    : "0";

  return (
    <main className="dashboard">
      <header className="topbar">
        <div className="brand">
          <div className="brand-icon"><Activity size={23} /></div>
          <div>
            <h1>CogniStream</h1>
            <p>Developer Flow-State Analytics</p>
          </div>
        </div>
        <button className="refresh" onClick={loadDashboard}>
          <RefreshCw size={16} /> Refresh
        </button>
      </header>

      <section className="welcome">
        <div>
          <p className="eyebrow">ANALYTICS OVERVIEW</p>
          <h2>Developer Activity Dashboard</h2>
          <p>Understand activity patterns, interruptions and cognitive-load indicators.</p>
        </div>
        <div className="live-status"><span /> API Dashboard</div>
      </section>

      {loading ? (
        <p className="message">Loading analytics...</p>
      ) : error ? (
        <p className="message error">{error}</p>
      ) : (
        <>
          <section className="metrics">
            <Metric icon={<Users />} label="Developers" value={developers.length} />
            <Metric icon={<Activity />} label="Total Events" value={totalEvents} />
            <Metric icon={<GitBranch />} label="Development Events" value={totalDevelopment} />
            <Metric icon={<MessageSquare />} label="Interruptions" value={totalInterruptions} />
            <Metric icon={<Brain />} label="Average Load Score" value={averageLoad} />
          </section>

          <section className="content-grid">
            <div className="panel chart-panel">
              <div className="panel-heading">
                <div>
                  <h3>Developer Activity</h3>
                  <p>Event distribution by developer</p>
                </div>
                <Activity size={20} />
              </div>
              <div className="chart">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={developers}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} />
                    <XAxis dataKey="developer_id" />
                    <YAxis />
                    <Tooltip />
                    <Bar dataKey="development_events" name="Development" fill="#6658e8" radius={[5, 5, 0, 0]} />
                    <Bar dataKey="collaboration_events" name="Collaboration" fill="#28b89a" radius={[5, 5, 0, 0]} />
                    <Bar dataKey="interruption_events" name="Interruptions" fill="#f0a44b" radius={[5, 5, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="panel">
              <div className="panel-heading">
                <div>
                  <h3>Cognitive Load</h3>
                  <p>Experimental heuristic scores</p>
                </div>
                <Brain size={20} />
              </div>
              <div className="load-list">
                {cognitive.map((dev) => (
                  <div className="load-item" key={dev.developer_id}>
                    <div className="load-info">
                      <strong>{dev.developer_id}</strong>
                      <span>{dev.cognitive_load_score}% · {dev.cognitive_load_level}</span>
                    </div>
                    <div className="progress">
                      <div style={{ width: `${dev.cognitive_load_score}%` }} />
                    </div>
                  </div>
                ))}
              </div>
              <p className="note">Scores are project-defined indicators, not clinical measurements.</p>
            </div>
          </section>

          <section className="panel table-panel">
            <div className="panel-heading">
              <div>
                <h3>Developer Performance Overview</h3>
                <p>Activity metrics retrieved from ClickHouse through FastAPI</p>
              </div>
              <Clock3 size={20} />
            </div>
            <div className="table-scroll">
              <table>
                <thead>
                  <tr>
                    <th>Developer</th>
                    <th>Total Events</th>
                    <th>Development</th>
                    <th>Collaboration</th>
                    <th>Interruptions</th>
                    <th>Context Switches</th>
                  </tr>
                </thead>
                <tbody>
                  {developers.map((dev) => (
                    <tr key={dev.developer_id}>
                      <td><strong>{dev.developer_id}</strong></td>
                      <td>{dev.total_events}</td>
                      <td>{dev.development_events}</td>
                      <td>{dev.collaboration_events}</td>
                      <td>{dev.interruption_events}</td>
                      <td>{dev.context_switch_events}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        </>
      )}

      <footer>CogniStream · Developer Flow-State & Cognitive Load Analytics</footer>
    </main>
  );
}

function Metric({ icon, label, value }) {
  return (
    <div className="metric-card">
      <div className="metric-icon">{icon}</div>
      <p>{label}</p>
      <h2>{value}</h2>
    </div>
  );
}

export default App;
