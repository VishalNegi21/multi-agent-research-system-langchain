export const STAGES = [
  { id: "search", label: "Search agent", hint: "Finds sources", field: "search_result" },
  { id: "reader", label: "Reader agent", hint: "Extracts page content", field: "scraped_content" },
  { id: "report", label: "Writer", hint: "Drafts the report", field: "report" },
  { id: "feedback", label: "Critic", hint: "Reviews the draft", field: "feedback" },
];

function formatTime(s) {
  const m = Math.floor(s / 60);
  return `${m}:${String(s % 60).padStart(2, "0")}`;
}

/**
 * Doubles as the results navigation: once a run finishes, each stage
 * becomes a tab for that agent's output.
 */
export default function Stepper({ status, result, active, onSelect, elapsed }) {
  const running = status === "running";
  const done = status === "done";

  return (
    <div className="stepper-wrap">
      <ol className={`stepper ${running ? "is-running" : ""}`} role="tablist" aria-label="Agent outputs">
        {STAGES.map((stage, i) => {
          const selected = done && active === stage.id;
          return (
            <li key={stage.id} className="step" style={{ "--i": i }}>
              <button
                type="button"
                role="tab"
                aria-selected={selected}
                disabled={!done}
                className={`step-btn ${selected ? "is-active" : ""} ${done ? "is-done" : ""}`}
                onClick={() => onSelect(stage.id)}
              >
                <span className="step-dot" aria-hidden="true" />
                <span className="step-label">{stage.label}</span>
                <span className="step-hint">{stage.hint}</span>
              </button>
            </li>
          );
        })}
      </ol>
      {running && <div className="timer" aria-live="off">{formatTime(elapsed)}</div>}
      {done && result?.duration_seconds != null && (
        <div className="timer">Finished in {Math.round(result.duration_seconds)}s</div>
      )}
    </div>
  );
}
