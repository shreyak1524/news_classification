import { useState } from "react";
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api } from "../api.js";
import { Async, Card, Metric, PageHead, pct, useFetch } from "../components/ui.jsx";

function Heatmap({ classes, matrix }) {
  const [hover, setHover] = useState(null);
  const rowTotals = matrix.map((r) => r.reduce((a, b) => a + b, 0));
  return (
    <div>
      <div className="heat-scroll">
        <div className="heat" style={{ gridTemplateColumns: `110px repeat(${classes.length}, minmax(54px, 1fr))` }}>
          <span />
          {classes.map((c) => (
            <span key={c} className="heat-col">{c}</span>
          ))}
          {matrix.map((row, i) => (
            <div key={classes[i]} className="heat-row">
              <span className="heat-label">{classes[i]}</span>
              {row.map((v, j) => {
                const share = rowTotals[i] ? v / rowTotals[i] : 0;
                return (
                  <button
                    key={j}
                    type="button"
                    className={`heat-cell ${i === j ? "diag" : ""} ${hover?.i === i && hover?.j === j ? "active" : ""}`}
                    style={{ background: i === j ? `rgba(47,111,235,${0.12 + share * 0.88})` : v ? `rgba(224,100,59,${0.2 + share * 0.8})` : "#F3F6FB", color: share > 0.55 ? "#fff" : "#12284A" }}
                    onMouseEnter={() => setHover({ i, j, v, share })}
                    onFocus={() => setHover({ i, j, v, share })}
                    onMouseLeave={() => setHover(null)}
                    onBlur={() => setHover(null)}
                    aria-label={`Actual ${classes[i]}, predicted ${classes[j]}: ${v}`}
                  >
                    {v}
                  </button>
                );
              })}
            </div>
          ))}
        </div>
      </div>
      <p className="muted heat-note" aria-live="polite">
        {hover
          ? `${hover.v} of ${rowTotals[hover.i]} actual ${classes[hover.i]} samples were predicted as ${classes[hover.j]} (${pct(hover.share)}).`
          : "Rows are the actual category, columns the predicted category. Hover over a cell for details."}
      </p>
    </div>
  );
}

export default function Performance() {
  const state = useFetch(api.performance);
  return (
    <>
      <PageHead title="Model performance">Evaluated on the held-out test samples the model never saw during training.</PageHead>
      <Async state={state} label="Evaluating model">
        {(d) => {
          const chart = d.per_class.map((c) => ({ name: c.category, Precision: c.precision, Recall: c.recall, "F1-score": c.f1 }));
          return (
            <>
              <div className="grid metrics">
                <Metric label="Accuracy" value={pct(d.accuracy, 2)} />
                <Metric label="Precision" value={pct(d.macro_precision, 2)} hint="macro average" />
                <Metric label="Recall" value={pct(d.macro_recall, 2)} hint="macro average" />
                <Metric label="F1-score" value={pct(d.macro_f1, 2)} hint="macro average" />
                <Metric label="Test samples" value={d.num_test_samples} />
              </div>
              <div className="grid two">
                <Card title="Precision, recall and F1-score by category">
                  <div className="chart tall">
                    <ResponsiveContainer>
                      <BarChart data={chart} margin={{ left: -12 }}>
                        <CartesianGrid vertical={false} stroke="#E6ECF5" />
                        <XAxis dataKey="name" tickLine={false} axisLine={false} fontSize={12} />
                        <YAxis domain={[0.7, 1]} ticks={[0.7, 0.8, 0.9, 1]} tickFormatter={(v) => `${Math.round(v * 100)}%`} tickLine={false} axisLine={false} fontSize={12} />
                        <Tooltip formatter={(v) => pct(v)} cursor={{ fill: "#F1F5FB" }} />
                        <Legend iconType="circle" />
                        <Bar dataKey="Precision" fill="#2F6FEB" radius={[3, 3, 0, 0]} />
                        <Bar dataKey="Recall" fill="#2AA6A0" radius={[3, 3, 0, 0]} />
                        <Bar dataKey="F1-score" fill="#E0A23B" radius={[3, 3, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                  <p className="muted">The value axis starts at 70% to make small differences visible.</p>
                </Card>
                <Card title="Confusion matrix" note="actual vs predicted">
                  <Heatmap classes={d.classes} matrix={d.confusion_matrix} />
                </Card>
              </div>
              <Card title="Per-category performance">
                <div className="table-scroll">
                  <table>
                    <thead>
                      <tr>
                        <th>Category</th>
                        <th className="num">Precision</th>
                        <th className="num">Recall</th>
                        <th className="num">F1-score</th>
                        <th className="num">Support</th>
                      </tr>
                    </thead>
                    <tbody>
                      {d.per_class.map((c) => (
                        <tr key={c.category}>
                          <td>{c.category}</td>
                          <td className="num">{c.precision.toFixed(3)}</td>
                          <td className="num">{c.recall.toFixed(3)}</td>
                          <td className="num">{c.f1.toFixed(3)}</td>
                          <td className="num">{c.support}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </Card>
              <Card title="Classification report" note="from scikit-learn">
                <pre className="report">{d.report_text}</pre>
              </Card>
            </>
          );
        }}
      </Async>
    </>
  );
}
