import { useMemo, useState } from "react";
import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api } from "../api.js";
import { Async, Card, COLORS, Metric, PageHead, useFetch } from "../components/ui.jsx";

const PAGE = 15;

function Explorer({ d }) {
  const [q, setQ] = useState("");
  const [cat, setCat] = useState("All");
  const [page, setPage] = useState(0);
  const names = d.categories.map((c) => c.name);

  const rows = useMemo(() => {
    const needle = q.trim().toLowerCase();
    return d.rows.filter((r) => (cat === "All" || r.category === cat) && (!needle || r.text.toLowerCase().includes(needle)));
  }, [d.rows, q, cat]);

  const pages = Math.max(1, Math.ceil(rows.length / PAGE));
  const safe = Math.min(page, pages - 1);
  const slice = rows.slice(safe * PAGE, safe * PAGE + PAGE);
  const pick = (name) => {
    setCat(name);
    setPage(0);
  };

  return (
    <>
      <div className="grid metrics">
        <Metric label="Total records" value={d.total} />
        {d.categories.map((c) => (
          <Metric key={c.name} label={c.name} value={c.count} hint="samples" />
        ))}
      </div>
      <Card title="Category distribution" note="click a bar to filter the table">
        <div className="chart">
          <ResponsiveContainer>
            <BarChart data={d.categories} margin={{ left: -16 }}>
              <CartesianGrid vertical={false} stroke="#E6ECF5" />
              <XAxis dataKey="name" tickLine={false} axisLine={false} fontSize={12} />
              <YAxis tickLine={false} axisLine={false} fontSize={12} />
              <Tooltip cursor={{ fill: "#F1F5FB" }} />
              <Bar dataKey="count" name="Samples" radius={[4, 4, 0, 0]} cursor="pointer" onClick={(e) => pick(cat === e.name ? "All" : e.name)}>
                {d.categories.map((c, i) => (
                  <Cell key={c.name} fill={COLORS[i % COLORS.length]} fillOpacity={cat === "All" || cat === c.name ? 1 : 0.3} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </Card>
      <Card title="Dataset table" note={`${rows.length} of ${d.total} records`}>
        <div className="toolbar">
          <input type="search" aria-label="Search headlines" placeholder="Search headlines…" value={q} onChange={(e) => { setQ(e.target.value); setPage(0); }} />
          <select aria-label="Filter by category" value={cat} onChange={(e) => pick(e.target.value)}>
            <option>All</option>
            {names.map((n) => (
              <option key={n}>{n}</option>
            ))}
          </select>
          {(q || cat !== "All") && (
            <button className="btn btn-ghost" onClick={() => { setQ(""); pick("All"); }}>
              Clear filters
            </button>
          )}
        </div>
        {rows.length === 0 ? (
          <p className="muted">No records match these filters.</p>
        ) : (
          <div className="table-scroll">
            <table>
              <thead>
                <tr>
                  <th className="num">#</th>
                  <th>News headline</th>
                  <th>Category</th>
                </tr>
              </thead>
              <tbody>
                {slice.map((r) => (
                  <tr key={r.id}>
                    <td className="num">{r.id}</td>
                    <td>{r.text}</td>
                    <td>
                      <span className="tag" style={{ "--c": COLORS[names.indexOf(r.category) % COLORS.length] }}>{r.category}</span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
        <div className="row between pager">
          <span className="muted">Page {safe + 1} of {pages}</span>
          <div className="row">
            <button className="btn btn-ghost" disabled={safe === 0} onClick={() => setPage(safe - 1)}>Previous</button>
            <button className="btn btn-ghost" disabled={safe >= pages - 1} onClick={() => setPage(safe + 1)}>Next</button>
          </div>
        </div>
      </Card>
    </>
  );
}

export default function Dataset() {
  const state = useFetch(api.dataset);
  return (
    <>
      <PageHead title="Dataset explorer">Browse the labelled headlines used to train and test the model.</PageHead>
      <Async state={state} label="Loading dataset">{(d) => <Explorer d={d} />}</Async>
    </>
  );
}
