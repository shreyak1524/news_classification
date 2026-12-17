import { useState } from "react";
import { NavLink, Navigate, Route, Routes, useLocation } from "react-router-dom";
import Overview from "./pages/Overview.jsx";
import Classify from "./pages/Classify.jsx";
import Live from "./pages/Live.jsx";
import Performance from "./pages/Performance.jsx";
import Dataset from "./pages/Dataset.jsx";
import About from "./pages/About.jsx";

const NAV = [
  { to: "/", label: "Overview", end: true, d: "M3 12l9-8 9 8M5 10v10h5v-6h4v6h5V10" },
  { to: "/classify", label: "Classify news", d: "M4 6h16M4 12h10M4 18h7" },
  { to: "/live", label: "Live news", d: "M5 12a7 7 0 0114 0M8.5 12a3.5 3.5 0 017 0M12 12v.01" },
  { to: "/performance", label: "Model performance", d: "M4 20V10M10 20V4M16 20v-7M22 20H2" },
  { to: "/dataset", label: "Dataset explorer", d: "M4 6c0-1.7 3.6-3 8-3s8 1.3 8 3-3.6 3-8 3-8-1.3-8-3zM4 6v12c0 1.7 3.6 3 8 3s8-1.3 8-3V6M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3" },
  { to: "/about", label: "About project", d: "M12 8v.01M12 11v5M3 12a9 9 0 1018 0 9 9 0 00-18 0" },
];

const Icon = ({ d }) => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d={d} />
  </svg>
);

export default function App() {
  const [open, setOpen] = useState(false);
  const { pathname } = useLocation();
  const title = NAV.find((n) => (n.end ? pathname === n.to : pathname.startsWith(n.to)))?.label ?? "";

  return (
    <div className="shell">
      <aside className={`sidebar ${open ? "open" : ""}`}>
        <div className="brand">
          <span className="brand-mark">N</span>
          <div>
            <strong>News Topic</strong>
            <span>Classification</span>
          </div>
        </div>
        <nav aria-label="Main">
          {NAV.map((n) => (
            <NavLink key={n.to} to={n.to} end={n.end} onClick={() => setOpen(false)} className="nav-link">
              <Icon d={n.d} />
              {n.label}
            </NavLink>
          ))}
        </nav>
        <p className="side-foot">TF-IDF + Logistic Regression</p>
      </aside>
      {open && <button className="scrim" aria-label="Close menu" onClick={() => setOpen(false)} />}
      <div className="main">
        <header className="topbar">
          <button className="menu-btn" aria-label="Open menu" onClick={() => setOpen(true)}>
            <Icon d="M4 7h16M4 12h16M4 17h16" />
          </button>
          <span className="crumb">{title}</span>
        </header>
        <main className="content">
          <Routes>
            <Route path="/" element={<Overview />} />
            <Route path="/classify" element={<Classify />} />
            <Route path="/live" element={<Live />} />
            <Route path="/performance" element={<Performance />} />
            <Route path="/dataset" element={<Dataset />} />
            <Route path="/about" element={<About />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </main>
      </div>
    </div>
  );
}
