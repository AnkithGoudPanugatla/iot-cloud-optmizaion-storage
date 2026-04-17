"""Write premium v7.0 style.css"""
import pathlib

CSS = r"""/* ── Reset & Base ──────────────────────────────────────────────────────── */
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
  /* Backgrounds */
  --bg:          #080c14;
  --bg-2:        #0d1220;
  --surface:     #111827;
  --surface-2:   #1a2235;
  --surface-3:   #1e2940;
  --border:      #1f2d45;
  --border-2:    #263550;

  /* Text */
  --text:        #d4ddf0;
  --text-2:      #a0aec0;
  --muted:       #637089;

  /* Accent palette */
  --accent:      #38bdf8;
  --accent-2:    #0ea5e9;
  --accent-glow: rgba(56,189,248,0.18);

  /* Status */
  --green:       #34d399;
  --green-dim:   rgba(52,211,153,0.12);
  --green-line:  rgba(52,211,153,0.3);
  --yellow:      #fbbf24;
  --yellow-dim:  rgba(251,191,36,0.1);
  --yellow-line: rgba(251,191,36,0.3);
  --orange:      #fb923c;
  --orange-dim:  rgba(251,146,60,0.12);
  --orange-line: rgba(251,146,60,0.3);
  --red:         #f87171;
  --red-dim:     rgba(248,113,113,0.12);
  --red-line:    rgba(248,113,113,0.3);
  --purple:      #c084fc;

  /* Gradients */
  --card-bg:     linear-gradient(135deg, rgba(26,34,53,0.9) 0%, rgba(17,24,39,0.95) 100%);
  --header-bg:   linear-gradient(90deg, rgba(11,17,32,0.98) 0%, rgba(17,24,39,0.98) 100%);
  --sidebar-bg:  linear-gradient(180deg, #0d1220 0%, #111827 100%);

  --radius:      14px;
  --radius-sm:   8px;
  --radius-lg:   18px;
  --shadow:      0 4px 24px rgba(0,0,0,0.4);
  --shadow-lg:   0 8px 40px rgba(0,0,0,0.5);
  --glow-accent: 0 0 24px rgba(56,189,248,0.15);
  --glow-green:  0 0 20px rgba(52,211,153,0.15);
}

/* Light theme */
body.light {
  --bg: #f1f5fb;
  --bg-2: #e8eef8;
  --surface: #ffffff;
  --surface-2: #f0f4fb;
  --surface-3: #e5ecf6;
  --border: #d0daea;
  --border-2: #c0cfe6;
  --text: #1a2540;
  --text-2: #4a5880;
  --muted: #7a8fad;
  --card-bg: linear-gradient(135deg, #ffffff 0%, #f8fbff 100%);
  --header-bg: linear-gradient(90deg, rgba(241,245,251,0.98) 0%, rgba(255,255,255,0.98) 100%);
  --sidebar-bg: linear-gradient(180deg, #f0f4fb 0%, #ffffff 100%);
  --accent-glow: rgba(14,165,233,0.1);
  --shadow: 0 4px 24px rgba(0,0,0,0.08);
  --shadow-lg: 0 8px 40px rgba(0,0,0,0.12);
}

html { scroll-behavior: smooth; }

body {
  font-family: 'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif;
  background: var(--bg);
  background-image:
    radial-gradient(ellipse 80% 50% at 50% -20%, rgba(56,189,248,0.06) 0%, transparent 60%),
    radial-gradient(ellipse 60% 40% at 80% 80%, rgba(52,211,153,0.04) 0%, transparent 50%);
  background-attachment: fixed;
  color: var(--text);
  min-height: 100vh;
  line-height: 1.6;
  /* Page fade-in */
  animation: pageFadeIn 0.5s ease both;
}
@keyframes pageFadeIn {
  from { opacity: 0; transform: translateY(6px); }
  to   { opacity: 1; transform: translateY(0); }
}

/* ── Scrollbar ──────────────────────────────────────────────────────────── */
::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: var(--bg-2); }
::-webkit-scrollbar-thumb { background: var(--border-2); border-radius: 4px; }
::-webkit-scrollbar-thumb:hover { background: var(--muted); }

/* ── Anomaly Banner ─────────────────────────────────────────────────────── */
.anomaly-banner {
  position: sticky; top: 0; z-index: 300;
  background: linear-gradient(90deg, #7f1d1d 0%, #991b1b 40%, #dc2626 100%);
  color: #fff; text-align: center; font-weight: 600;
  font-size: 0.84rem; padding: 10px 20px;
  letter-spacing: 0.03em;
  display: flex; align-items: center; justify-content: center; gap: 16px;
  box-shadow: 0 2px 16px rgba(220,38,38,0.35);
  animation: bannerSlide 0.35s cubic-bezier(0.34,1.56,0.64,1) both;
}
.anomaly-banner.hidden { display: none; }
.anomaly-dismiss {
  background: rgba(255,255,255,0.15); border: 1px solid rgba(255,255,255,0.3);
  color: #fff; border-radius: 6px; padding: 2px 10px;
  font-size: 0.75rem; cursor: pointer; transition: background 0.15s;
}
.anomaly-dismiss:hover { background: rgba(255,255,255,0.25); }
.anomaly-detail {
  background: rgba(255,255,255,0.15); border: 1px solid rgba(255,255,255,0.3);
  color: #fff; border-radius: 6px; padding: 2px 10px;
  font-size: 0.75rem; cursor: pointer; text-decoration: none; transition: background 0.15s;
}
.anomaly-detail:hover { background: rgba(255,255,255,0.25); }
@keyframes bannerSlide {
  from { opacity: 0; transform: translateY(-100%); }
  to   { opacity: 1; transform: translateY(0); }
}

/* ── Sidebar ────────────────────────────────────────────────────────────── */
.sidebar {
  width: 230px; height: 100vh; position: fixed; top: 0; left: 0;
  background: var(--sidebar-bg);
  border-right: 1px solid var(--border);
  display: flex; flex-direction: column;
  z-index: 200;
  transition: width 0.32s cubic-bezier(0.4,0,0.2,1);
  overflow: hidden;
  box-shadow: 2px 0 20px rgba(0,0,0,0.25);
}
.sidebar.collapsed { width: 0; }

.sidebar-logo {
  display: flex; align-items: center; gap: 11px;
  padding: 22px 20px 18px;
  font-weight: 800; color: var(--accent); font-size: 1rem;
  letter-spacing: 0.01em;
  border-bottom: 1px solid var(--border);
  white-space: nowrap;
}
.sidebar-logo-text { line-height: 1.2; }
.sidebar-logo-sub { display: block; font-size: 0.62rem; font-weight: 400; color: var(--muted); letter-spacing: 0.06em; }

.sidebar-nav { list-style: none; padding: 10px 0; margin: 0; flex: 1; overflow: hidden; }
.sidebar-nav li { position: relative; }
.sidebar-nav li a {
  display: flex; align-items: center; gap: 11px;
  padding: 11px 20px; color: var(--text-2);
  text-decoration: none; font-size: 0.84rem; font-weight: 500;
  white-space: nowrap; border-radius: 0;
  transition: color 0.2s, background 0.2s;
  position: relative;
}
.sidebar-nav li a .nav-icon { font-size: 1rem; flex-shrink: 0; transition: transform 0.25s; }
.sidebar-nav li a:hover .nav-icon { transform: scale(1.18); }
.sidebar-nav li a:hover {
  color: var(--accent);
  background: var(--accent-glow);
}
.sidebar-nav li a.active {
  color: var(--accent); font-weight: 600;
  background: var(--accent-glow);
}
/* Active indicator bar */
.sidebar-nav li a.active::before {
  content: '';
  position: absolute; left: 0; top: 0; bottom: 0;
  width: 3px; background: var(--accent);
  border-radius: 0 3px 3px 0;
  box-shadow: 0 0 8px var(--accent);
}

.sidebar-section-label {
  font-size: 0.58rem; font-weight: 700; text-transform: uppercase;
  letter-spacing: 0.12em; color: var(--muted); padding: 14px 20px 4px;
  white-space: nowrap;
}

.sidebar-footer {
  padding: 14px 16px 20px;
  border-top: 1px solid var(--border);
}
.theme-toggle-btn {
  width: 100%; padding: 9px 12px;
  background: var(--surface-2);
  border: 1px solid var(--border);
  color: var(--text-2); border-radius: var(--radius-sm);
  cursor: pointer; font-size: 0.81rem; font-weight: 500;
  display: flex; align-items: center; justify-content: center; gap: 7px;
  transition: background 0.2s, color 0.2s, transform 0.15s;
  white-space: nowrap;
}
.theme-toggle-btn:hover { background: var(--surface-3); color: var(--accent); transform: scale(1.02); }

/* ── Page Wrap ──────────────────────────────────────────────────────────── */
.page-wrap {
  margin-left: 230px;
  transition: margin-left 0.32s cubic-bezier(0.4,0,0.2,1);
  min-height: 100vh;
}
.page-wrap.sidebar-collapsed { margin-left: 0; }

/* ── Header ─────────────────────────────────────────────────────────────── */
header {
  position: sticky; top: 0; z-index: 100;
  background: var(--header-bg);
  backdrop-filter: blur(16px);
  border-bottom: 1px solid var(--border);
  padding: 12px 32px;
  display: flex; align-items: center; justify-content: space-between;
  gap: 12px; flex-wrap: wrap;
  box-shadow: var(--shadow);
}
.header-left  { display: flex; align-items: center; gap: 14px; }
.header-right { display: flex; align-items: center; gap: 9px; flex-wrap: wrap; }

.hamburger {
  background: none; border: 1px solid var(--border);
  color: var(--text-2); font-size: 1.1rem;
  cursor: pointer; padding: 6px 9px; border-radius: var(--radius-sm);
  transition: background 0.2s, color 0.2s, transform 0.15s;
  line-height: 1;
}
.hamburger:hover { background: var(--surface-2); color: var(--accent); transform: scale(1.05); }

header h1 { font-size: 1rem; font-weight: 700; color: var(--text); letter-spacing: -0.01em; }
header p  { font-size: 0.68rem; color: var(--muted); margin-top: 1px; }

.pulse-dot {
  flex-shrink: 0; width: 9px; height: 9px;
  background: var(--green); border-radius: 50%;
  animation: pulseGlow 2.4s ease-in-out infinite;
}
@keyframes pulseGlow {
  0%, 100% { box-shadow: 0 0 0 0 rgba(52,211,153,0.7); }
  50%       { box-shadow: 0 0 0 6px rgba(52,211,153,0); }
}

.threshold-badge {
  display: flex; flex-direction: column; align-items: center;
  background: var(--accent-glow);
  border: 1px solid rgba(56,189,248,0.22);
  border-radius: 20px; padding: 4px 14px; line-height: 1.3;
}
.threshold-label { font-size: 0.56rem; text-transform: uppercase; letter-spacing: 0.1em; color: var(--muted); }
.threshold-value { font-size: 0.82rem; font-weight: 700; color: var(--accent); }

.health-badge {
  font-size: 0.7rem; font-weight: 600; padding: 4px 13px;
  border-radius: 20px; border: 1px solid var(--border);
  background: var(--surface-2); color: var(--muted);
  transition: all 0.35s;
}
.health-green  { background: var(--green-dim);  color: var(--green);  border-color: var(--green-line);  }
.health-yellow { background: var(--yellow-dim); color: var(--yellow); border-color: var(--yellow-line); }
.health-red    { background: var(--red-dim);    color: var(--red);    border-color: var(--red-line);    }

.live-badge {
  font-size: 0.68rem; font-weight: 700; color: var(--green);
  background: var(--green-dim); border: 1px solid var(--green-line);
  border-radius: 20px; padding: 4px 12px; letter-spacing: 0.07em;
  animation: livePulse 2s ease-in-out infinite;
}
@keyframes livePulse {
  0%, 100% { opacity: 1; }
  50%       { opacity: 0.72; }
}

.socket-badge {
  font-size: 0.68rem; font-weight: 600; padding: 4px 11px;
  border-radius: 20px; border: 1px solid; letter-spacing: 0.04em;
  transition: all 0.3s;
}
.socket-connected    { background: var(--green-dim);  color: var(--green); border-color: var(--green-line);  }
.socket-disconnected { background: var(--red-dim);    color: var(--red);   border-color: var(--red-line);    }

.sim-btn, .report-btn {
  font-size: 0.7rem; font-weight: 600; padding: 6px 14px;
  border-radius: 20px; border: 1px solid; cursor: pointer;
  transition: all 0.18s; letter-spacing: 0.03em;
  position: relative; overflow: hidden;
}
/* Ripple effect */
.sim-btn::after, .report-btn::after {
  content: ''; position: absolute; inset: 0;
  background: rgba(255,255,255,0);
  transition: background 0.15s;
}
.sim-btn:active::after, .report-btn:active::after { background: rgba(255,255,255,0.08); }
.sim-btn:active, .report-btn:active { transform: scale(0.95); }
.sim-running { background: var(--red-dim);             color: var(--red);    border-color: var(--red-line);    }
.sim-stopped { background: var(--green-dim);            color: var(--green);  border-color: var(--green-line);  }
.report-btn  { background: var(--accent-glow); color: var(--accent); border-color: rgba(56,189,248,0.28); }
.sim-running:hover { background: rgba(248,113,113,0.22); }
.sim-stopped:hover { background: rgba(52,211,153,0.22); }
.report-btn:hover  { background: rgba(56,189,248,0.25); }

/* ── Main Layout ────────────────────────────────────────────────────────── */
main {
  max-width: 1440px; margin: 0 auto;
  padding: 28px 32px 60px;
  display: flex; flex-direction: column; gap: 28px;
}

/* ── Executive Summary Bar ──────────────────────────────────────────────── */
.exec-summary {
  display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px;
}
.exec-card {
  display: flex; flex-direction: column; gap: 5px;
  padding: 16px 20px; border-radius: var(--radius);
  background: var(--card-bg);
  border: 1px solid var(--border);
  backdrop-filter: blur(12px);
  transition: transform 0.22s, box-shadow 0.22s;
  position: relative; overflow: hidden;
}
.exec-card::before {
  content: ''; position: absolute; inset: 0;
  background: linear-gradient(135deg, var(--accent-glow) 0%, transparent 70%);
  opacity: 0; transition: opacity 0.25s;
}
.exec-card:hover::before { opacity: 1; }
.exec-card:hover { transform: translateY(-3px); box-shadow: var(--glow-accent); }
.exec-label { font-size: 0.6rem; text-transform: uppercase; letter-spacing: 0.1em; color: var(--muted); font-weight: 600; }
.exec-value { font-size: 1.3rem; font-weight: 800; line-height: 1.1; }
.exec-sub   { font-size: 0.68rem; color: var(--muted); }
.exec-card.status  .exec-value { color: var(--green); }
.exec-card.optscore .exec-value { color: var(--accent); }
.exec-card.risk     .exec-value { color: var(--yellow); }
.exec-card.carbon   .exec-value { color: var(--green); }

/* ── Generic Card ───────────────────────────────────────────────────────── */
.card {
  background: var(--card-bg);
  backdrop-filter: blur(14px);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 22px 24px;
  transition: box-shadow 0.25s;
  position: relative; overflow: hidden;
}
.card h2 {
  font-size: 0.85rem; font-weight: 700; color: var(--text);
  margin-bottom: 16px; display: flex; align-items: center; gap: 9px;
  letter-spacing: 0.01em;
}
.card h2 .h2-sub {
  margin-left: auto; font-size: 0.66rem; font-weight: 400; color: var(--muted);
}

/* Critical KPI glow borders */
.card.card-glow-blue  { border-color: rgba(56,189,248,0.28);  box-shadow: inset 0 1px 0 rgba(56,189,248,0.12); }
.card.card-glow-green { border-color: rgba(52,211,153,0.28);  box-shadow: inset 0 1px 0 rgba(52,211,153,0.12); }
.card.card-glow-amber { border-color: rgba(251,191,36,0.28);  box-shadow: inset 0 1px 0 rgba(251,191,36,0.1); }
.card.card-glow-red   { border-color: rgba(248,113,113,0.28); box-shadow: inset 0 1px 0 rgba(248,113,113,0.1); }

/* ── Section Divider ────────────────────────────────────────────────────── */
.section-divider {
  height: 1px;
  background: linear-gradient(90deg, transparent 0%, var(--border-2) 20%, var(--border-2) 80%, transparent 100%);
  margin: 4px 0;
}

/* ── Stat Cards ─────────────────────────────────────────────────────────── */
.stats-grid {
  display: grid; grid-template-columns: repeat(5, 1fr); gap: 14px;
}
.stat-card {
  text-align: center; padding: 24px 16px;
  position: relative; overflow: hidden;
}
/* Gradient top accent */
.stat-card::after {
  content: ''; position: absolute; top: 0; left: 20%; right: 20%; height: 2px;
  border-radius: 0 0 4px 4px; opacity: 0.7;
}
.stat-card:nth-child(1)::after { background: var(--accent); }
.stat-card:nth-child(2)::after { background: var(--green); }
.stat-card:nth-child(3)::after { background: var(--red); }
.stat-card:nth-child(4)::after { background: var(--accent); }
.stat-card:nth-child(5)::after { background: var(--yellow); }

.stat-card { transition: transform 0.22s cubic-bezier(0.34,1.56,0.64,1), box-shadow 0.22s; }
.stat-card:hover { transform: translateY(-5px); box-shadow: var(--glow-accent), var(--shadow); }

.stat-label {
  font-size: 0.61rem; color: var(--muted); text-transform: uppercase;
  letter-spacing: 0.11em; margin-bottom: 10px; font-weight: 600;
}
.stat-value { font-size: 2rem; font-weight: 800; line-height: 1; letter-spacing: -0.03em; }
.stat-value.accent { color: var(--accent); }
.stat-value.green  { color: var(--green); }
.stat-value.red    { color: var(--red); }
.stat-value.yellow { color: var(--yellow); }

/* Animated number counting */
.stat-value { transition: color 0.3s; }

/* ── Performance Strip ──────────────────────────────────────────────────── */
.perf-section {
  display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px;
}
.perf-card {
  display: flex; align-items: center; gap: 16px;
  padding: 18px 22px;
}
.perf-icon-wrap {
  width: 44px; height: 44px; border-radius: 12px; flex-shrink: 0;
  display: flex; align-items: center; justify-content: center;
  font-size: 1.3rem;
}
.perf-card:nth-child(1) .perf-icon-wrap { background: var(--accent-glow); }
.perf-card:nth-child(2) .perf-icon-wrap { background: var(--green-dim); }
.perf-card:nth-child(3) .perf-icon-wrap { background: var(--red-dim); }
.perf-text { display: flex; flex-direction: column; gap: 2px; }
.perf-label { font-size: 0.62rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.09em; font-weight: 600; }
.perf-value { font-size: 1.45rem; font-weight: 800; line-height: 1.1; }
.perf-value.accent { color: var(--accent); }
.perf-value.green  { color: var(--green); }
.perf-value.red    { color: var(--red); }

/* ── Two-Column Layout ──────────────────────────────────────────────────── */
.two-col-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }

/* ── Intel Grid ─────────────────────────────────────────────────────────── */
.intel-grid {
  display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px;
}
.intel-card { display: flex; flex-direction: column; gap: 12px; }

.pred-size { font-size: 2rem; font-weight: 800; color: var(--accent); text-align: center; letter-spacing: -0.03em; }
.pred-badge {
  text-align: center; font-size: 0.82rem; font-weight: 700;
  padding: 6px 20px; border-radius: 20px; display: inline-block; margin: 0 auto;
}
.badge-low  { background: var(--green-dim); color: var(--green); border: 1px solid var(--green-line); }
.badge-high { background: var(--red-dim);   color: var(--red);   border: 1px solid var(--red-line);   }
.intel-note { font-size: 0.67rem; color: var(--muted); text-align: center; }

/* Gauge */
.gauge-wrap {
  position: relative; display: flex;
  justify-content: center; align-items: center;
}
.gauge-center {
  position: absolute; text-align: center; pointer-events: none;
  top: 50%; left: 50%; transform: translate(-50%,-50%);
}
#gaugeValue { display: block; font-size: 1.45rem; font-weight: 800; color: var(--text); line-height: 1.1; }
#gaugeStatus { display: block; font-size: 0.62rem; color: var(--muted); margin-top: 3px; }

.storage-detail-row {
  display: flex; justify-content: space-around;
  padding: 10px 0 4px; border-top: 1px solid var(--border); margin-top: 4px;
}
.storage-detail-item  { display: flex; flex-direction: column; align-items: center; gap: 3px; }
.detail-label { font-size: 0.59rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.09em; }
.detail-value { font-size: 0.84rem; font-weight: 700; }
.detail-value.accent { color: var(--accent); }

.archive-row {
  display: flex; align-items: center; justify-content: center; gap: 8px;
  padding-top: 10px; border-top: 1px solid var(--border);
  font-size: 0.8rem; color: var(--muted);
}
.archive-count { font-weight: 700; color: var(--accent); }

/* Savings */
.savings-row { display: flex; align-items: center; justify-content: space-around; gap: 10px; }
.savings-item { display: flex; flex-direction: column; align-items: center; gap: 3px; }
.savings-label { font-size: 0.61rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.08em; }
.savings-val { font-size: 1.25rem; font-weight: 800; }
.savings-val.green { color: var(--green); }
.savings-val.red   { color: var(--red); }
.savings-divider { font-size: 0.68rem; font-weight: 700; color: var(--muted); }
.savings-amt { font-size: 1.4rem; font-weight: 800; color: var(--green); }
.savings-pct { font-size: 0.78rem; color: var(--green); font-weight: 600; }
.opt-score-row {
  display: flex; align-items: center; justify-content: space-between;
  padding-top: 10px; border-top: 1px solid var(--border);
}
.opt-label { font-size: 0.65rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.08em; }
.opt-score-badge {
  font-size: 0.78rem; font-weight: 700; padding: 3px 12px;
  border-radius: 10px; border: 1px solid;
}
.opt-green  { background: var(--green-dim);  color: var(--green);  border-color: var(--green-line);  }
.opt-yellow { background: var(--yellow-dim); color: var(--yellow); border-color: var(--yellow-line); }
.opt-red    { background: var(--red-dim);    color: var(--red);    border-color: var(--red-line);    }

/* ── SLA Monitoring ─────────────────────────────────────────────────────── */
.sla-grid {
  display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-bottom: 16px;
}
.sla-item  { text-align: center; }
.sla-label { font-size: 0.6rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 5px; font-weight: 600; }
.sla-val   { font-size: 1.35rem; font-weight: 800; }
.sla-val.accent { color: var(--accent); }
.sla-val.red    { color: var(--red); }
.sla-val.green  { color: var(--green); }
.sla-bar-wrap { height: 8px; background: var(--surface-2); border-radius: 6px; overflow: hidden; }
.sla-bar { height: 100%; border-radius: 6px; transition: width 0.5s cubic-bezier(0.4,0,0.2,1); }

/* ── Auto-Scaling ───────────────────────────────────────────────────────── */
.scaling-header {
  display: flex; align-items: center; justify-content: space-between; margin-bottom: 14px;
}
.scale-label { font-size: 0.61rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.09em; font-weight: 600; margin-bottom: 8px; display: block; }
.node-count-wrap { text-align: right; }
.node-count { font-size: 2rem; font-weight: 800; color: var(--accent); line-height: 1; }
.node-max   { font-size: 0.75rem; color: var(--muted); }
.node-bar   { display: flex; gap: 5px; flex-wrap: wrap; }
.node-dot {
  width: 20px; height: 20px; border-radius: 5px;
  background: var(--surface-3); border: 1px solid var(--border);
  transition: background 0.3s, box-shadow 0.3s;
}
.node-dot.active {
  background: var(--accent);
  box-shadow: 0 0 8px rgba(56,189,248,0.5);
  animation: nodePulse 2s ease-in-out infinite;
}
@keyframes nodePulse {
  0%, 100% { box-shadow: 0 0 6px rgba(56,189,248,0.4); }
  50%       { box-shadow: 0 0 12px rgba(56,189,248,0.7); }
}
.scaling-log {
  font-size: 0.77rem; max-height: 130px; overflow-y: auto;
  display: flex; flex-direction: column; gap: 5px;
}
.scale-event {
  display: flex; gap: 8px; align-items: center; padding: 5px 9px;
  background: var(--surface-2); border-radius: var(--radius-sm);
  border-left: 3px solid var(--border);
  font-size: 0.75rem;
}

/* ── Storage Tiering ────────────────────────────────────────────────────── */
.tier-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
.tier-card {
  text-align: center; padding: 18px 12px;
  border-radius: 11px; border: 1px solid;
}
.hot  { background: rgba(248,113,113,0.06); border-color: var(--red-line); }
.cold { background: rgba(56,189,248,0.06);  border-color: rgba(56,189,248,0.22); }
.tier-label { font-size: 0.72rem; font-weight: 700; margin-bottom: 8px; }
.hot  .tier-label { color: var(--red); }
.cold .tier-label { color: var(--accent); }
.tier-count { font-size: 1.1rem; font-weight: 700; color: var(--text); }
.tier-kb    { font-size: 0.8rem; color: var(--muted); margin-top: 2px; margin-bottom: 8px; }
.tier-bar-wrap { height: 6px; background: var(--surface-3); border-radius: 4px; overflow: hidden; }
.tier-bar  { height: 100%; border-radius: 4px; transition: width 0.5s ease; }

/* ── Trend Analysis ─────────────────────────────────────────────────────── */
.trend-display { display: flex; align-items: center; gap: 22px; padding: 8px 0 12px; }
.trend-arrow   { font-size: 3rem; line-height: 1; transition: color 0.35s; }
.trend-dir     { font-size: 1.4rem; font-weight: 800; color: var(--text); text-transform: capitalize; }
.trend-str     { font-size: 0.78rem; color: var(--muted); margin-top: 3px; }
.trend-slope   { font-size: 0.7rem; color: var(--muted); padding-top: 8px; border-top: 1px solid var(--border); }

/* ── Section Headers (collapsible) ─────────────────────────────────────── */
.section-header {
  display: flex; justify-content: space-between; align-items: center;
  cursor: pointer; padding: 14px 0 10px;
  border-bottom: 1px solid var(--border);
  margin-bottom: 18px; user-select: none;
}
.section-header h2 {
  font-size: 0.95rem; font-weight: 700; color: var(--text);
  display: flex; align-items: center; gap: 10px; margin: 0;
}
.collapse-icon {
  width: 26px; height: 26px; border-radius: 7px;
  background: var(--surface-2); border: 1px solid var(--border);
  display: flex; align-items: center; justify-content: center;
  font-size: 0.72rem; color: var(--muted);
  transition: background 0.2s, color 0.2s, transform 0.3s;
}
.section-header:hover .collapse-icon {
  background: var(--accent-glow); color: var(--accent); border-color: rgba(56,189,248,0.3);
}
.collapsible-body { max-height: 0; overflow: hidden; transition: max-height 0.45s cubic-bezier(0.4,0,0.2,1); }
.collapsible-body.open { max-height: 9999px; }

/* ── Chart Wrappers ─────────────────────────────────────────────────────── */
.chart-wrap { position: relative; min-height: 60px; }
.chart-no-data {
  display: flex; align-items: center; justify-content: center;
  height: 120px; color: var(--muted); font-size: 0.84rem; font-style: italic;
}
.chart-small { max-height: 280px; }
.region-stat-item {
  background: var(--surface-2); border: 1px solid var(--border);
  border-radius: 10px; padding: 12px 16px;
  display: flex; flex-direction: column; gap: 4px;
}
.region-name  { font-size: 0.82rem; font-weight: 700; color: var(--accent); }
.region-count { font-size: 0.7rem; color: var(--muted); }
.region-cost  { font-size: 0.8rem; font-weight: 700; color: var(--yellow); }

/* ── Baseline Table ─────────────────────────────────────────────────────── */
.baseline-table { display: flex; flex-direction: column; }
.baseline-row {
  display: grid; grid-template-columns: 2fr 1fr 1fr;
  padding: 9px 8px; border-bottom: 1px solid var(--border);
  font-size: 0.82rem; gap: 8px; align-items: center;
  transition: background 0.15s;
}
.baseline-row:hover { background: var(--surface-2); }
.baseline-header  { font-weight: 700; color: var(--muted); font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.07em; }
.baseline-savings { background: var(--accent-glow); font-weight: 700; border-radius: 0 0 var(--radius-sm) var(--radius-sm); }

/* ── Carbon ─────────────────────────────────────────────────────────────── */
.carbon-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 14px; }
.carbon-item  { display: flex; flex-direction: column; gap: 4px; padding: 10px 12px; background: var(--surface-2); border-radius: 9px; border: 1px solid var(--border); }
.carbon-label { font-size: 0.68rem; color: var(--muted); font-weight: 600; text-transform: uppercase; letter-spacing: 0.07em; }
.carbon-val   { font-size: 1.15rem; font-weight: 700; }
.carbon-bar-wrap { height: 7px; background: var(--surface-3); border-radius: 4px; overflow: hidden; margin-bottom: 10px; }
.green-bar { height: 100%; border-radius: 4px; transition: width 0.6s cubic-bezier(0.4,0,0.2,1); background: linear-gradient(90deg, var(--green) 0%, #6ee7b7 100%); }

/* ── DevOps ─────────────────────────────────────────────────────────────── */
.devops-grid  { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 14px; }
.devops-item  { display: flex; flex-direction: column; gap: 4px; padding: 10px 12px; background: var(--surface-2); border-radius: 9px; border: 1px solid var(--border); }
.devops-label { font-size: 0.68rem; color: var(--muted); font-weight: 600; text-transform: uppercase; letter-spacing: 0.07em; }
.devops-val   { font-size: 1.15rem; font-weight: 700; color: var(--text); }
.devops-bar-wrap { height: 7px; background: var(--surface-3); border-radius: 4px; overflow: hidden; }
.devops-bar      { height: 100%; border-radius: 4px; transition: width 0.6s cubic-bezier(0.4,0,0.2,1); }

/* ── Region Health ──────────────────────────────────────────────────────── */
.region-health-grid { display: flex; gap: 12px; flex-wrap: wrap; margin-bottom: 18px; }
.rh-item {
  display: flex; justify-content: space-between; align-items: center;
  padding: 12px 18px; border-radius: 10px; border: 1px solid var(--border);
  flex: 1; min-width: 150px; background: var(--surface-2);
  transition: transform 0.2s, box-shadow 0.2s;
}
.rh-item:hover { transform: translateY(-2px); }
.rh-name  { font-size: 0.84rem; color: var(--text); font-weight: 600; }
.rh-badge { font-size: 0.68rem; font-weight: 700; padding: 3px 10px; border-radius: 10px; }
.rh-online   { border-color: var(--green-line); }
.rh-online   .rh-badge { background: var(--green-dim); color: var(--green); }
.rh-online .rh-name::before {
  content: '●'; color: var(--green); font-size: 0.5rem;
  margin-right: 6px; animation: pulseGlow 2s infinite;
}
.rh-offline  { border-color: var(--red-line); }
.rh-offline  .rh-badge { background: var(--red-dim); color: var(--red); }
.rh-degraded { border-color: var(--yellow-line); }
.rh-degraded .rh-badge { background: var(--yellow-dim); color: var(--yellow); }
.region-fail-controls {
  display: flex; gap: 10px; align-items: center; flex-wrap: wrap;
  padding: 14px; background: var(--surface-2); border-radius: var(--radius-sm);
  border: 1px solid var(--border);
}
.region-select {
  background: var(--surface-3); border: 1px solid var(--border);
  color: var(--text); padding: 8px 14px; border-radius: var(--radius-sm);
  font-size: 0.82rem; outline: none;
}
.region-select:focus { border-color: rgba(56,189,248,0.5); }
.fail-btn, .recover-btn {
  padding: 8px 18px; border-radius: var(--radius-sm);
  cursor: pointer; font-size: 0.8rem; font-weight: 600;
  transition: all 0.18s;
}
.fail-btn    { background: var(--red-dim);   border: 1px solid var(--red-line);   color: var(--red);   }
.recover-btn { background: var(--green-dim); border: 1px solid var(--green-line); color: var(--green); }
.fail-btn:hover    { background: rgba(248,113,113,0.25); transform: scale(1.03); }
.recover-btn:hover { background: rgba(52,211,153,0.22);  transform: scale(1.03); }

/* ── Event Log ──────────────────────────────────────────────────────────── */
.event-log-list {
  list-style: none; padding: 0; margin: 0;
  max-height: 280px; overflow-y: auto;
  display: flex; flex-direction: column; gap: 2px;
}
.event-item {
  display: flex; gap: 9px; align-items: flex-start;
  padding: 7px 8px; border-radius: var(--radius-sm);
  font-size: 0.76rem;
  transition: background 0.15s;
  animation: eventSlide 0.3s ease both;
}
.event-item:hover { background: var(--surface-2); }
@keyframes eventSlide {
  from { opacity: 0; transform: translateX(-8px); }
  to   { opacity: 1; transform: translateX(0); }
}
.ev-time { color: var(--muted); min-width: 58px; font-family: 'SF Mono', 'Fira Code', monospace; font-size: 0.7rem; }
.ev-type { font-weight: 700; min-width: 120px; font-size: 0.72rem; }
.ev-desc { color: var(--text-2); flex: 1; }
.event-accent .ev-type  { color: var(--accent); }
.event-red    .ev-type  { color: var(--red); }
.event-green  .ev-type  { color: var(--green); }
.event-yellow .ev-type  { color: var(--yellow); }
.event-orange .ev-type  { color: var(--orange); }
.event-purple .ev-type  { color: var(--purple); }
.event-blue   .ev-type  { color: #60a5fa; }
.event-teal   .ev-type  { color: #2dd4bf; }
.event-log-empty { color: var(--muted); font-size: 0.8rem; padding: 20px; text-align: center; font-style: italic; }
.event-count-badge {
  background: var(--accent); color: #000; border-radius: 10px;
  font-size: 0.65rem; font-weight: 700; padding: 2px 8px;
  margin-left: 8px; vertical-align: middle;
}

/* ── Table ──────────────────────────────────────────────────────────────── */
.table-wrap { overflow-x: auto; }
table { width: 100%; border-collapse: collapse; font-size: 0.82rem; }
thead th {
  background: var(--surface-2); color: var(--muted); font-size: 0.63rem;
  text-transform: uppercase; letter-spacing: 0.1em;
  padding: 10px 14px; text-align: left;
  border-bottom: 1px solid var(--border); white-space: nowrap; font-weight: 700;
}
tbody tr { border-bottom: 1px solid var(--border); transition: background 0.15s; }
tbody tr:hover     { background: var(--surface-2); }
tbody tr:last-child { border-bottom: none; }
tbody td { padding: 10px 14px; color: var(--text-2); vertical-align: middle; }

/* ── Badges ─────────────────────────────────────────────────────────────── */
.badge { display: inline-block; font-size: 0.66rem; font-weight: 700; padding: 3px 9px; border-radius: 10px; letter-spacing: 0.04em; }
.badge-low  { background: var(--green-dim); color: var(--green); border: 1px solid var(--green-line); }
.badge-high { background: var(--red-dim);   color: var(--red);   border: 1px solid var(--red-line);   }
.badge-anom { background: var(--red-dim);   color: var(--red);   border: 1px solid var(--red-line);   }
.badge-ok   { background: var(--green-dim); color: var(--green); border: 1px solid var(--green-line); }

/* ── Model Badge ────────────────────────────────────────────────────────── */
.model-badge { font-size: 0.65rem; padding: 2px 7px; border-radius: 6px; font-weight: 600; }
.model-ML        { background: var(--accent-glow); color: var(--accent); border: 1px solid rgba(56,189,248,0.25); }
.model-threshold { background: var(--yellow-dim); color: var(--yellow); border: 1px solid var(--yellow-line); }

/* ── Skeleton ───────────────────────────────────────────────────────────── */
@keyframes shimmer {
  0%   { background-position: -200% 0; }
  100% { background-position:  200% 0; }
}
.skeleton {
  background: linear-gradient(90deg, var(--surface-2) 25%, var(--border-2) 50%, var(--surface-2) 75%);
  background-size: 200% 100%;
  animation: shimmer 1.6s infinite;
  border-radius: 4px;
}
.skel-val { display: inline-block; width: 64px; height: 1em; }

/* ── Misc colors ────────────────────────────────────────────────────────── */
.accent { color: var(--accent); }
.green  { color: var(--green); }
.red    { color: var(--red); }
.yellow { color: var(--yellow); }

/* ── Responsive ─────────────────────────────────────────────────────────── */
@media (max-width: 1280px) {
  .stats-grid  { grid-template-columns: repeat(3, 1fr); }
  .intel-grid  { grid-template-columns: repeat(2, 1fr); }
  .exec-summary{ grid-template-columns: repeat(2, 1fr); }
}
@media (max-width: 1024px) {
  .sidebar { width: 200px; }
  .page-wrap { margin-left: 200px; }
  main { padding: 22px 22px 50px; }
  .stats-grid { grid-template-columns: repeat(3, 1fr); }
}
@media (max-width: 900px) {
  .sidebar { width: 0; }
  .page-wrap { margin-left: 0; }
  .intel-grid   { grid-template-columns: 1fr; }
  .two-col-grid { grid-template-columns: 1fr; }
  .sla-grid     { grid-template-columns: repeat(2, 1fr); }
  .exec-summary { grid-template-columns: repeat(2, 1fr); }
}
@media (max-width: 600px) {
  header { padding: 10px 14px; }
  main   { padding: 14px 14px 40px; gap: 18px; }
  .stats-grid   { grid-template-columns: repeat(2, 1fr); }
  .perf-section { grid-template-columns: 1fr; }
  .stat-value   { font-size: 1.6rem; }
  .header-right { gap: 5px; }
  .exec-summary { grid-template-columns: 1fr 1fr; }
}
"""

dest = pathlib.Path(r'C:\Users\Ankith\OneDrive\Desktop\iot-cloud-storage\backend\static\style.css')
dest.write_text(CSS, encoding='utf-8')
lines = CSS.count('\n')
print(f"Written: {dest}, lines={lines}")
