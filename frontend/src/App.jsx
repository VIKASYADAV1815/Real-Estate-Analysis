import React, { useState } from "react";
import { Line } from "react-chartjs-2";
import {
  Chart as ChartJS,
  LineElement,
  PointElement,
  LinearScale,
  Title,
  Tooltip,
  Legend
} from "chart.js";

ChartJS.register(LineElement, PointElement, LinearScale, Title, Tooltip, Legend);

export default function App() {
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [summary, setSummary] = useState("");
  const [chart, setChart] = useState(null);
  const [table, setTable] = useState(null);
  const [dataText, setDataText] = useState("");
  const [uploading, setUploading] = useState(false);

  async function runQuery() {
    setLoading(true);
    try {
      const res = await fetch("http://localhost:8000/api/query", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query })
      });
      const data = await res.json();
      setSummary(data.summary || "");
      setChart(data.chart || null);
      setTable(data.table || null);
    } catch (e) {
      setSummary("Failed to fetch data");
      setChart(null);
      setTable(null);
    } finally {
      setLoading(false);
    }
  }

  const chartData = chart ? {
    labels: chart.labels,
    datasets: (chart.datasets || []).map((d) => ({
      label: d.label,
      data: d.data,
      borderColor: "#60a5fa",
      backgroundColor: "rgba(96,165,250,0.2)",
      tension: 0.2
    }))
  } : null;

  return (
    <div className="container py-4">
      <h2 className="mb-3">Real Estate Chatbot</h2>
      <div className="card bg-secondary mb-3">
        <div className="card-body">
          <h5 className="card-title">Upload Data (paste text)</h5>
          <textarea className="form-control mb-2" rows={6} value={dataText} onChange={(e) => setDataText(e.target.value)} />
          <button className="btn btn-outline-light" disabled={uploading || !dataText.trim()} onClick={async () => {
            setUploading(true);
            try {
              const res = await fetch("http://localhost:8000/api/upload", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ text: dataText }) });
              const data = await res.json();
              setSummary(`Loaded areas: ${(data.areas || []).join(', ')}`);
            } catch (e) {}
            setUploading(false);
          }}>Upload</button>
        </div>
      </div>
      <div className="input-group mb-3">
        <input
          type="text"
          className="form-control"
          placeholder="e.g. Analyze Wakad, Compare Ambegaon Budruk and Aundh demand trends"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <button className="btn btn-primary" onClick={runQuery} disabled={loading}>
          {loading ? "Loading..." : "Ask"}
        </button>
      </div>
      {summary && (
        <div className="card bg-secondary mb-3">
          <div className="card-body">
            <h5 className="card-title">Summary</h5>
            <p className="card-text">{summary}</p>
          </div>
        </div>
      )}
      {chartData && (
        <div className="card bg-secondary mb-3">
          <div className="card-body">
            <h5 className="card-title">Chart</h5>
            <Line data={chartData} />
          </div>
        </div>
      )}
      {table && !Array.isArray(table) && (
        <div className="card bg-secondary mb-3">
          <div className="card-body">
            <h5 className="card-title">Tables</h5>
            {Object.keys(table).map((key) => (
              <div key={key} className="mb-3">
                <h6>{key}</h6>
                <Table rows={table[key]} />
              </div>
            ))}
          </div>
        </div>
      )}
      {table && Array.isArray(table) && (
        <div className="card bg-secondary mb-3">
          <div className="card-body">
            <h5 className="card-title">Table</h5>
            <Table rows={table} />
          </div>
        </div>
      )}
    </div>
  );
}

function Table({ rows }) {
  if (!rows || rows.length === 0) return <div>No rows</div>;
  const columns = Object.keys(rows[0] || {});
  return (
    <div className="table-responsive">
      <table className="table table-dark table-striped">
        <thead>
          <tr>
            {columns.map((c) => (
              <th key={c}>{c}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i}>
              {columns.map((c) => (
                <td key={c}>{String(r[c])}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
