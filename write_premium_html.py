"""Write premium v7.0 dashboard.html"""
import pathlib

HTML = '''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>IoT Cloud Storage &mdash; Research Dashboard v6.0</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/static/style.css"/>
  <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.2/dist/chart.umd.min.js"></script>
  <script src="https://cdn.socket.io/4.7.4/socket.io.min.js"></script>
</head>
<body>

<!-- Anomaly Banner -->
<div id="anomalyBanner" class="anomaly-banner hidden">
  <span>&#9888;&#65039; High Data Spike Detected &mdash; Anomaly recorded</span>
  <a href="#reports" class="anomaly-detail">View Details</a>
  <button class="anomaly-dismiss" onclick="dismissBanner()">&#10005; Dismiss</button>
</div>

<!-- Sidebar -->
<nav class="sidebar" id="sidebar">
  <div class="sidebar-logo">
    <span class="pulse-dot"></span>
    <div class="sidebar-logo-text">
      IoT Cloud v6
      <span class="sidebar-logo-sub">Research Edition</span>
    </div>
  </div>
  <ul class="sidebar-nav">
    <li>
      <a href="#overview" class="nav-link active" onclick="setActive(this)">
        <span class="nav-icon">&#127760;</span> Overview
      </a>
    </li>
    <li>
      <a href="#analytics" class="nav-link" onclick="setActive(this)">
        <span class="nav-icon">&#128202;</span> Analytics
      </a>
    </li>
    <li>
      <a href="#infrastructure" class="nav-link" onclick="setActive(this)">
        <span class="nav-icon">&#128268;</span> Infrastructure
      </a>
    </li>
    <li>
      <a href="#regions" class="nav-link" onclick="setActive(this)">
        <span class="nav-icon">&#127758;</span> Regions
      </a>
    </li>
    <li>
      <a href="#devops" class="nav-link" onclick="setActive(this)">
        <span class="nav-icon">&#128295;</span> DevOps
      </a>
    </li>
    <li>
      <a href="#reports" class="nav-link" onclick="setActive(this)">
        <span class="nav-icon">&#128196;</span> Reports
      </a>
    </li>
  </ul>
  <div class="sidebar-footer">
    <button class="theme-toggle-btn" onclick="toggleTheme()">
      <span id="themeIcon">&#9728;</span> Toggle Theme
    </button>
  </div>
</nav>

<!-- Main Content -->
<div class="page-wrap" id="pageWrap">

  <!-- Header -->
  <header>
    <div class="header-left">
      <button class="hamburger" onclick="toggleSidebar()" title="Toggle sidebar">&#9776;</button>
      <div>
        <h1>IoT Cloud Storage Optimization</h1>
        <p>Scalability-Aware Research Dashboard &mdash; v6.0 Premium</p>
      </div>
    </div>
    <div class="header-right">
      <div class="threshold-badge">
        <span class="threshold-label">Threshold</span>
        <span id="dynamicThreshold" class="threshold-value">-- KB</span>
      </div>
      <div id="healthBadge" class="health-badge">Loading...</div>
      <div id="socketBadge" class="socket-badge socket-disconnected">&#9679; WS</div>
      <button id="simBtn" class="sim-btn sim-running" onclick="toggleSimulator()">&#9209; Stop</button>
      <button class="report-btn" onclick="downloadReport()">&#128196; PDF</button>
      <div class="live-badge">&#9679; LIVE</div>
    </div>
  </header>

  <main>

    <!-- Executive Summary -->
    <div class="exec-summary">
      <div class="exec-card status">
        <span class="exec-label">System Status</span>
        <span class="exec-value" id="execStatus">Online</span>
        <span class="exec-sub" id="execStatusSub">All systems nominal</span>
      </div>
      <div class="exec-card optscore">
        <span class="exec-label">Optimization Score</span>
        <span class="exec-value" id="execOptScore">--%</span>
        <span class="exec-sub">Cost efficiency vs static</span>
      </div>
      <div class="exec-card risk">
        <span class="exec-label">Risk Level</span>
        <span class="exec-value" id="execRisk">Low</span>
        <span class="exec-sub" id="execRiskSub">SLA compliance healthy</span>
      </div>
      <div class="exec-card carbon">
        <span class="exec-label">Carbon Grade</span>
        <span class="exec-value" id="execCarbon">A</span>
        <span class="exec-sub" id="execCarbonSub">Green score loading...</span>
      </div>
    </div>

    <div class="section-divider"></div>

    <!-- SECTION: Overview -->
    <section id="overview">

      <!-- KPI Cards -->
      <div class="stats-grid">
        <div class="card stat-card card-glow-blue" title="Total IoT records processed">
          <div class="stat-label">Total Records</div>
          <div class="stat-value accent" id="totalRecords"><span class="skeleton skel-val">&nbsp;&nbsp;&nbsp;</span></div>
        </div>
        <div class="card stat-card card-glow-green">
          <div class="stat-label">LOW Workload</div>
          <div class="stat-value green" id="lowCount">--</div>
        </div>
        <div class="card stat-card card-glow-red">
          <div class="stat-label">HIGH Workload</div>
          <div class="stat-value red" id="highCount">--</div>
        </div>
        <div class="card stat-card">
          <div class="stat-label">Avg Data Size (KB)</div>
          <div class="stat-value accent" id="avgDataSize">--</div>
        </div>
        <div class="card stat-card card-glow-amber">
          <div class="stat-label">Total Cost ($)</div>
          <div class="stat-value yellow" id="totalCost">--</div>
        </div>
      </div>

      <!-- Performance Strip -->
      <div class="perf-section">
        <div class="card perf-card" title="Average API response latency">
          <div class="perf-icon-wrap">&#9201;</div>
          <div class="perf-text">
            <div class="perf-label">Avg Response Time</div>
            <div class="perf-value accent" id="avgResponseTime">-- ms</div>
          </div>
        </div>
        <div class="card perf-card">
          <div class="perf-icon-wrap">&#128225;</div>
          <div class="perf-text">
            <div class="perf-label">Total API Calls</div>
            <div class="perf-value green" id="totalApiCalls">--</div>
          </div>
        </div>
        <div class="card perf-card">
          <div class="perf-icon-wrap">&#9888;</div>
          <div class="perf-text">
            <div class="perf-label">Anomaly Rate</div>
            <div class="perf-value red" id="anomalyRate">-- %</div>
          </div>
        </div>
      </div>

      <!-- Intelligence Grid -->
      <div class="intel-grid">
        <div class="card intel-card">
          <h2>&#128302; Next Expected Workload</h2>
          <div class="pred-size" id="predSize">-- KB</div>
          <div id="predWorkload" class="pred-badge badge-low">--</div>
          <div class="intel-note">Moving average &middot; last 5 records</div>
          <div class="intel-note" id="mlStatus" style="margin-top:6px;font-size:0.7rem;color:var(--accent)">ML: loading...</div>
        </div>
        <div class="card intel-card card-glow-blue">
          <h2>&#128190; Storage Utilization</h2>
          <div class="gauge-wrap">
            <canvas id="gaugeChart" width="180" height="180"></canvas>
            <div class="gauge-center">
              <span id="gaugeValue">--%</span>
              <small id="gaugeStatus">--</small>
            </div>
          </div>
          <div class="storage-detail-row">
            <div class="storage-detail-item">
              <span class="detail-label">Raw Used</span>
              <span class="detail-value" id="rawUsed">-- KB</span>
            </div>
            <div class="storage-detail-item">
              <span class="detail-label">Compressed</span>
              <span class="detail-value accent" id="effUsed">-- KB</span>
            </div>
          </div>
          <div class="archive-row">
            <span>&#128230; Archive</span>
            <span id="archiveCount" class="archive-count">-- records</span>
          </div>
        </div>
        <div class="card intel-card card-glow-green">
          <h2>&#128176; Cost Savings</h2>
          <div class="savings-row">
            <div class="savings-item">
              <span class="savings-label">Dynamic</span>
              <span id="dynCost" class="savings-val green">$--</span>
            </div>
            <div class="savings-divider">vs</div>
            <div class="savings-item">
              <span class="savings-label">Static</span>
              <span id="statCost" class="savings-val red">$--</span>
            </div>
          </div>
          <div class="savings-row" style="margin-top:10px">
            <span class="savings-label">You Save:</span>
            <span id="savingsAmt" class="savings-amt">$--</span>
            <span id="savingsPct" class="savings-pct">(--)</span>
          </div>
          <div class="opt-score-row">
            <span class="opt-label">Optimization Score</span>
            <span id="optScore" class="opt-score-badge opt-red">--%</span>
          </div>
        </div>
      </div>

      <!-- SLA + Scaling -->
      <div class="two-col-grid">
        <div class="card card-glow-amber">
          <h2>&#128241; SLA Monitoring <span class="h2-sub">Target: 120 ms</span></h2>
          <div class="sla-grid">
            <div class="sla-item"><div class="sla-label">Total Requests</div><div id="slaTotal" class="sla-val accent">--</div></div>
            <div class="sla-item"><div class="sla-label">Violations</div><div id="slaViolations" class="sla-val red">--</div></div>
            <div class="sla-item"><div class="sla-label">Compliance</div><div id="slaCompliance" class="sla-val green">--%</div></div>
            <div class="sla-item"><div class="sla-label">SLA Limit</div><div class="sla-val accent">120 ms</div></div>
          </div>
          <div class="sla-bar-wrap"><div id="slaBar" class="sla-bar" style="width:100%"></div></div>
        </div>
        <div class="card">
          <h2>&#9881; Auto-Scaling Engine</h2>
          <div class="scaling-header">
            <div>
              <span class="scale-label">Active Nodes</span>
              <div id="nodeBar" class="node-bar"></div>
            </div>
            <div class="node-count-wrap">
              <span id="nodeCount" class="node-count">--</span>
              <span class="node-max">/ 10</span>
            </div>
          </div>
          <div class="scaling-log" id="scalingLog">No scaling events yet.</div>
        </div>
      </div>

      <!-- Tiering + Trend -->
      <div class="two-col-grid">
        <div class="card">
          <h2>&#127981; Storage Tiering</h2>
          <div class="tier-grid">
            <div class="tier-card hot">
              <div class="tier-label">&#128293; HOT Tier</div>
              <div class="tier-count" id="hotCount">--</div>
              <div class="tier-kb" id="hotKB">-- KB</div>
              <div class="tier-bar-wrap"><div id="hotBar" class="tier-bar" style="width:60%;background:var(--red)"></div></div>
            </div>
            <div class="tier-card cold">
              <div class="tier-label">&#10052; COLD Tier</div>
              <div class="tier-count" id="coldCount">--</div>
              <div class="tier-kb" id="coldKB">-- KB</div>
              <div class="tier-bar-wrap"><div id="coldBar" class="tier-bar" style="width:40%;background:var(--accent)"></div></div>
            </div>
          </div>
        </div>
        <div class="card">
          <h2>&#128200; Trend Analysis</h2>
          <div class="trend-display">
            <span id="trendArrow" class="trend-arrow">&#8594;</span>
            <div>
              <div id="trendDir" class="trend-dir">--</div>
              <div id="trendStr" class="trend-str">--</div>
            </div>
          </div>
          <div class="trend-slope" id="trendSlope">Slope: --</div>
        </div>
      </div>

    </section>

    <div class="section-divider"></div>

    <!-- SECTION: Analytics -->
    <section id="analytics">
      <div class="section-header collapsible" onclick="toggleSection(\'analyticsBody\')">
        <h2><span>&#128202;</span> Analytics &amp; Charts</h2>
        <div class="collapse-icon" id="analyticsBodyIcon">&#9660;</div>
      </div>
      <div class="collapsible-body open" id="analyticsBody">
        <div class="card" style="margin-bottom:18px">
          <h2>&#127758; Region Distribution</h2>
          <div class="region-grid-3" id="regionGrid" style="display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-bottom:16px">
            <div class="region-stat-item skeleton" style="height:64px"></div>
            <div class="region-stat-item skeleton" style="height:64px"></div>
            <div class="region-stat-item skeleton" style="height:64px"></div>
          </div>
          <div class="chart-wrap">
            <p class="chart-no-data" id="regionBarNoData" style="display:none">No data yet</p>
            <canvas id="regionBarChart"></canvas>
          </div>
        </div>
        <div class="two-col-grid">
          <div class="card">
            <h2>&#128200; Data Size Over Time</h2>
            <div class="chart-wrap">
              <p class="chart-no-data" id="lineNoData" style="display:none">No data yet</p>
              <canvas id="lineChart"></canvas>
            </div>
          </div>
          <div class="card">
            <h2>&#128257; Workload Split</h2>
            <div class="chart-wrap">
              <p class="chart-no-data" id="pieNoData" style="display:none">No data yet</p>
              <canvas id="pieChart"></canvas>
            </div>
          </div>
        </div>
        <div class="card" style="margin-top:18px">
          <h2>&#128176; Dynamic vs Static Cost</h2>
          <div class="chart-wrap">
            <p class="chart-no-data" id="barNoData" style="display:none">No data yet</p>
            <canvas id="barChart"></canvas>
          </div>
        </div>
        <div class="two-col-grid" style="margin-top:18px">
          <div class="card">
            <h2>&#128260; Cost Breakdown</h2>
            <div class="chart-wrap chart-small">
              <p class="chart-no-data" id="donutNoData" style="display:none">No data yet</p>
              <canvas id="donutChart"></canvas>
            </div>
          </div>
          <div class="card">
            <h2>&#128240; Baseline vs Optimised</h2>
            <div class="baseline-table">
              <div class="baseline-row baseline-header"><span>Metric</span><span>Static</span><span>Dynamic</span></div>
              <div class="baseline-row"><span>Total Cost</span><span id="blStatCost" class="red">$--</span><span id="blDynCost" class="green">$--</span></div>
              <div class="baseline-row"><span>SLA Compliance</span><span id="blStatSla">100%</span><span id="blDynSla" class="green">--%</span></div>
              <div class="baseline-row"><span>Scaling Events</span><span>0</span><span id="blDynScale" class="accent">--</span></div>
              <div class="baseline-row"><span>Carbon (kg)</span><span id="blStatCarbon" class="red">--</span><span id="blDynCarbon" class="green">--</span></div>
              <div class="baseline-row baseline-savings"><span>Efficiency Gain</span><span></span><span id="blEfficiency" class="green">--%</span></div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <div class="section-divider"></div>

    <!-- SECTION: Infrastructure -->
    <section id="infrastructure">
      <div class="section-header collapsible" onclick="toggleSection(\'infraBody\')">
        <h2><span>&#128268;</span> Infrastructure &amp; Carbon</h2>
        <div class="collapse-icon" id="infraBodyIcon">&#9660;</div>
      </div>
      <div class="collapsible-body open" id="infraBody">
        <div class="two-col-grid">
          <div class="card card-glow-green">
            <h2>&#127807; Carbon Footprint</h2>
            <div class="carbon-grid">
              <div class="carbon-item"><span class="carbon-label">Dynamic CO&#8322;</span><span id="carbonDyn" class="carbon-val green">-- kg</span></div>
              <div class="carbon-item"><span class="carbon-label">Static CO&#8322;</span><span id="carbonStat" class="carbon-val red">-- kg</span></div>
              <div class="carbon-item"><span class="carbon-label">Carbon Saved</span><span id="carbonSaved" class="carbon-val accent">-- kg</span></div>
              <div class="carbon-item"><span class="carbon-label">Green Score</span><span id="greenScore" class="carbon-val green">--%</span></div>
            </div>
            <div class="carbon-bar-wrap"><div id="greenBar" class="green-bar" style="width:0%"></div></div>
            <div class="intel-note" id="carbonNote" style="text-align:left">Calculating...</div>
          </div>
          <div class="card">
            <h2>&#128295; DevOps Monitoring</h2>
            <div class="devops-grid">
              <div class="devops-item"><span class="devops-label">RPS</span><span id="devopsRps" class="devops-val accent">--</span></div>
              <div class="devops-item"><span class="devops-label">Processing (ms)</span><span id="devopsMs" class="devops-val">--</span></div>
              <div class="devops-item"><span class="devops-label">Error Rate</span><span id="devopsErr" class="devops-val red">--%</span></div>
              <div class="devops-item"><span class="devops-label">Health Score</span><span id="devopsHealth" class="devops-val green">--</span></div>
            </div>
            <div class="devops-bar-wrap"><div id="devopsBar" class="devops-bar" style="width:100%"></div></div>
          </div>
        </div>
      </div>
    </section>

    <div class="section-divider"></div>

    <!-- SECTION: Regions -->
    <section id="regions">
      <div class="section-header collapsible" onclick="toggleSection(\'regionsBody\')">
        <h2><span>&#127758;</span> Region Health &amp; Failover</h2>
        <div class="collapse-icon" id="regionsBodyIcon">&#9660;</div>
      </div>
      <div class="collapsible-body open" id="regionsBody">
        <div class="card">
          <div class="region-health-grid" id="regionHealthGrid"></div>
          <div class="region-fail-controls">
            <span style="font-size:0.8rem;color:var(--muted);font-weight:600">Simulate Failure:</span>
            <select id="failRegionSelect" class="region-select">
              <option value="US-East">US-East</option>
              <option value="Europe">Europe</option>
              <option value="Asia-Pacific">Asia-Pacific</option>
            </select>
            <button class="fail-btn" onclick="simulateFailure(\'fail\')">&#9888; Fail Region</button>
            <button class="recover-btn" onclick="simulateFailure(\'recover\')">&#10003; Recover</button>
          </div>
        </div>
      </div>
    </section>

    <div class="section-divider"></div>

    <!-- SECTION: Reports -->
    <section id="reports">
      <div class="section-header collapsible" onclick="toggleSection(\'reportsBody\')">
        <h2><span>&#128196;</span> System Event Log &amp; Reports</h2>
        <div class="collapse-icon" id="reportsBodyIcon">&#9660;</div>
      </div>
      <div class="collapsible-body open" id="reportsBody">
        <div class="two-col-grid">
          <div class="card">
            <h2>&#128203; System Event Log <span class="event-count-badge" id="eventCountBadge">0</span></h2>
            <ul class="event-log-list" id="eventLogList">
              <li class="event-log-empty">Waiting for events...</li>
            </ul>
          </div>
          <div class="card">
            <h2>&#128204; Recent Records</h2>
            <div class="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Device</th><th>Timestamp</th><th>Size (KB)</th>
                    <th>Workload</th><th>Cost</th><th>Anomaly</th><th>Region</th><th>Model</th>
                  </tr>
                </thead>
                <tbody id="recordsBody"></tbody>
              </table>
            </div>
          </div>
        </div>
        <div class="card" style="text-align:center;padding:28px;margin-top:18px">
          <button class="report-btn" onclick="downloadReport()" style="font-size:0.95rem;padding:12px 36px;border-radius:12px">
            &#128196; Download Full PDF Report
          </button>
          <p style="margin-top:12px;color:var(--muted);font-size:0.78rem">Includes all stats, SLA, auto-scaling, cost breakdown &amp; last 10 records</p>
        </div>
      </div>
    </section>

  </main>
</div>

<script>
/* ============================================================
   THEME
============================================================ */
(function(){
  var t=localStorage.getItem("theme");
  if(t==="light") document.body.classList.add("light");
  updateThemeIcon();
})();
function updateThemeIcon(){
  var ic=document.getElementById("themeIcon");
  if(ic) ic.textContent=document.body.classList.contains("light")?"&#9790;":"&#9728;";
}
function toggleTheme(){
  document.body.classList.toggle("light");
  localStorage.setItem("theme",document.body.classList.contains("light")?"light":"dark");
  updateThemeIcon();
}

/* ============================================================
   SIDEBAR
============================================================ */
function toggleSidebar(){
  document.getElementById("sidebar").classList.toggle("collapsed");
  document.getElementById("pageWrap").classList.toggle("sidebar-collapsed");
}
function setActive(el){
  document.querySelectorAll(".nav-link").forEach(function(a){ a.classList.remove("active"); });
  el.classList.add("active");
}
// Auto-close sidebar on small screens
if(window.innerWidth <= 900){
  document.getElementById("sidebar").classList.add("collapsed");
  document.getElementById("pageWrap").classList.add("sidebar-collapsed");
}

/* ============================================================
   ANOMALY BANNER
============================================================ */
var bannerTimer=null;
function showBanner(){
  var b=document.getElementById("anomalyBanner");
  b.classList.remove("hidden");
  clearTimeout(bannerTimer);
  bannerTimer=setTimeout(function(){ b.classList.add("hidden"); }, 6000);
}
function dismissBanner(){
  document.getElementById("anomalyBanner").classList.add("hidden");
  clearTimeout(bannerTimer);
}

/* ============================================================
   COLLAPSIBLE
============================================================ */
function toggleSection(id){
  var body=document.getElementById(id);
  var icon=document.getElementById(id+"Icon");
  if(!body) return;
  body.classList.toggle("open");
  if(icon) icon.innerHTML=body.classList.contains("open")?"&#9660;":"&#9650;";
}

/* ============================================================
   DOM INIT
============================================================ */
window.addEventListener("DOMContentLoaded",function(){
  setTimeout(function(){
    document.querySelectorAll(".skeleton").forEach(function(s){ s.classList.remove("skeleton"); });
  }, 1800);
});

/* ============================================================
   HELPERS
============================================================ */
function setText(id,val){
  var e=document.getElementById(id);
  if(e) e.textContent=val;
}
function destroyChart(inst){ if(inst){ inst.destroy(); } return null; }
function setChartVisible(canvasId,noDataId,hasData){
  var c=document.getElementById(canvasId), n=document.getElementById(noDataId);
  if(c) c.style.display=hasData?"block":"none";
  if(n) n.style.display=hasData?"none":"block";
}

/* Animated counter */
function animateCount(el, target, duration){
  if(!el) return;
  var start=parseFloat(el.getAttribute("data-val")||"0");
  var end=parseFloat(target)||0;
  if(start===end) return;
  el.setAttribute("data-val", end);
  var startTime=null;
  function step(ts){
    if(!startTime) startTime=ts;
    var progress=Math.min((ts-startTime)/duration, 1);
    var ease=1-Math.pow(1-progress, 3);
    var cur=start+(end-start)*ease;
    el.textContent=Number.isInteger(end)?Math.round(cur):cur.toFixed(2);
    if(progress<1) requestAnimationFrame(step);
  }
  requestAnimationFrame(step);
}

/* ============================================================
   CHART INSTANCES
============================================================ */
var gaugeInst=null, lineInst=null, pieInst=null,
    barInst=null, regionBarInst=null, donutInst=null;

/* Shared chart defaults */
Chart.defaults.color = getComputedStyle(document.documentElement)
  .getPropertyValue("--text-2").trim() || "#a0aec0";
Chart.defaults.borderColor = getComputedStyle(document.documentElement)
  .getPropertyValue("--border").trim() || "#1f2d45";

function glassTooltip(){
  return {
    callbacks: {},
    backgroundColor: "rgba(17,24,39,0.92)",
    borderColor: "rgba(56,189,248,0.25)",
    borderWidth: 1,
    padding: 12,
    cornerRadius: 10,
    titleFont: { size: 12, weight: "700", family: "Inter" },
    bodyFont:  { size: 11, family: "Inter" },
    titleColor: "#d4ddf0",
    bodyColor:  "#a0aec0",
    boxPadding: 5,
    usePointStyle: true,
    boxWidth: 8,
    boxHeight: 8
  };
}

/* ============================================================
   SOCKETIO
============================================================ */
var socket=io();
socket.on("connect",function(){
  var b=document.getElementById("socketBadge");
  b.className="socket-badge socket-connected";
  b.textContent="\u25cf WS";
});
socket.on("disconnect",function(){
  var b=document.getElementById("socketBadge");
  b.className="socket-badge socket-disconnected";
  b.textContent="\u25cf WS";
});
socket.on("new_data",function(){ refresh(); });
socket.on("event_log_update",function(entry){ prependEventLogEntry(entry); });

/* ============================================================
   SIMULATOR + PDF
============================================================ */
var simRunning=true;
function toggleSimulator(){
  var action=simRunning?"stop":"start";
  fetch("/control-simulator",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({action:action})});
  simRunning=!simRunning;
  var btn=document.getElementById("simBtn");
  if(btn){
    btn.textContent=simRunning?"\u23f9 Stop":"\u25b6 Start";
    btn.className=simRunning?"sim-btn sim-running":"sim-btn sim-stopped";
  }
}
function downloadReport(){ window.location.href="/generate-report"; }

/* ============================================================
   REGION FAILURE
============================================================ */
function simulateFailure(action){
  var region=document.getElementById("failRegionSelect").value;
  fetch("/simulate-region-failure",{
    method:"POST", headers:{"Content-Type":"application/json"},
    body:JSON.stringify({region:region,action:action})
  }).then(function(){ setTimeout(loadRegionHealth,500); });
}
function loadRegionHealth(){
  fetch("/region-health").then(function(r){ return r.json(); }).then(function(data){
    var grid=document.getElementById("regionHealthGrid");
    if(!grid) return;
    grid.innerHTML=Object.entries(data).map(function(kv){
      var reg=kv[0], status=kv[1];
      return \'<div class="rh-item rh-\'+status+\'"><span class="rh-name">\'+reg+\'</span><span class="rh-badge">\'+status.toUpperCase()+\'</span></div>\';
    }).join("");
  }).catch(function(){});
}

/* ============================================================
   EVENT LOG
============================================================ */
var eventCount=0;
function prependEventLogEntry(entry){
  var list=document.getElementById("eventLogList");
  if(!list) return;
  var empty=list.querySelector(".event-log-empty");
  if(empty) empty.remove();
  var li=document.createElement("li");
  li.className="event-item event-"+(entry.color||"muted");
  var ts=entry.timestamp?entry.timestamp.substring(11,19):"";
  li.innerHTML=\'<span class="ev-time">\'+ts+\'</span><span class="ev-type">\'+entry.event_type+\'</span><span class="ev-desc">\'+entry.description+\'</span>\';
  list.insertBefore(li,list.firstChild);
  while(list.children.length>50) list.removeChild(list.lastChild);
  eventCount++;
  setText("eventCountBadge",eventCount);
}
function loadEventLog(){
  fetch("/event-log").then(function(r){ return r.json(); }).then(function(events){
    var list=document.getElementById("eventLogList");
    if(!list||!events.length) return;
    list.innerHTML="";
    events.forEach(function(e){
      var li=document.createElement("li");
      li.className="event-item event-"+(e.color||"muted");
      var ts=e.timestamp?e.timestamp.substring(11,19):"";
      li.innerHTML=\'<span class="ev-time">\'+ts+\'</span><span class="ev-type">\'+e.event_type+\'</span><span class="ev-desc">\'+e.description+\'</span>\';
      list.appendChild(li);
    });
    eventCount=events.length;
    setText("eventCountBadge",eventCount);
  }).catch(function(){});
}

/* ============================================================
   MAIN REFRESH
============================================================ */
function refresh(){
  Promise.all([
    fetch("/stats").then(function(r){ return r.json(); }),
    fetch("/comparison").then(function(r){ return r.json(); }),
    fetch("/health").then(function(r){ return r.json(); }),
    fetch("/prediction").then(function(r){ return r.json(); }),
    fetch("/utilization").then(function(r){ return r.json(); }),
    fetch("/performance").then(function(r){ return r.json(); }),
    fetch("/scaling-status").then(function(r){ return r.json(); }),
    fetch("/sla-status").then(function(r){ return r.json(); }),
    fetch("/region-stats").then(function(r){ return r.json(); }),
    fetch("/storage-tiering").then(function(r){ return r.json(); }),
    fetch("/trend").then(function(r){ return r.json(); }),
    fetch("/devops").then(function(r){ return r.json(); }),
    fetch("/carbon").then(function(r){ return r.json(); }),
    fetch("/baseline-comparison").then(function(r){ return r.json(); }),
    fetch("/cost-breakdown").then(function(r){ return r.json(); }),
    fetch("/ml-status").then(function(r){ return r.json(); }),
    fetch("/logs").then(function(r){ return r.json(); })
  ]).then(function(res){
    updateAll(res[0],res[1],res[2],res[3],res[4],res[5],
              res[6],res[7],res[8],res[9],res[10],res[11],
              res[12],res[13],res[14],res[15],res[16]);
    loadRegionHealth();
  }).catch(function(e){ console.error("Refresh error:",e); });
}

/* ============================================================
   UPDATE ALL
============================================================ */
function updateAll(stats,comp,health,pred,util,perf,
                   scaling,sla,regions,tiering,trend,
                   devops,carbon,baseline,costBreak,ml,logs){

  /* --- KPI cards with animated count --- */
  var trEl=document.getElementById("totalRecords");
  if(trEl) animateCount(trEl, stats.total_records||0, 600);
  var lcEl=document.getElementById("lowCount");
  if(lcEl)  animateCount(lcEl,  stats.total_low||0,  500);
  var hcEl=document.getElementById("highCount");
  if(hcEl)  animateCount(hcEl,  stats.total_high||0, 500);
  setText("avgDataSize",  stats.average_data_size||0);
  setText("totalCost",    "$"+(stats.total_cost||0));
  setText("dynamicThreshold",(stats.dynamic_threshold||0)+" KB");

  /* --- Perf --- */
  setText("avgResponseTime",(perf.avg_response_time_ms||0)+" ms");
  setText("totalApiCalls",  perf.total_api_calls||0);
  setText("anomalyRate",    (perf.anomaly_rate_pct||0)+"%");

  /* --- Anomaly banner --- */
  var anom=logs.some(function(r){
    return String(r.anomaly).toLowerCase()==="true"||r.anomaly===true;
  });
  if(anom) showBanner(); else document.getElementById("anomalyBanner").classList.add("hidden");

  /* --- Health badge --- */
  var hb=document.getElementById("healthBadge");
  if(hb){ hb.textContent=health.status; hb.className="health-badge health-"+health.color; }

  /* --- Executive summary --- */
  setText("execStatus", health.status||"Online");
  setText("execStatusSub", health.color==="green"?"All systems nominal":
          health.color==="yellow"?"Minor issues detected":"Critical alert");
  var optPct=comp.optimization_score||0;
  setText("execOptScore", optPct+"%");
  var risk=sla.sla_compliance_pct>=95?"Low":sla.sla_compliance_pct>=80?"Medium":"High";
  setText("execRisk", risk);
  setText("execRiskSub", "SLA compliance: "+(sla.sla_compliance_pct||100)+"%");
  var gs2Score=carbon.green_score_pct||0;
  var carbonGrade=gs2Score>=80?"A":gs2Score>=60?"B":gs2Score>=40?"C":"D";
  setText("execCarbon", carbonGrade);
  setText("execCarbonSub", "Green score: "+gs2Score+"%");

  /* --- Prediction --- */
  setText("predSize",
    pred.predicted_data_size!==null&&pred.predicted_data_size!==undefined
    ? pred.predicted_data_size+" KB" : "--");
  var pb=document.getElementById("predWorkload");
  if(pb){ pb.textContent=pred.predicted_workload;
          pb.className="pred-badge badge-"+(pred.predicted_workload==="HIGH"?"high":"low"); }
  setText("mlStatus",
    ml.model_trained
    ? "ML: "+ml.model_type+" ("+ml.training_samples+" samples)"
    : "ML: threshold rule (need "+ml.min_samples+" samples)");

  /* --- Gauge --- */
  var util_pct=util.utilization_percentage||0;
  gaugeInst=destroyChart(gaugeInst);
  var gctx=document.getElementById("gaugeChart").getContext("2d");
  gaugeInst=new Chart(gctx,{
    type:"doughnut",
    data:{ datasets:[{ data:[util_pct,100-util_pct],
      backgroundColor:["#38bdf8","rgba(56,189,248,0.07)"],
      borderWidth:0, circumference:180, rotation:270 }] },
    options:{ cutout:"78%", plugins:{ legend:{display:false}, tooltip:{enabled:false} }, animation:{duration:700} }
  });
  setText("gaugeValue",  util_pct+"%");
  var gstat=document.getElementById("gaugeStatus");
  if(gstat){ gstat.textContent=util.utilization_status; gstat.style.color="var(--"+util.utilization_color+")"; }
  setText("rawUsed",    (util.raw_storage_used||0)+" KB");
  setText("effUsed",    (util.active_storage_used||0)+" KB");
  setText("archiveCount",(util.archive_record_count||0)+" records");

  /* --- Costs --- */
  setText("dynCost",    "$"+(comp.total_dynamic_cost||0));
  setText("statCost",   "$"+(comp.total_static_cost||0));
  setText("savingsAmt", "$"+(comp.savings_amount||0));
  setText("savingsPct", "("+(comp.savings_percentage||0)+"%)");
  var ob=document.getElementById("optScore");
  if(ob){ ob.textContent=(comp.optimization_score||0)+"%";
          ob.className="opt-score-badge opt-"+(comp.optimization_color||"red"); }

  /* --- SLA --- */
  setText("slaTotal",      sla.total_requests||0);
  setText("slaViolations", sla.sla_violations||0);
  setText("slaCompliance", (sla.sla_compliance_pct||100)+"%");
  var slb=document.getElementById("slaBar");
  if(slb){ var p2=sla.sla_compliance_pct||100;
    slb.style.width=p2+"%";
    slb.style.background=p2>=95?"var(--green)":p2>=80?"var(--yellow)":"var(--red)"; }

  /* --- Scaling --- */
  setText("nodeCount", scaling.node_count||2);
  var nb=document.getElementById("nodeBar");
  if(nb){
    nb.innerHTML="";
    for(var i=0;i<10;i++){
      var d=document.createElement("div");
      d.className="node-dot"+(i<(scaling.node_count||2)?" active":"");
      nb.appendChild(d);
    }
  }
  var sl2=document.getElementById("scalingLog");
  if(sl2){
    var evts=scaling.scaling_events_log||[];
    sl2.innerHTML=evts.length?evts.slice(-5).reverse().map(function(e){
      return \'<div class="scale-event">\'
        +\'<span class="ev-time">\''+(e.timestamp?e.timestamp.substring(11,19):"")+'\'</span> \'
        +\'<span style="color:\''+(e.action==="scale-up"?"var(--green)":"var(--yellow)")+\'">\'+e.action+\'</span>\'
        +\' &rarr; \'+e.nodes_after+\' nodes</div>\';
    }).join(""):"No scaling events yet.";
  }

  /* --- Tiering --- */
  var total_kb=(tiering.hot_storage_kb||0)+(tiering.cold_storage_kb||0);
  setText("hotCount", tiering.hot_record_count||0);
  setText("hotKB",   (tiering.hot_storage_kb||0)+" KB");
  setText("coldCount",tiering.cold_record_count||0);
  setText("coldKB",  (tiering.cold_storage_kb||0)+" KB");
  var hb2=document.getElementById("hotBar"), cb2=document.getElementById("coldBar");
  if(hb2&&total_kb>0) hb2.style.width=Math.round((tiering.hot_storage_kb/total_kb)*100)+"%";
  if(cb2&&total_kb>0) cb2.style.width=Math.round((tiering.cold_storage_kb/total_kb)*100)+"%";

  /* --- Trend --- */
  var arrows={"rising":"&#8593;","falling":"&#8595;","stable":"&#8594;"};
  var tColors={"rising":"var(--red)","falling":"var(--green)","stable":"var(--accent)"};
  var ta=document.getElementById("trendArrow");
  if(ta){ ta.innerHTML=arrows[trend.trend_direction]||"&#8594;";
          ta.style.color=tColors[trend.trend_direction]||"var(--accent)"; }
  setText("trendDir",   trend.trend_direction||"stable");
  setText("trendStr",   trend.trend_strength||"--");
  setText("trendSlope", "Slope: "+(trend.slope||0));

  /* --- DevOps --- */
  setText("devopsRps",    devops.rps||0);
  setText("devopsMs",    (devops.avg_processing_ms||0)+" ms");
  setText("devopsErr",   (devops.error_rate_pct||0)+"%");
  setText("devopsHealth", devops.health_score||0);
  var dbar=document.getElementById("devopsBar");
  if(dbar){ var hs=devops.health_score||0; dbar.style.width=hs+"%";
    dbar.style.background=devops.health_color==="green"?"var(--green)":
                          devops.health_color==="yellow"?"var(--yellow)":"var(--red)"; }

  /* --- Carbon --- */
  setText("carbonDyn",  (carbon.dynamic_carbon_kg||0).toFixed(4)+" kg");
  setText("carbonStat", (carbon.static_carbon_kg||0).toFixed(4)+" kg");
  setText("carbonSaved",(carbon.saved_carbon_kg||0).toFixed(4)+" kg");
  var gs2El=document.getElementById("greenScore");
  if(gs2El){ gs2El.textContent=(carbon.green_score_pct||0)+"%";
             gs2El.style.color=carbon.green_color==="green"?"var(--green)":
                               carbon.green_color==="yellow"?"var(--yellow)":"var(--red)"; }
  var gbar=document.getElementById("greenBar");
  if(gbar){ gbar.style.width=Math.min(100,carbon.green_score_pct||0)+"%";
    gbar.style.background=carbon.green_color==="green"?"linear-gradient(90deg,var(--green),#6ee7b7)":
                          carbon.green_color==="yellow"?"var(--yellow)":"var(--red)"; }
  setText("carbonNote","Active Nodes: "+(carbon.active_nodes||0)+" | Total Data: "+
          (carbon.total_data_kb||0).toFixed(0)+" KB");

  /* --- Baseline --- */
  var bs=baseline.static||{}, bd=baseline.dynamic||{};
  setText("blStatCost",    "$"+(bs.total_cost||0));
  setText("blDynCost",     "$"+(bd.total_cost||0));
  setText("blStatSla",     (bs.sla_compliance||100)+"%");
  setText("blDynSla",      (bd.sla_compliance||0)+"%");
  setText("blDynScale",    bd.scaling_events||0);
  setText("blStatCarbon",  (bs.carbon_kg||0).toFixed(4));
  setText("blDynCarbon",   (bd.carbon_kg||0).toFixed(4));
  setText("blEfficiency",  (bd.efficiency_pct||0)+"%");

  /* --- Charts --- */
  buildLineChart(logs);
  buildPieChart(stats);
  buildBarChart(comp);
  buildRegionChart(regions);
  buildDonutChart(costBreak);
  buildTable(logs);
}

/* ============================================================
   CHART BUILDERS
============================================================ */
function buildLineChart(logs){
  var last20=logs.slice(-20);
  setChartVisible("lineChart","lineNoData",last20.length>0);
  if(!last20.length) return;
  lineInst=destroyChart(lineInst);
  var ctx=document.getElementById("lineChart").getContext("2d");
  var grad=ctx.createLinearGradient(0,0,0,240);
  grad.addColorStop(0,"rgba(56,189,248,0.28)");
  grad.addColorStop(0.6,"rgba(56,189,248,0.06)");
  grad.addColorStop(1,"rgba(56,189,248,0.0)");
  lineInst=new Chart(ctx,{
    type:"line",
    data:{
      labels:last20.map(function(r){ return r.timestamp?String(r.timestamp).substring(11,19):""; }),
      datasets:[{
        label:"Data Size (KB)",
        data:last20.map(function(r){ return parseFloat(r.data_size)||0; }),
        borderColor:"#38bdf8", backgroundColor:grad,
        fill:true, tension:0.42,
        pointRadius:3, pointHoverRadius:7,
        pointBackgroundColor:"#38bdf8",
        pointBorderColor:"rgba(56,189,248,0.3)",
        pointHoverBackgroundColor:"#fff",
        borderWidth:2
      }]
    },
    options:{
      responsive:true,
      plugins:{
        legend:{ display:false },
        tooltip: glassTooltip()
      },
      scales:{
        x:{ ticks:{ maxRotation:40, font:{size:9} }, grid:{ color:"rgba(255,255,255,0.04)" } },
        y:{ beginAtZero:true, grid:{ color:"rgba(255,255,255,0.04)" } }
      },
      animation:{ duration:500 }
    }
  });
}

function buildPieChart(stats){
  var hasData=(stats.total_low||0)+(stats.total_high||0)>0;
  setChartVisible("pieChart","pieNoData",hasData);
  if(!hasData) return;
  pieInst=destroyChart(pieInst);
  pieInst=new Chart(document.getElementById("pieChart").getContext("2d"),{
    type:"doughnut",
    data:{
      labels:["LOW","HIGH"],
      datasets:[{
        data:[stats.total_low||0,stats.total_high||0],
        backgroundColor:["rgba(52,211,153,0.8)","rgba(248,113,113,0.8)"],
        borderColor:["#34d399","#f87171"],
        borderWidth:2, hoverOffset:6
      }]
    },
    options:{
      responsive:true,
      plugins:{ legend:{ position:"bottom", labels:{ color:"#a0aec0", padding:14, font:{size:11} } }, tooltip: glassTooltip() },
      animation:{ duration:500 }
    }
  });
}

function buildBarChart(comp){
  var hasData=(comp.total_dynamic_cost||0)+(comp.total_static_cost||0)>0;
  setChartVisible("barChart","barNoData",hasData);
  if(!hasData) return;
  barInst=destroyChart(barInst);
  barInst=new Chart(document.getElementById("barChart").getContext("2d"),{
    type:"bar",
    data:{
      labels:["Dynamic","Static"],
      datasets:[{
        data:[comp.total_dynamic_cost||0,comp.total_static_cost||0],
        backgroundColor:["rgba(52,211,153,0.75)","rgba(248,113,113,0.75)"],
        borderColor:["#34d399","#f87171"],
        borderWidth:1, borderRadius:6, borderSkipped:false
      }]
    },
    options:{
      responsive:true,
      plugins:{ legend:{display:false}, tooltip: glassTooltip() },
      scales:{
        y:{ beginAtZero:true, grid:{ color:"rgba(255,255,255,0.04)" } },
        x:{ grid:{ display:false } }
      },
      animation:{ duration:500 }
    }
  });
}

function buildRegionChart(regions){
  var labels=Object.keys(regions);
  var hasData=labels.some(function(k){ return (regions[k].count||0)>0; });
  setChartVisible("regionBarChart","regionBarNoData",hasData);
  var grid=document.getElementById("regionGrid");
  if(grid) grid.innerHTML=labels.map(function(reg){
    return \'<div class="region-stat-item">\'
      +\'<div class="region-name">\'+reg+\'</div>\'
      +\'<div class="region-count">\''+(regions[reg].count||0)+\' records</div>\'
      +\'<div class="region-cost">$\''+(regions[reg].total_cost||0).toFixed(4)+\'</div>\'
      +\'</div>\';
  }).join("");
  if(!hasData) return;
  regionBarInst=destroyChart(regionBarInst);
  regionBarInst=new Chart(document.getElementById("regionBarChart").getContext("2d"),{
    type:"bar",
    data:{
      labels:labels,
      datasets:[
        { label:"LOW",  data:labels.map(function(k){ return regions[k].low_count||0; }),  backgroundColor:"rgba(52,211,153,0.7)", borderRadius:4 },
        { label:"HIGH", data:labels.map(function(k){ return regions[k].high_count||0; }), backgroundColor:"rgba(248,113,113,0.7)", borderRadius:4 }
      ]
    },
    options:{
      responsive:true,
      plugins:{ legend:{ position:"bottom", labels:{ color:"#a0aec0", padding:14, font:{size:11} } }, tooltip: glassTooltip() },
      scales:{
        x:{ stacked:true, grid:{ display:false } },
        y:{ stacked:true, beginAtZero:true, grid:{ color:"rgba(255,255,255,0.04)" } }
      },
      animation:{ duration:500 }
    }
  });
}

function buildDonutChart(cb){
  var vals=[cb.hot_storage_cost||0,cb.cold_storage_cost||0,cb.scaling_cost||0,cb.sla_penalty_cost||0];
  var hasData=vals.some(function(v){ return v>0; });
  setChartVisible("donutChart","donutNoData",hasData);
  if(!hasData) return;
  donutInst=destroyChart(donutInst);
  donutInst=new Chart(document.getElementById("donutChart").getContext("2d"),{
    type:"doughnut",
    data:{
      labels:["Hot Storage","Cold Storage","Scaling","SLA Penalty"],
      datasets:[{
        data:vals,
        backgroundColor:["rgba(251,146,60,0.8)","rgba(56,189,248,0.8)","rgba(52,211,153,0.8)","rgba(248,113,113,0.8)"],
        borderColor:["#fb923c","#38bdf8","#34d399","#f87171"],
        borderWidth:2, hoverOffset:6
      }]
    },
    options:{
      responsive:true,
      plugins:{
        legend:{ position:"bottom", labels:{ color:"#a0aec0", font:{size:10}, padding:12 } },
        tooltip: glassTooltip()
      },
      animation:{ duration:500 }
    }
  });
}

function buildTable(logs){
  var tbody=document.getElementById("recordsBody");
  if(!tbody) return;
  var last10=logs.slice(-10).reverse();
  if(!last10.length){
    tbody.innerHTML=\'<tr><td colspan="8" style="text-align:center;color:var(--muted);padding:24px">No records yet</td></tr>\';
    return;
  }
  tbody.innerHTML=last10.map(function(r){
    var wl=r.workload==="HIGH"
      ?\'<span class="badge badge-high">HIGH</span>\'
      :\'<span class="badge badge-low">LOW</span>\';
    var an=(String(r.anomaly).toLowerCase()==="true"||r.anomaly===true)
      ?\'<span class="badge badge-anom">YES</span>\'
      :\'<span class="badge badge-ok">NO</span>\';
    var ts=r.timestamp?String(r.timestamp).substring(0,19).replace("T"," "):"--";
    var mdl=r.model_used||"threshold";
    return "<tr><td style=\\"font-weight:600;color:var(--accent)\\">"+(r.device_id||"--")+"</td>"
      +"<td style=\\"font-size:0.77rem;color:var(--muted)\\">"+ts+"</td>"
      +"<td>"+parseFloat(r.data_size||0).toFixed(2)+"</td>"
      +"<td>"+wl+"</td>"
      +"<td style=\\"color:var(--yellow);font-weight:600\\">$"+parseFloat(r.cost||0).toFixed(4)+"</td>"
      +"<td>"+an+"</td>"
      +"<td style=\\"font-size:0.78rem;color:var(--muted)\\">"+(r.region||"--")+"</td>"
      +"<td><span class=\\"model-badge model-"+mdl+"\\">"+mdl+"</span></td></tr>";
  }).join("");
}

/* ============================================================
   INIT
============================================================ */
refresh();
loadEventLog();
loadRegionHealth();
setInterval(refresh, 5000);
setInterval(loadRegionHealth, 8000);
</script>
</body>
</html>'''

dest = pathlib.Path(r'C:\Users\Ankith\OneDrive\Desktop\iot-cloud-storage\backend\templates\dashboard.html')
dest.write_text(HTML, encoding='utf-8')
lines = HTML.count('\n')
print(f"Written: {dest}, lines={lines}")
