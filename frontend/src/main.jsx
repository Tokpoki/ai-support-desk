import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { AlertTriangle, Bot, CheckCircle2, Gauge, Send, Sparkles } from "lucide-react";
import "./styles.css";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

const defaultTicket = {
  title: "Payment failed after subscription upgrade",
  message:
    "Our business account was charged twice and the dashboard is unavailable after the subscription upgrade. We need this fixed urgently before our morning operations start.",
  customer_tier: "business",
  product_area: "billing",
};

function App() {
  const [ticket, setTicket] = useState(defaultTicket);
  const [analysis, setAnalysis] = useState(null);
  const [recent, setRecent] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    fetchRecent();
  }, []);

  async function fetchRecent() {
    try {
      const response = await fetch(`${API_URL}/api/tickets/recent`);
      if (response.ok) {
        setRecent(await response.json());
      }
    } catch {
      setRecent([]);
    }
  }

  async function analyzeTicket(event) {
    event.preventDefault();
    setLoading(true);
    setError("");

    try {
      const response = await fetch(`${API_URL}/api/tickets/analyze`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(ticket),
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail?.[0]?.msg || "Analysis failed");
      }
      setAnalysis(data);
      await fetchRecent();
    } catch (err) {
      setError(err.message || "Could not connect to backend");
    } finally {
      setLoading(false);
    }
  }

  function updateField(field, value) {
    setTicket((current) => ({ ...current, [field]: value }));
  }

  return (
    <main className="app-shell">
      <section className="workspace">
        <aside className="sidebar">
          <div className="brand">
            <div className="brand-mark">
              <Bot size={24} />
            </div>
            <div>
              <h1>AI Support Desk</h1>
              <p>LLM-assisted ticket triage</p>
            </div>
          </div>

          <div className="metric-grid">
            <Metric icon={<Gauge />} label="Priority engine" value="LLM + rules" />
            <Metric icon={<Sparkles />} label="Automation" value="Reply draft" />
            <Metric icon={<CheckCircle2 />} label="Storage" value="SQLAlchemy" />
          </div>
        </aside>

        <section className="main-panel">
          <form className="ticket-form" onSubmit={analyzeTicket}>
            <div className="form-heading">
              <div>
                <span className="eyebrow">Ticket intake</span>
                <h2>Analyze customer request</h2>
              </div>
              <button type="submit" disabled={loading}>
                <Send size={18} />
                {loading ? "Analyzing" : "Analyze"}
              </button>
            </div>

            <label>
              Title
              <input
                value={ticket.title}
                onChange={(event) => updateField("title", event.target.value)}
                minLength={5}
                maxLength={160}
                required
              />
            </label>

            <label>
              Message
              <textarea
                value={ticket.message}
                onChange={(event) => updateField("message", event.target.value)}
                minLength={20}
                maxLength={4000}
                required
              />
            </label>

            <div className="field-row">
              <label>
                Customer tier
                <select
                  value={ticket.customer_tier}
                  onChange={(event) => updateField("customer_tier", event.target.value)}
                >
                  <option value="free">free</option>
                  <option value="pro">pro</option>
                  <option value="business">business</option>
                  <option value="enterprise">enterprise</option>
                </select>
              </label>

              <label>
                Product area
                <input
                  value={ticket.product_area}
                  onChange={(event) => updateField("product_area", event.target.value)}
                  minLength={2}
                  maxLength={80}
                  required
                />
              </label>
            </div>

            {error && (
              <div className="error">
                <AlertTriangle size={18} />
                {error}
              </div>
            )}
          </form>

          <AnalysisCard analysis={analysis} />
        </section>

        <aside className="history-panel">
          <span className="eyebrow">Recent analyses</span>
          <h2>Audit trail</h2>
          <div className="history-list">
            {recent.length === 0 && <p className="muted">No saved ticket analyses yet.</p>}
            {recent.map((item) => (
              <article key={item.id} className="history-item">
                <div>
                  <strong>{item.priority}</strong>
                  <span>{item.sentiment}</span>
                </div>
                <p>{item.summary}</p>
              </article>
            ))}
          </div>
        </aside>
      </section>
    </main>
  );
}

function Metric({ icon, label, value }) {
  return (
    <article className="metric">
      {icon}
      <span>{label}</span>
      <strong>{value}</strong>
    </article>
  );
}

function AnalysisCard({ analysis }) {
  if (!analysis) {
    return (
      <section className="analysis empty-state">
        <Bot size={42} />
        <h2>Waiting for a ticket</h2>
        <p>The backend will classify priority, estimate sentiment, create tags, and draft a customer reply.</p>
      </section>
    );
  }

  return (
    <section className="analysis">
      <div className="analysis-header">
        <div>
          <span className="eyebrow">LLM output</span>
          <h2>Analysis result</h2>
        </div>
        <span className={`priority ${analysis.priority}`}>{analysis.priority}</span>
      </div>

      <div className="result-grid">
        <Result label="Sentiment" value={analysis.sentiment} />
        <Result label="Escalation" value={analysis.escalation_required ? "required" : "not needed"} />
      </div>

      <div className="block">
        <span>Summary</span>
        <p>{analysis.summary}</p>
      </div>

      <div className="tags">
        {analysis.tags.map((tag) => (
          <span key={tag}>{tag}</span>
        ))}
      </div>

      <div className="block">
        <span>Suggested reply</span>
        <p>{analysis.suggested_reply}</p>
      </div>
    </section>
  );
}

function Result({ label, value }) {
  return (
    <article className="result">
      <span>{label}</span>
      <strong>{value}</strong>
    </article>
  );
}

createRoot(document.getElementById("root")).render(<App />);

