import { Bar, BarChart, CartesianGrid, Cell, Legend, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api } from "../api.js";
import { Async, Card, COLORS, Metric, PageHead, useFetch } from "../components/ui.jsx";

const STEPS = [
  ["Excel dataset", "One category per column"],
  ["Preprocessing", "Clean text, drop duplicates"],
  ["Train/test split", "80% / 20%, stratified"],
  ["TF-IDF", "Words and two-word phrases"],
  ["Logistic Regression", "Probability per category"],
  ["Evaluation", "Held-out test samples"],
];

export const Workflow = () => (
  <ol className="flow">
    {STEPS.map(([t, d]) => (
      <li key={t}>
        <strong>{t}</strong>
        <span>{d}</span>
      </li>
    ))}
  </ol>
);

export default function Overview() {
  const state = useFetch(api.overview);
  return (
    <>
      <PageHead title="News Topic Classification">
        A machine learning system that reads a news headline or article and predicts its topic, trained on a labelled dataset
        with TF-IDF features and a Logistic Regression classifier.
      </PageHead>
      <Async state={state} label="Loading project statistics">
        {(d) => (
          <>
            <div className="grid metrics">
              <Metric label="Training samples" value={d.train_samples} hint={`of ${d.total_samples} total`} />
              <Metric label="Testing samples" value={d.test_samples} hint="held out from training" />
              <Metric label="News categories" value={d.num_categories} hint={d.categories.map((c) => c.name).join(", ")} />
              <Metric label="Model" value={d.model.name} hint={`Features: ${d.model.features}`} />
              <Metric
                label="Model status"
                value={
                  <span className="status">
                    <i /> {d.model.status}
                  </span>
                }
                hint={`${d.model.vocabulary_size.toLocaleString()} TF-IDF terms`}
              />
            </div>
            <div className="grid two">
              <Card title="Category distribution" note={`${d.total_samples} samples`}>
                <div className="chart">
                  <ResponsiveContainer>
                    <PieChart>
                      <Pie data={d.categories} dataKey="total" nameKey="name" innerRadius={62} outerRadius={100} paddingAngle={2} stroke="none">
                        {d.categories.map((c, i) => (
                          <Cell key={c.name} fill={COLORS[i % COLORS.length]} />
                        ))}
                      </Pie>
                      <Tooltip />
                      <Legend iconType="circle" />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
              </Card>
              <Card title="Train and test split per category" note="stratified">
                <div className="chart">
                  <ResponsiveContainer>
                    <BarChart data={d.categories} margin={{ left: -16 }}>
                      <CartesianGrid vertical={false} stroke="#E6ECF5" />
                      <XAxis dataKey="name" tickLine={false} axisLine={false} fontSize={12} />
                      <YAxis tickLine={false} axisLine={false} fontSize={12} />
                      <Tooltip cursor={{ fill: "#F1F5FB" }} />
                      <Legend iconType="circle" />
                      <Bar dataKey="train" name="Training" stackId="a" fill="#2F6FEB" />
                      <Bar dataKey="test" name="Testing" stackId="a" fill="#9CC0F7" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </Card>
            </div>
            <Card title="Model workflow">
              <Workflow />
            </Card>
          </>
        )}
      </Async>
    </>
  );
}
