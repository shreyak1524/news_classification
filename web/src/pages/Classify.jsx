import { useState } from "react";
import { api } from "../api.js";
import { Card, ErrorBox, PageHead, Prediction, Spinner } from "../components/ui.jsx";

const EXAMPLES = [
  "India wins cricket match by six wickets in thrilling chase",
  "Stock market rises as investors cheer strong quarterly results",
  "Scientists develop a new artificial intelligence system for medical diagnosis",
];

export default function Classify() {
  const [text, setText] = useState("");
  const [state, setState] = useState({ loading: false, error: null, result: null });

  async function submit(e) {
    e.preventDefault();
    if (!text.trim()) {
      setState({ loading: false, result: null, error: new Error("Enter a headline or article to classify.") });
      return;
    }
    setState({ loading: true, error: null, result: null });
    try {
      setState({ loading: false, error: null, result: await api.classify(text) });
    } catch (error) {
      setState({ loading: false, error, result: null });
    }
  }

  return (
    <>
      <PageHead title="Classify news">Paste a headline or article. The trained model predicts its category.</PageHead>
      <div className="grid two">
        <Card title="Input">
          <form onSubmit={submit}>
            <label htmlFor="news-text" className="sr-only">
              News headline or article
            </label>
            <textarea
              id="news-text"
              rows={8}
              maxLength={5000}
              value={text}
              onChange={(e) => setText(e.target.value)}
              placeholder="Type or paste a news headline or article…"
            />
            <div className="row between">
              <span className="muted">{text.length} / 5000</span>
              <button className="btn" type="submit" disabled={state.loading}>
                {state.loading ? <Spinner label="Classifying" /> : "Classify news"}
              </button>
            </div>
          </form>
          <h3 className="sub">Try an example</h3>
          <div className="chips">
            {EXAMPLES.map((ex) => (
              <button key={ex} type="button" className="chip" onClick={() => setText(ex)}>
                {ex}
              </button>
            ))}
          </div>
        </Card>
        <Card title="Result">
          {state.error && <ErrorBox error={state.error} />}
          {state.result && <Prediction result={state.result} />}
          {!state.error && !state.result && <p className="muted">Classify some text to see the predicted category and confidence.</p>}
        </Card>
      </div>
    </>
  );
}
