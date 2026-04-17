"""Append v6.0 CSS additions to style.css"""
import pathlib

NEW_CSS = """
/* ===== v6.0 ADDITIONS ===== */

/* Sidebar */
.sidebar {
  width: 220px; height: 100vh; position: fixed; top: 0; left: 0;
  background: var(--surface); border-right: 1px solid var(--border);
  display: flex; flex-direction: column; z-index: 100;
  transition: width 0.3s; overflow: hidden;
}
.sidebar.collapsed { width: 0; }
.sidebar-logo {
  display: flex; align-items: center; gap: 10px;
  padding: 20px 16px; font-weight: 700; color: var(--accent); font-size: 1.05rem;
}
.sidebar-nav { list-style: none; padding: 0; margin: 0; flex: 1; }
.sidebar-nav li a {
  display: block; padding: 12px 20px; color: var(--muted);
  text-decoration: none; transition: all 0.2s; font-size: 0.88rem;
}
.sidebar-nav li a:hover,
.sidebar-nav li a.active {
  color: var(--accent); background: rgba(79,195,247,0.08);
  border-left: 3px solid var(--accent);
}
.sidebar-footer { padding: 16px; }
.theme-toggle-btn {
  width: 100%; padding: 8px; background: var(--surface-2);
  border: 1px solid var(--border); color: var(--text);
  border-radius: var(--radius); cursor: pointer; font-size: 0.82rem;
  transition: background 0.2s;
}
.theme-toggle-btn:hover { background: var(--border); }
.page-wrap { margin-left: 220px; transition: margin-left 0.3s; }
.page-wrap.sidebar-collapsed { margin-left: 0; }
.hamburger {
  background: none; border: none; color: var(--text);
  font-size: 1.3rem; cursor: pointer; padding: 4px 8px;
}

/* Light Theme */
body.light {
  --bg: #f0f4f8; --surface: #ffffff; --surface-2: #e8edf4;
  --border: #d0d7e3; --text: #1a202c; --muted: #64748b;
}

/* Glassmorphism Cards */
.card {
  background: rgba(21,24,33,0.75);
  backdrop-filter: blur(12px);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 18px 20px;
}
body.light .card { background: rgba(255,255,255,0.85); }
.stat-card { transition: transform 0.2s, box-shadow 0.2s; }
.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 40px rgba(79,195,247,0.15);
}

/* Skeleton Loading */
@keyframes shimmer {
  0%   { background-position: -200% 0; }
  100% { background-position:  200% 0; }
}
.skeleton {
  background: linear-gradient(90deg,
    var(--surface-2) 25%, var(--border) 50%, var(--surface-2) 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
  border-radius: 4px;
}
.skel-val { display: inline-block; width: 60px; height: 1em; }

/* Collapsible Sections */
.section-header {
  display: flex; justify-content: space-between; align-items: center;
  cursor: pointer; padding: 12px 0;
  border-bottom: 1px solid var(--border); margin-bottom: 12px;
  user-select: none;
}
.collapse-icon { color: var(--muted); font-size: 0.8rem; }
.collapsible-body { max-height: 0; overflow: hidden; transition: max-height 0.4s ease; }
.collapsible-body.open { max-height: 9999px; }

/* Event Log */
.event-log-list { list-style: none; padding: 0; margin: 0; max-height: 300px; overflow-y: auto; }
.event-item {
  display: flex; gap: 8px; align-items: flex-start;
  padding: 6px 4px; border-bottom: 1px solid var(--border); font-size: 0.78rem;
}
.ev-time  { color: var(--muted); min-width: 60px; font-family: monospace; }
.ev-type  { font-weight: 700; min-width: 110px; }
.ev-desc  { color: var(--text); flex: 1; }
.event-accent .ev-type  { color: var(--accent); }
.event-red    .ev-type  { color: var(--red); }
.event-green  .ev-type  { color: var(--green); }
.event-yellow .ev-type  { color: var(--yellow); }
.event-orange .ev-type  { color: var(--orange); }
.event-purple .ev-type  { color: #ab47bc; }
.event-blue   .ev-type  { color: #42a5f5; }
.event-teal   .ev-type  { color: #26c6da; }
.event-log-empty { color: var(--muted); font-size: 0.82rem; padding: 10px; text-align: center; }
.event-count-badge {
  background: var(--accent); color: #000; border-radius: 10px;
  font-size: 0.7rem; padding: 1px 7px; margin-left: 8px; vertical-align: middle;
}

/* Region Health */
.region-health-grid { display: flex; gap: 12px; flex-wrap: wrap; margin-bottom: 16px; }
.rh-item {
  display: flex; justify-content: space-between; align-items: center;
  padding: 10px 16px; border-radius: 8px; border: 1px solid var(--border);
  flex: 1; min-width: 140px;
}
.rh-name  { font-size: 0.85rem; color: var(--text); }
.rh-badge { font-size: 0.7rem; font-weight: 700; padding: 2px 8px; border-radius: 10px; }
.rh-online   { border-color: var(--green); }
.rh-online   .rh-badge { background: rgba(67,160,71,0.2);  color: var(--green); }
.rh-offline  { border-color: var(--red); }
.rh-offline  .rh-badge { background: rgba(229,57,53,0.2);  color: var(--red); }
.rh-degraded { border-color: var(--yellow); }
.rh-degraded .rh-badge { background: rgba(255,213,79,0.2); color: var(--yellow); }
.region-fail-controls {
  display: flex; gap: 10px; align-items: center; flex-wrap: wrap; margin-top: 12px;
}
.region-select {
  background: var(--surface-2); border: 1px solid var(--border);
  color: var(--text); padding: 6px 12px; border-radius: 8px;
}
.fail-btn {
  padding: 7px 16px; background: rgba(229,57,53,0.15);
  border: 1px solid var(--red); color: var(--red);
  border-radius: 8px; cursor: pointer; font-size: 0.82rem;
}
.fail-btn:hover    { background: rgba(229,57,53,0.3); }
.recover-btn {
  padding: 7px 16px; background: rgba(67,160,71,0.15);
  border: 1px solid var(--green); color: var(--green);
  border-radius: 8px; cursor: pointer; font-size: 0.82rem;
}
.recover-btn:hover { background: rgba(67,160,71,0.3); }

/* Carbon Footprint */
.carbon-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 12px; }
.carbon-item  { display: flex; flex-direction: column; gap: 3px; }
.carbon-label { font-size: 0.75rem; color: var(--muted); }
.carbon-val   { font-size: 1.1rem; font-weight: 700; }
.carbon-bar-wrap { height: 8px; background: var(--surface-2); border-radius: 4px; overflow: hidden; margin-bottom: 8px; }
.green-bar { height: 100%; border-radius: 4px; transition: width 0.6s; }

/* DevOps Monitoring */
.devops-grid  { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 12px; }
.devops-item  { display: flex; flex-direction: column; gap: 3px; }
.devops-label { font-size: 0.75rem; color: var(--muted); }
.devops-val   { font-size: 1.15rem; font-weight: 700; color: var(--text); }
.devops-bar-wrap { height: 8px; background: var(--surface-2); border-radius: 4px; overflow: hidden; }
.devops-bar      { height: 100%; border-radius: 4px; transition: width 0.6s; }

/* Baseline Comparison Table */
.baseline-table { display: flex; flex-direction: column; gap: 0; }
.baseline-row {
  display: grid; grid-template-columns: 2fr 1fr 1fr;
  padding: 8px 6px; border-bottom: 1px solid var(--border);
  font-size: 0.82rem; gap: 8px;
}
.baseline-header  { font-weight: 700; color: var(--muted); font-size: 0.75rem; text-transform: uppercase; }
.baseline-savings { background: rgba(79,195,247,0.06); font-weight: 700; }

/* Small chart constraint */
.chart-small { max-height: 280px; }

/* Model Badge */
.model-badge {
  font-size: 0.68rem; padding: 2px 6px;
  border-radius: 6px; font-weight: 600;
}
.model-ML        { background: rgba(79,195,247,0.2);  color: var(--accent); }
.model-threshold { background: rgba(255,213,79,0.15); color: var(--yellow); }

/* Header left/right layout */
.header-left { display: flex; align-items: center; gap: 12px; }
.header-right { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }

/* Threshold badge */
.threshold-badge { display: flex; flex-direction: column; align-items: center; }
.threshold-label { font-size: 0.65rem; color: var(--muted); }
.threshold-value { font-size: 0.9rem; font-weight: 700; color: var(--accent); }

/* Pulse dot */
.pulse-dot {
  width: 10px; height: 10px; border-radius: 50%;
  background: var(--green); flex-shrink: 0;
  animation: pulse 1.8s infinite;
}
@keyframes pulse {
  0%, 100% { box-shadow: 0 0 0 0 rgba(67,160,71,0.7); }
  50%       { box-shadow: 0 0 0 6px rgba(67,160,71,0); }
}
"""

dest = pathlib.Path(r'C:\Users\Ankith\OneDrive\Desktop\iot-cloud-storage\backend\static\style.css')
existing = dest.read_text(encoding='utf-8')
if '/* ===== v6.0 ADDITIONS =====' in existing:
    print("v6.0 CSS already present, skipping append.")
else:
    dest.write_text(existing.rstrip() + '\n' + NEW_CSS, encoding='utf-8')
    total = dest.read_text(encoding='utf-8').count('\n')
    print(f"CSS updated: {dest}, total lines={total}")
