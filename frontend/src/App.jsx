import { useState } from "react";
import { checkBackendHealth } from "./services/api";
import "./App.css";

function App() {
  const [health, setHealth] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleHealthCheck() {
    setLoading(true);
    setError("");
    setHealth(null);

    try {
      const data = await checkBackendHealth();
      setHealth(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="app-container">
      <section className="hero">
        <div className="brand">KNOWLIX AI</div>

        <h1>
          One Platform.
          <br />
          Every Document.
          <br />
          <span>Infinite Knowledge.</span>
        </h1>

        <p className="description">
          Your intelligent multi-format document
          question-answering assistant.
        </p>

        <button
          onClick={handleHealthCheck}
          disabled={loading}
        >
          {loading ? "Checking..." : "Check Backend Status"}
        </button>

        {health && (
          <div className="status success">
            <h3>Backend Connected</h3>
            <p>Status: {health.status}</p>
            <p>Application: {health.application}</p>
            <p>Version: {health.version}</p>
          </div>
        )}

        {error && (
          <div className="status error">
            <p>{error}</p>
            <p>
              Make sure the FastAPI backend is running.
            </p>
          </div>
        )}
      </section>
    </main>
  );
}

export default App;
