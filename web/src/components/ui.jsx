import { useCallback, useEffect, useState } from "react";

export const COLORS = ["#2F6FEB", "#2AA6A0", "#E0A23B", "#7A8FD6", "#1B3A6B", "#8CB8E8"];
export const catColor = (names, name) => COLORS[Math.max(0, names.indexOf(name)) % COLORS.length];
export const pct = (v, d = 1) => `${(v * 100).toFixed(d)}%`;

export function useFetch(fn) {
  const [state, setState] = useState({ data: null, error: null, loading: true });
  const load = useCallback(() => {
    setState((s) => ({ ...s, loading: true, error: null }));
    fn()
      .then((data) => setState({ data, error: null, loading: false }))
      .catch((error) => setState({ data: null, error, loading: false }));
  }, [fn]);
  useEffect(load, [load]);
  return { ...state, reload: load };
}

export const PageHead = ({ title, children }) => (
  <div className="page-head">
    <h1>{title}</h1>
    {children && <p>{children}</p>}
  </div>
);

export const Card = ({ title, note, children, className = "" }) => (
  <section className={`card ${className}`}>
    {(title || note) && (
      <header className="card-head">
        {title && <h2>{title}</h2>}
        {note && <span>{note}</span>}
      </header>
    )}
    {children}
  </section>
);

export const Metric = ({ label, value, hint }) => (
  <div className="metric">
    <span className="metric-label">{label}</span>
    <strong className="metric-value">{value}</strong>
    {hint && <span className="metric-hint">{hint}</span>}
  </div>
);

export const Spinner = ({ label = "Loading" }) => (
  <span className="spinner-wrap" role="status">
    <span className="spinner" />
    {label}
  </span>
);

export const ErrorBox = ({ error, onRetry }) => (
  <div className="alert alert-error" role="alert">
    <div>
      <strong>Something went wrong</strong>
      <p>{error?.message || "Unknown error."}</p>
    </div>
    {onRetry && (
      <button className="btn btn-ghost" onClick={onRetry}>
        Try again
      </button>
    )}
  </div>
);

export const Loading = ({ label }) => (
  <div className="loading-block">
    <Spinner label={label} />
  </div>
);

/** Renders loading / error states, otherwise calls children(data). */
export function Async({ state, children, label }) {
  if (state.loading) return <Loading label={label} />;
  if (state.error) return <ErrorBox error={state.error} onRetry={state.reload} />;
  return children(state.data);
}

/** Prediction result shared by the Classify and Live pages. */
export function Prediction({ result }) {
  const top = result.top3;
  return (
    <div className="prediction">
      {!result.known_words && (
        <div className="alert alert-warn" role="alert">
          <div>
            <strong>No recognised words</strong>
            <p>None of the words in this text appeared in the training data, so the category below is only a guess.</p>
          </div>
        </div>
      )}
      {result.known_words && result.low_confidence && (
        <div className="alert alert-warn" role="alert">
          <div>
            <strong>Low confidence</strong>
            <p>The model is not very sure about this one. Compare the top categories below.</p>
          </div>
        </div>
      )}
      <div className="pred-main">
        <div>
          <span className="metric-label">Predicted category</span>
          <strong className="pred-cat">{result.category}</strong>
        </div>
        <div className="pred-conf">
          <span className="metric-label">Confidence</span>
          <strong>{pct(result.confidence)}</strong>
        </div>
      </div>
      <div className="meter" aria-hidden="true">
        <span style={{ width: pct(result.confidence, 1) }} />
      </div>
      <h3 className="sub">Top 3 categories</h3>
      <ul className="bars">
        {top.map((t, i) => (
          <li key={t.category}>
            <span className="bar-name">{t.category}</span>
            <span className="bar-track">
              <span className={`bar-fill ${i === 0 ? "lead" : ""}`} style={{ width: pct(t.confidence) }} />
            </span>
            <span className="bar-val">{pct(t.confidence)}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
