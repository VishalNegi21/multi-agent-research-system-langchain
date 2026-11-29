import { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

const mdComponents = {
  a: ({ node, ...props }) => <a {...props} target="_blank" rel="noopener noreferrer" />,
};

function slugify(text) {
  return (
    text
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, "-")
      .replace(/(^-|-$)/g, "")
      .slice(0, 60) || "research-report"
  );
}

function download(filename, text) {
  const url = URL.createObjectURL(new Blob([text], { type: "text/markdown" }));
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

export default function Output({ result, stage }) {
  const [copied, setCopied] = useState(false);
  const text = result[stage.field] ?? "";
  const isReport = stage.id === "report";
  const rendersMarkdown = isReport || stage.id === "feedback";

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    } catch {
      /* clipboard blocked */
    }
  };

  return (
    <article className="output" aria-live="polite">
      <header className="output-head">
        <div>
          <h2>{isReport ? result.topic : stage.label}</h2>
          {!isReport && <p className="output-sub">{stage.hint} for “{result.topic}”</p>}
        </div>
        <div className="output-actions">
          <button type="button" className="btn btn-outline" onClick={copy}>
            {copied ? "Copied" : "Copy"}
          </button>
          {isReport && (
            <button
              type="button"
              className="btn btn-primary"
              onClick={() => download(`${slugify(result.topic)}.md`, text)}
            >
              Download .md
            </button>
          )}
        </div>
      </header>

      {rendersMarkdown ? (
        <div className={isReport ? "prose prose-report" : "prose"}>
          <ReactMarkdown remarkPlugins={[remarkGfm]} components={mdComponents}>
            {text}
          </ReactMarkdown>
        </div>
      ) : (
        <pre className="raw">{text}</pre>
      )}
    </article>
  );
}
