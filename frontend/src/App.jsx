import { useCallback, useEffect, useRef, useState } from "react";
import { getHealth, runResearch } from "./api.js";
import Sidebar from "./components/Sidebar.jsx";
import Stepper, { STAGES } from "./components/Stepper.jsx";
import Output from "./components/Output.jsx";

const HISTORY_KEY = "research-desk:history";
const MAX_HISTORY = 10;

const EXAMPLES = [
  "Impact of AI on healthcare in 2026",
  "LangChain vs LangGraph for agent workflows",
  "State of solid-state batteries",
];

function loadHistory() {
  try {
    return JSON.parse(localStorage.getItem(HISTORY_KEY)) ?? [];
  } catch {
    return [];
  }
}

function saveHistory(items) {
  try {
    localStorage.setItem(HISTORY_KEY, JSON.stringify(items));
  } catch {
    /* storage full or unavailable: history is a convenience only */
  }
}

export default function App() {
  const [topic, setTopic] = useState("");
  const [status, setStatus] = useState("idle"); // idle | running | done | error
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [activeStage, setActiveStage] = useState("report");
  const [elapsed, setElapsed] = useState(0);
  const [history, setHistory] = useState(loadHistory);
  const [health, setHealth] = useState(null); // null = checking, object = ok, false = down
  const abortRef = useRef(null);

  useEffect(() => {
    getHealth().then(setHealth).catch(() => setHealth(false));
  }, []);

  useEffect(() => {
    if (status !== "running") return;
    const start = Date.now();
    setElapsed(0);
    const id = setInterval(() => setElapsed(Math.floor((Date.now() - start) / 1000)), 1000);
    return () => clearInterval(id);
  }, [status]);

  const start = useCallback(
    async (value) => {
      const text = (value ?? topic).trim();
      if (text.length < 3 || status === "running") return;

      abortRef.current?.abort();
      const controller = new AbortController();
      abortRef.current = controller;

      setTopic(text);
      setStatus("running");
      setError("");
      setResult(null);
      setActiveStage("report");

      try {
        const data = await runResearch(text, controller.signal);
        setResult(data);
        setStatus("done");
        setHistory((prev) => {
          const next = [
            { id: crypto.randomUUID(), createdAt: Date.now(), ...data },
            ...prev.filter((h) => h.topic !== data.topic),
          ].slice(0, MAX_HISTORY);
          saveHistory(next);
          return next;
        });
      } catch (err) {
        if (err.name === "AbortError") {
          setStatus("idle");
          return;
        }
        setError(err.message || "Something went wrong.");
        setStatus("error");
      }
    },
    [topic, status]
  );

  const cancel = () => abortRef.current?.abort();

  const openFromHistory = (item) => {
    abortRef.current?.abort();
    setTopic(item.topic);
    setResult(item);
    setStatus("done");
    setActiveStage("report");
    setError("");
  };

  const deleteFromHistory = (id) => {
    setHistory((prev) => {
      const next = prev.filter((h) => h.id !== id);
      saveHistory(next);
      return next;
    });
  };

  const newBriefing = () => {
    abortRef.current?.abort();
    setTopic("");
    setResult(null);
    setStatus("idle");
    setError("");
  };

  const onKeyDown = (e) => {
    if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) {
      e.preventDefault();
      start();
    }
  };

  const running = status === "running";
  const keysMissing =
    health && (!health.google_api_key_set || !health.tavily_api_key_set);

  return (
    <div className="shell">
      <Sidebar
        history={history}
        activeTopic={status === "done" ? result?.topic : null}
        onOpen={openFromHistory}
        onDelete={deleteFromHistory}
        onNew={newBriefing}
      />

      <main className="main">
        {health === false && (
          <div className="banner banner-error" role="alert">
            Can't reach the API. Start it with <code>uvicorn api:app --reload</code> and refresh.
          </div>
        )}
        {keysMissing && (
          <div className="banner banner-warn" role="alert">
            The API is running but {!health.google_api_key_set && "GOOGLE_API_KEY"}
            {!health.google_api_key_set && !health.tavily_api_key_set && " and "}
            {!health.tavily_api_key_set && "TAVILY_API_KEY"} isn't set in its environment.
          </div>
        )}

        <section className="ask">
          <h1>What should the agents look into?</h1>
          <label className="sr-only" htmlFor="topic">
            Research topic
          </label>
          <textarea
            id="topic"
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
            onKeyDown={onKeyDown}
            placeholder="Describe a topic, question or comparison"
            rows={3}
            maxLength={500}
            disabled={running}
          />
          <div className="ask-row">
            <div className="chips">
              {EXAMPLES.map((ex) => (
                <button
                  key={ex}
                  type="button"
                  className="chip"
                  disabled={running}
                  onClick={() => setTopic(ex)}
                >
                  {ex}
                </button>
              ))}
            </div>
            {running ? (
              <button type="button" className="btn btn-ghost" onClick={cancel}>
                Cancel
              </button>
            ) : (
              <button
                type="button"
                className="btn btn-primary"
                disabled={topic.trim().length < 3}
                onClick={() => start()}
              >
                Start research
              </button>
            )}
          </div>
        </section>

        <Stepper
          status={status}
          result={result}
          active={activeStage}
          onSelect={setActiveStage}
          elapsed={elapsed}
        />

        {status === "idle" && (
          <p className="empty">
            Four agents run in order: search, read, write, critique. The report and each
            agent's raw output appear here when they finish, usually within a minute or two.
          </p>
        )}

        {running && (
          <p className="running-note" role="status">
            The agents are working on “{topic}”. This page updates when the pipeline finishes.
          </p>
        )}

        {status === "error" && (
          <div className="error-card" role="alert">
            <strong>The research didn't finish.</strong>
            <p>{error}</p>
            <button type="button" className="btn btn-primary" onClick={() => start()}>
              Try again
            </button>
          </div>
        )}

        {status === "done" && result && (
          <Output result={result} stage={STAGES.find((s) => s.id === activeStage)} />
        )}
      </main>
    </div>
  );
}
