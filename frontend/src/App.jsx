import SeverityBadge from "./components/SeverityBadge";
import { useEffect, useState } from "react";
import {
  fetchIncidents,
  analyzeIncidentSeverity,
} from "./api/incidents";

export default function App() {
  const [incidents, setIncidents] = useState([]);
  const [error, setError] = useState(null);
  const [loadingId, setLoadingId] = useState(null);

  useEffect(() => {
    fetchIncidents()
      .then((res) => setIncidents(res.data))
      .catch(() => setError("Failed to load incidents"));
  }, []);

  const handleAnalyzeClick = async (id) => {
    try {
      setLoadingId(id);

      const res = await analyzeIncidentSeverity(id);

      setIncidents((prev) =>
        prev.map((incident) =>
          incident.id === id
            ? {
                ...incident,
                severity: res.data.severity,
                analyzedAt: new Date().toISOString(),
              }
            : incident
        )
      );
    } catch (err) {
      console.error("Severity analysis failed", err);
    } finally {
      setLoadingId(null);
    }
  };

  return (
    <div style={{ padding: "2rem" }}>
      <h1>AI-Powered SOC</h1>

      {error && <p style={{ color: "red" }}>{error}</p>}

      <ul>
        {incidents.map((incident) => (
          <li key={incident.id} style={{ marginBottom: "1.5rem" }}>
            <strong>{incident.title}</strong>
            <div>Status: {incident.status}</div>
            <div>Created: {incident.created_at}</div>

            <SeverityBadge severity={incident.severity} />
            {incident.analyzedAt && (
              <div style={{ fontSize: "12px", color: "#6b7280", marginTop: "4px" }}>
                Analyzed at: {new Date(incident.analyzedAt).toLocaleString()}
              </div>
            )}
            <button
              style={{ marginTop: "0.5rem" }}
              disabled={loadingId === incident.id || incident.analyzedAt}
              onClick={() => handleAnalyzeClick(incident.id)}
            >
              {loadingId === incident.id
                ? "Analyzing…"
                : incident.analyzedAt
                ? "Analyzed"
                : "Analyze Severity"}
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
}
