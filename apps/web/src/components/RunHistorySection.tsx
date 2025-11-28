import { useEffect, useState } from "react";
import type { RunListItem } from "../types";
import "./RunHistorySection.css";

interface RunHistorySectionProps {
  onSelectRun: (runId: string) => void;
  currentRunId: string | null;
}

const API_BASE_URL = "http://localhost:8000";

export default function RunHistorySection({
  onSelectRun,
  currentRunId,
}: RunHistorySectionProps) {
  const [runs, setRuns] = useState<RunListItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchRuns();
  }, []);

  const fetchRuns = async () => {
    try {
      setLoading(true);
      const response = await fetch(`${API_BASE_URL}/runs`);
      if (response.ok) {
        const data = await response.json();
        setRuns(data);
      } else {
        setError("Failed to load history");
      }
    } catch (err) {
      setError("Error loading history");
      console.error("Error fetching runs:", err);
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString("en-US", {
      month: "short",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  };

  const getStatusBadgeClass = (status: string) => {
    switch (status) {
      case "complete":
        return "status-complete";
      case "error":
        return "status-error";
      case "analyzing":
      case "transcribing":
        return "status-processing";
      default:
        return "status-pending";
    }
  };

  if (loading) {
    return (
      <div className="history-section">
        <h3>Run History</h3>
        <p className="history-loading">Loading history...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="history-section">
        <h3>Run History</h3>
        <p className="history-error">{error}</p>
      </div>
    );
  }

  if (runs.length === 0) {
    return (
      <div className="history-section">
        <h3>Run History</h3>
        <p className="history-empty">No previous runs yet</p>
      </div>
    );
  }

  return (
    <div className="history-section">
      <div className="history-header">
        <h3>Run History</h3>
        <button className="refresh-button" onClick={fetchRuns} title="Refresh">
          ↻
        </button>
      </div>

      <div className="history-list">
        {runs.map((run) => (
          <div
            key={run.id}
            className={`history-item ${
              run.id === currentRunId ? "active" : ""
            }`}
            onClick={() => onSelectRun(run.id)}>
            <div className="history-item-header">
              <span className="history-filename">{run.filename}</span>
              <span
                className={`status-badge ${getStatusBadgeClass(run.status)}`}>
                {run.status}
              </span>
            </div>
            <div className="history-item-meta">
              <span className="history-date">{formatDate(run.created_at)}</span>
              <span className={`language-badge language-${run.language}`}>
                {run.language.toUpperCase()}
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
