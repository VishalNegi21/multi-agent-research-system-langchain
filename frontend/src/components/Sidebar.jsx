function timeAgo(ts) {
  const diff = Math.max(0, Date.now() - ts);
  const mins = Math.floor(diff / 60000);
  if (mins < 1) return "just now";
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.floor(mins / 60);
  if (hrs < 24) return `${hrs}h ago`;
  return `${Math.floor(hrs / 24)}d ago`;
}

export default function Sidebar({ history, activeTopic, onOpen, onDelete, onNew }) {
  return (
    <aside className="sidebar">
      <div className="brand">Research Desk</div>
      <button type="button" className="btn btn-outline btn-block" onClick={onNew}>
        New briefing
      </button>

      <h2 className="side-title">Past briefings</h2>
      {history.length === 0 ? (
        <p className="side-empty">Finished reports are saved here, in this browser only.</p>
      ) : (
        <ul className="history">
          {history.map((item) => (
            <li key={item.id} className={item.topic === activeTopic ? "is-current" : ""}>
              <button type="button" className="history-open" onClick={() => onOpen(item)}>
                <span className="history-topic">{item.topic}</span>
                <span className="history-time">{timeAgo(item.createdAt)}</span>
              </button>
              <button
                type="button"
                className="history-del"
                aria-label={`Delete briefing: ${item.topic}`}
                onClick={() => onDelete(item.id)}
              >
                ×
              </button>
            </li>
          ))}
        </ul>
      )}
    </aside>
  );
}
