import { useEffect, useId, useState } from "react";

export type ActivityItem = {
  id: string;
  kind: "tool" | "e2b" | "job" | "compaction";
  name?: string;
  callId?: string;
  args?: string;
  result?: string;
  message?: string;
  enabled?: boolean;
  before?: number;
  after?: number;
  summary?: string;
};

type Props = {
  items: ActivityItem[];
  /** When true, new steps auto-expand the panel (in-flight turn). */
  live?: boolean;
};

function chipLabel(item: ActivityItem): string {
  switch (item.kind) {
    case "e2b":
      return item.message ?? "E2B";
    case "job":
      return item.message ?? "Background";
    default:
      return "Activity";
  }
}

function formatPayload(text: string): string {
  try {
    return JSON.stringify(JSON.parse(text), null, 2);
  } catch {
    return text;
  }
}

function ToolStepCard({ item }: { item: ActivityItem }) {
  const [open, setOpen] = useState(false);
  const done = item.result !== undefined;

  return (
    <li className="tool-step">
      <button
        type="button"
        className="tool-step-header"
        aria-expanded={open}
        onClick={() => setOpen((v) => !v)}
      >
        <span className="tool-step-caret" aria-hidden="true">
          {open ? "▾" : "▸"}
        </span>
        <span className="tool-step-name">{item.name || "tool"}</span>
        <span className={`tool-step-state tool-step-state--${done ? "done" : "running"}`}>
          {done ? "✓ done" : "running"}
        </span>
      </button>
      {open && (
        <div className="tool-step-body">
          <p className="tool-step-label">Arguments</p>
          <pre className="tool-step-pre">
            {item.args ? formatPayload(item.args) : "(no arguments)"}
          </pre>
          <p className="tool-step-label">Result</p>
          {done ? (
            <pre className="tool-step-pre">{formatPayload(item.result ?? "")}</pre>
          ) : (
            <p className="tool-step-pending">Waiting for the tool…</p>
          )}
        </div>
      )}
    </li>
  );
}

function CompactionStepCard({ item }: { item: ActivityItem }) {
  const [open, setOpen] = useState(false);

  return (
    <li className="tool-step">
      <button
        type="button"
        className="tool-step-header"
        aria-expanded={open}
        onClick={() => setOpen((v) => !v)}
      >
        <span className="tool-step-caret" aria-hidden="true">
          {open ? "▾" : "▸"}
        </span>
        <span className="tool-step-name">compaction</span>
        <span className="tool-step-state tool-step-state--done">
          {item.before} → {item.after} messages
        </span>
      </button>
      {open && (
        <div className="tool-step-body">
          <p className="tool-step-label">Summary</p>
          <pre className="tool-step-pre">{item.summary || "(no summary)"}</pre>
        </div>
      )}
    </li>
  );
}

function activitySummary(count: number): string {
  return count === 1 ? "1 step" : `${count} steps`;
}

export function ActivityPanel({ items, live = false }: Props) {
  const panelId = useId();
  const [expanded, setExpanded] = useState(false);

  useEffect(() => {
    if (live) setExpanded(true);
  }, [live, items.length]);

  if (!items.length) return null;

  return (
    <section className="activity-panel" aria-label="Agent activity">
      <button
        type="button"
        className="activity-toggle"
        aria-expanded={expanded}
        aria-controls={panelId}
        onClick={() => setExpanded((v) => !v)}
      >
        <span className="activity-toggle-label">Activity</span>
        <span className="activity-toggle-summary muted">{activitySummary(items.length)}</span>
        <svg
          className={`activity-chevron${expanded ? " activity-chevron--open" : ""}`}
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          strokeWidth="2"
          aria-hidden
        >
          <path d="M6 9l6 6 6-6" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      </button>
      {expanded && (
        <ul id={panelId} className="activity-chips">
          {items.map((item) =>
            item.kind === "tool" ? (
              <ToolStepCard key={item.id} item={item} />
            ) : item.kind === "compaction" ? (
              <CompactionStepCard key={item.id} item={item} />
            ) : (
            <li
              key={item.id}
              className={`activity-chip activity-chip--${item.kind}${
                item.kind === "e2b"
                  ? item.enabled === false
                    ? " activity-chip--off"
                    : item.enabled
                      ? " activity-chip--on"
                      : ""
                  : ""
              }`}
            >
              <span className="activity-chip-kind" aria-hidden="true">
                {item.kind === "e2b" && "◉"}
                {item.kind === "job" && "↻"}
              </span>
              <span className="activity-chip-text">{chipLabel(item)}</span>
            </li>
            )
          )}
        </ul>
      )}
    </section>
  );
}