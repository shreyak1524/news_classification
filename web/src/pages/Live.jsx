import { useState } from "react";
import { api } from "../api.js";
import { Card, ErrorBox, PageHead, Prediction, Spinner } from "../components/ui.jsx";

const fmtDate = (iso) => {
  const d = new Date(iso);
  return iso && !isNaN(d) ? d.toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" }) : "Not provided";
};

export default function Live() {
  const [state, setState] = useState({ loading: false, error: null, article: null });

  async function fetchNews() {
    setState((s) => ({ ...s, loading: true, error: null }));
    try {
      setState({ loading: false, error: null, article: await api.news() });
    } catch (error) {
      setState((s) => ({ ...s, loading: false, error }));
    }
  }

  const { article, error, loading } = state;
  const notConfigured = error?.code === "api_key_missing" || error?.code === "api_key_invalid";

  return (
    <>
      <PageHead title="Live news classification">
        Fetch a current headline from GNews and classify it with the trained model. The category comes from the model, not from the news source.
      </PageHead>
      <div className="row">
        <button className="btn" onClick={fetchNews} disabled={loading}>
          {loading ? <Spinner label="Fetching news" /> : article ? "Fetch another article" : "Fetch news"}
        </button>
      </div>
      {error &&
        (notConfigured ? (
          <div className="alert alert-warn" role="alert">
            <div>
              <strong>News API not configured</strong>
              <p>{error.message}</p>
            </div>
          </div>
        ) : (
          <ErrorBox error={error} onRetry={fetchNews} />
        ))}
      {article ? (
        <div className="grid two live">
          <Card title="Article">
            <h2 className="headline">{article.headline}</h2>
            <p className="desc">{article.description || "No description was provided for this article."}</p>
            <dl className="meta">
              <div>
                <dt>Source</dt>
                <dd>{article.source}</dd>
              </div>
              <div>
                <dt>Published</dt>
                <dd>{fmtDate(article.published)}</dd>
              </div>
            </dl>
          </Card>
          <Card title="Model prediction">
            <Prediction result={article.prediction} />
          </Card>
        </div>
      ) : (
        !error && !loading && <p className="muted">Select Fetch news to load an article.</p>
      )}
    </>
  );
}
