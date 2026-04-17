"""Helper: write dashboard.html v6.0"""
import pathlib

HTML = '''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>IoT Cloud Storage Dashboard v6.0</title>
  <link rel="stylesheet" href="/static/style.css"/>
  <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.2/dist/chart.umd.min.js"></script>
  <script src="https://cdn.socket.io/4.7.4/socket.io.min.js"></script>
</head>
<body>

<!-- Anomaly Banner -->
<div id="anomalyBanner" class="anomaly-banner hidden">
  &#9888;&nbsp; High Data Spike Detected &mdash; Anomaly recorded
</div>

<!-- Sidebar -->
<nav class="sidebar" id="sidebar">
  <div class="sidebar-logo">
    <span class="pulse-dot"></span>
    <span>IoT Cloud v6</span>
  </div>
  <ul class="sidebar-nav">
    <li><a href="#overview"       class="nav-link active">&#127760; Overview</a></li>
    <li><a href="#analytics"      class="nav-link">&#128202; Analytics</a></li>
    <li><a href="#infrastructure" class="nav-link">&#128268; Infrastructure</a></li>
    <li><a href="#regions"        class="nav-link">&#127758; Regions</a></li>
    <li><a href="#devops"         class="nav-link">&#128295; DevOps</a></li>
    <li><a href="#reports"        class="nav-link">&#128196; Reports</a></li>
  </ul>
  <div class="sidebar-footer">
    <button class="theme-toggle-btn" onclick="toggleTheme()">&#9728; Theme</button>
  </div>
</nav>

<!-- Main Content -->
<div class="page-wrap">

  <!-- Header -->
  <header>
    <div class="header-left">
      <button class="hamburger" onclick="toggleSidebar()">&#9776;</button>
      <div>
        <h1>IoT Cloud Storage Optimization</h1>
        <p>Scalability-Aware Research Dashboard &mdash; v6.0</p>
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

    <!-- SECTION: Overview -->
    <section id="overview">

      <!-- Stat Cards -->
      <div class="stats-grid">
        <div class="card stat-card" title="Total IoT records processed">
          <div class="stat-label">Total Records</div>
          <div class="stat-value accent" id="totalRecords"><span class="skeleton skel-val">&nbsp;&nbsp;&nbsp;&nbsp;</span></div>
        </div>
        <div class="card stat-card">
          <div class="stat-label">LOW Workload</div>
          <div class="stat-value green" id="lowCount">--</div>
        </div>
        <div class="card stat-card">
          <div class="stat-label">HIGH Workload</div>
          <div class="stat-value red" id="highCount">--</div>
        </div>
        <div class="card stat-card">
          <div class="stat-label">Avg Data Size (KB)</div>
          <div class="stat-value accent" id="avgDataSize">--</div>
        </div>
        <div class="card stat-card">
          <div class="stat-label">Total Cost ($)</div>
          <div class="stat-value yellow" id="totalCost">--</div>
        </div>
      </div>

      <!-- Performance Strip -->
      <div class="perf-section">
        <div class="card perf-card" title="Average API response latency">
          <div class="perf-icon">&#9201;</div>
          <div class="perf-label">Avg Response Time</div>
          <div class="perf-value accent" id="avgResponseTime">-- ms</div>
        </div>
        <div class="card perf-card">
          <div class="perf-icon">&#128225;</div>
          <div class="perf-label">Total API Calls</div>
          <div class="perf-value green" id="totalApiCalls">--</div>
        </div>
        <div class="card perf-card">
          <div class="perf-icon">&#9888;</div>
          <div class="perf-label">Anomaly Rate</div>
          <div class="perf-value red" id="anomalyRate">-- %</div>
        </div>
      </div>

      <!-- Intelligence Grid -->
      <div class="intel-grid">
        <!-- Prediction -->
        <div class="card intel-card">
          <h2>&#128302; Next Expected Workload</h2>
          <div class="pred-size" id="predSize">-- KB</div>
          <div id="predWorkload" class="pred-badge">--</div>
          <div class="intel-note">Moving average &middot; last 5 records</div>
          <div class="intel-note" id="mlStatus" style="margin-top:6px;font-size:0.72rem;color:var(--accent)">ML: loading...</div>
        </div>
        <!-- Storage Gauge -->
        <div class="card intel-card">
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
            <span>&#128230; Archive:</span>
            <span id="archiveCount" class="archive-count">-- records</span>
          </div>
        </div>
        <!-- Cost Savings -->
        <div class="card intel-card">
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
          <div class="savings-row" style="margin-top:8px">
            <span class="savings-label">You Save:</span>
            <span id="savingsAmt" class="savings-amt">$--</span>
            <span id="savingsPct" class="savings-pct">(--)</span>
          </div>
          <div class="opt-score-row">
            <span class="opt-label">Opt Score</span>
            <span id="optScore" class="opt-score-badge opt-red">--%</span>
          </div>
        </div>
      </div><!-- /intel-grid -->

      <!-- SLA + Scaling -->
      <div class="two-col-grid">
        <div class="card">
          <h2>&#128241; SLA Monitoring</h2>
          <div class="sla-grid">
            <div class="sla-item"><span class="sla-label">Total Requests</span><span id="slaTotal" class="sla-val">--</span></div>
            <div class="sla-item"><span class="sla-label">Violations</span><span id="slaViolations" class="sla-val red">--</span></div>
            <div class="sla-item"><span class="sla-label">Compliance</span><span id="slaCompliance" class="sla-val green">--%</span></div>
            <div class="sla-item"><span class="sla-label">SLA Limit</span><span class="sla-val accent">120 ms</span></div>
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
              <div class="tier-label">HOT Tier</div>
              <div class="tier-count" id="hotCount">--</div>
              <div class="tier-kb" id="hotKB">-- KB</div>
              <div class="tier-bar-wrap"><div id="hotBar" class="tier-bar" style="width:60%;background:var(--orange)"></div></div>
            </div>
            <div class="tier-card cold">
              <div class="tier-label">COLD Tier</div>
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
          <div class="intel-note" id="trendSlope">Slope: --</div>
        </div>
      </div>

    </section><!-- /overview -->

    <!-- SECTION: Analytics -->
    <section id="analytics">
      <div class="section-header collapsible" onclick="toggleSection(\'analyticsBody\')">
        <h2>&#128202; Analytics &amp; Charts</h2>
        <span class="collapse-icon" id="analyticsBodyIcon">&#9650;</span>
      </div>
      <div class="collapsible-body" id="analyticsBody">
        <!-- Region Distribution -->
        <div class="card" style="margin-bottom:16px">
          <h2>&#127758; Region Distribution</h2>
          <div class="region-grid" id="regionGrid">
            <div class="region-stat-item skeleton" style="height:60px"></div>
            <div class="region-stat-item skeleton" style="height:60px"></div>
            <div class="region-stat-item skeleton" style="height:60px"></div>
          </div>
          <div class="chart-wrap">
            <p class="chart-no-data" id="regionBarNoData" style="display:none">No data yet</p>
            <canvas id="regionBarChart"></canvas>
          </div>
        </div>
        <!-- Line + Pie -->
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
        <!-- Bar -->
        <div class="card">
          <h2>&#128176; Dynamic vs Static Cost</h2>
          <div class="chart-wrap">
            <p class="chart-no-data" id="barNoData" style="display:none">No data yet</p>
            <canvas id="barChart"></canvas>
          </div>
        </div>
        <!-- Donut + Baseline -->
        <div class="two-col-grid">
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
              <div class="baseline-row baseline-header">
                <span>Metric</span><span>Static</span><span>Dynamic</span>
              </div>
              <div class="baseline-row"><span>Total Cost</span><span id="blStatCost" class="red">$--</span><span id="blDynCost" class="green">$--</span></div>
              <div class="baseline-row"><span>SLA Compliance</span><span id="blStatSla">100%</span><span id="blDynSla" class="green">--%</span></div>
              <div class="baseline-row"><span>Scaling Events</span><span>0</span><span id="blDynScale" class="accent">--</span></div>
              <div class="baseline-row"><span>Carbon (kg)</span><span id="blStatCarbon" class="red">--</span><span id="blDynCarbon" class="green">--</span></div>
              <div class="baseline-row baseline-savings"><span>Efficiency Gain</span><span></span><span id="blEfficiency" class="green">--%</span></div>
            </div>
          </div>
        </div>
      </div><!-- /analyticsBody -->
    </section>

    <!-- SECTION: Infrastructure -->
    <section id="infrastructure">
      <div class="section-header collapsible" onclick="toggleSection(\'infraBody\')">
        <h2>&#128268; Infrastructure &amp; Carbon</h2>
        <span class="collapse-icon" id="infraBodyIcon">&#9650;</span>
      </div>
      <div class="collapsible-body" id="infraBody">
        <div class="two-col-grid">
          <!-- Carbon -->
          <div class="card">
            <h2>&#127807; Carbon Footprint</h2>
            <div class="carbon-grid">
              <div class="carbon-item"><span class="carbon-label">Dynamic CO2</span><span id="carbonDyn" class="carbon-val green">-- kg</span></div>
              <div class="carbon-item"><span class="carbon-label">Static CO2</span><span id="carbonStat" class="carbon-val red">-- kg</span></div>
              <div class="carbon-item"><span class="carbon-label">Saved</span><span id="carbonSaved" class="carbon-val accent">-- kg</span></div>
              <div class="carbon-item"><span class="carbon-label">Green Score</span><span id="greenScore" class="carbon-val">--%</span></div>
            </div>
            <div class="carbon-bar-wrap"><div id="greenBar" class="green-bar" style="width:0%"></div></div>
            <div class="intel-note" id="carbonNote">Calculating...</div>
          </div>
          <!-- DevOps -->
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

    <!-- SECTION: Regions -->
    <section id="regions">
      <div class="section-header collapsible" onclick="toggleSection(\'regionsBody\')">
        <h2>&#127758; Region Health &amp; Failover</h2>
        <span class="collapse-icon" id="regionsBodyIcon">&#9650;</span>
      </div>
      <div class="collapsible-body" id="regionsBody">
        <div class="card">
          <div class="region-health-grid" id="regionHealthGrid"></div>
          <div class="region-fail-controls">
            <select id="failRegionSelect" class="region-select">
              <option value="US-East">US-East</option>
              <option value="Europe">Europe</option>
              <option value="Asia-Pacific">Asia-Pacific</option>
            </select>
            <button class="fail-btn" onclick="simulateFailure(\'fail\')">&#9888; Fail Region</button>
            <button class="recover-btn" onclick="simulateFailure(\'recover\')">&#9989; Recover</button>
          </div>
        </div>
      </div>
    </section>

    <!-- SECTION: Reports -->
    <section id="reports">
      <div class="section-header collapsible" onclick="toggleSection(\'reportsBody\')">
        <h2>&#128196; System Event Log &amp; Reports</h2>
        <span class="collapse-icon" id="reportsBodyIcon">&#9650;</span>
      </div>
      <div class="collapsible-body" id="reportsBody">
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
        <div class="card" style="text-align:center;padding:20px">
          <button class="report-btn" onclick="downloadReport()" style="font-size:1rem;padding:12px 32px">
            &#128196; Download Full PDF Report
          </button>
          <p style="margin-top:10px;color:var(--muted);font-size:0.8rem">Includes all stats, SLA, scaling, last 10 records</p>
        </div>
      </div>
    </section>

  </main>
</div><!-- /page-wrap -->

<script>
// Theme
(function(){var t=localStorage.getItem("theme");if(t==="light")document.body.classList.add("light");})();
function toggleTheme(){document.body.classList.toggle("light");localStorage.setItem("theme",document.body.classList.contains("light")?"light":"dark");}

// Sidebar
function toggleSidebar(){document.getElementById("sidebar").classList.toggle("collapsed");document.querySelector(".page-wrap").classList.toggle("sidebar-collapsed");}

// Collapsible
function toggleSection(id){
  var body=document.getElementById(id),icon=document.getElementById(id+"Icon");
  if(!body)return;
  body.classList.toggle("open");
  if(icon)icon.innerHTML=body.classList.contains("open")?"&#9660;":"&#9650;";
}

// Open all on load
window.addEventListener("DOMContentLoaded",function(){
  ["analyticsBody","infraBody","regionsBody","reportsBody"].forEach(function(id){
    var el=document.getElementById(id),ic=document.getElementById(id+"Icon");
    if(el){el.classList.add("open");if(ic)ic.innerHTML="&#9660;";}
  });
  setTimeout(function(){document.querySelectorAll(".skeleton").forEach(function(s){s.classList.remove("skeleton");});},2000);
});

// Helpers
function setText(id,val){var e=document.getElementById(id);if(e)e.textContent=val;}
function destroyChart(inst){if(inst){inst.destroy();return null;}return null;}
function setChartVisible(canvasId,noDataId,hasData){
  var c=document.getElementById(canvasId),n=document.getElementById(noDataId);
  if(c)c.style.display=hasData?"block":"none";
  if(n)n.style.display=hasData?"none":"block";
}

// Chart instances
var gaugeInst=null,lineInst=null,pieInst=null,barInst=null,regionBarInst=null,donutInst=null;

// SocketIO
var socket=io();
socket.on("connect",function(){var b=document.getElementById("socketBadge");b.className="socket-badge socket-connected";b.textContent="\u25cf WS";});
socket.on("disconnect",function(){var b=document.getElementById("socketBadge");b.className="socket-badge socket-disconnected";});
socket.on("new_data",function(){refresh();});
socket.on("event_log_update",function(entry){prependEventLogEntry(entry);});

// Simulator
var simRunning=true;
function toggleSimulator(){
  var action=simRunning?"stop":"start";
  fetch("/control-simulator",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({action:action})});
  simRunning=!simRunning;
  var btn=document.getElementById("simBtn");
  if(btn){btn.textContent=simRunning?"\u23f9 Stop":"\u25b6 Start";btn.className=simRunning?"sim-btn sim-running":"sim-btn sim-stopped";}
}
function downloadReport(){window.location.href="/generate-report";}

// Region Failure
function simulateFailure(action){
  var region=document.getElementById("failRegionSelect").value;
  fetch("/simulate-region-failure",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({region:region,action:action})})
    .then(function(){setTimeout(loadRegionHealth,500);});
}
function loadRegionHealth(){
  fetch("/region-health").then(function(r){return r.json();}).then(function(data){
    var grid=document.getElementById("regionHealthGrid");
    if(!grid)return;
    grid.innerHTML=Object.entries(data).map(function(kv){
      var reg=kv[0],status=kv[1];
      return \'<div class="rh-item rh-\'+status+\'"><span class="rh-name">\'+reg+\'</span><span class="rh-badge">\'+status.toUpperCase()+\'</span></div>\';
    }).join("");
  }).catch(function(){});
}

// Event Log
var eventCount=0;
function prependEventLogEntry(entry){
  var list=document.getElementById("eventLogList");
  if(!list)return;
  var empty=list.querySelector(".event-log-empty");
  if(empty)empty.remove();
  var li=document.createElement("li");
  li.className="event-item event-"+(entry.color||"muted");
  var ts=entry.timestamp?entry.timestamp.substring(11,19):"";
  li.innerHTML=\'<span class="ev-time">\'+ts+\'</span><span class="ev-type">\'+entry.event_type+\'</span><span class="ev-desc">\'+entry.description+\'</span>\';
  list.insertBefore(li,list.firstChild);
  while(list.children.length>50)list.removeChild(list.lastChild);
  eventCount++;
  setText("eventCountBadge",eventCount);
}
function loadEventLog(){
  fetch("/event-log").then(function(r){return r.json();}).then(function(events){
    var list=document.getElementById("eventLogList");
    if(!list||!events.length)return;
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

// Main Refresh
function refresh(){
  Promise.all([
    fetch("/stats").then(function(r){return r.json();}),
    fetch("/comparison").then(function(r){return r.json();}),
    fetch("/health").then(function(r){return r.json();}),
    fetch("/prediction").then(function(r){return r.json();}),
    fetch("/utilization").then(function(r){return r.json();}),
    fetch("/performance").then(function(r){return r.json();}),
    fetch("/scaling-status").then(function(r){return r.json();}),
    fetch("/sla-status").then(function(r){return r.json();}),
    fetch("/region-stats").then(function(r){return r.json();}),
    fetch("/storage-tiering").then(function(r){return r.json();}),
    fetch("/trend").then(function(r){return r.json();}),
    fetch("/devops").then(function(r){return r.json();}),
    fetch("/carbon").then(function(r){return r.json();}),
    fetch("/baseline-comparison").then(function(r){return r.json();}),
    fetch("/cost-breakdown").then(function(r){return r.json();}),
    fetch("/ml-status").then(function(r){return r.json();}),
    fetch("/logs").then(function(r){return r.json();})
  ]).then(function(res){
    updateAll(res[0],res[1],res[2],res[3],res[4],res[5],res[6],res[7],
              res[8],res[9],res[10],res[11],res[12],res[13],res[14],res[15],res[16]);
    loadRegionHealth();
  }).catch(function(e){console.error("Refresh error:",e);});
}

function updateAll(stats,comp,health,pred,util,perf,scaling,sla,regions,tiering,trend,devops,carbon,baseline,costBreak,ml,logs){
  // Stat cards
  setText("totalRecords",stats.total_records||0);
  setText("lowCount",stats.total_low||0);
  setText("highCount",stats.total_high||0);
  setText("avgDataSize",stats.average_data_size||0);
  setText("totalCost","$"+(stats.total_cost||0));
  setText("dynamicThreshold",(stats.dynamic_threshold||0)+" KB");
  // Perf
  setText("avgResponseTime",(perf.avg_response_time_ms||0)+" ms");
  setText("totalApiCalls",perf.total_api_calls||0);
  setText("anomalyRate",(perf.anomaly_rate_pct||0)+"%");
  // Anomaly banner
  var anom=logs.some(function(r){return String(r.anomaly).toLowerCase()==="true"||r.anomaly===true;});
  document.getElementById("anomalyBanner").classList.toggle("hidden",!anom);
  // Health
  var hb=document.getElementById("healthBadge");
  if(hb){hb.textContent=health.status;hb.className="health-badge health-"+health.color;}
  // Prediction
  setText("predSize",pred.predicted_data_size!==null&&pred.predicted_data_size!==undefined?pred.predicted_data_size+" KB":"--");
  var pb=document.getElementById("predWorkload");
  if(pb){pb.textContent=pred.predicted_workload;pb.className="pred-badge badge-"+(pred.predicted_workload==="HIGH"?"high":"low");}
  // ML
  setText("mlStatus",ml.model_trained?"ML: "+ml.model_type+" ("+ml.training_samples+" samples)":"ML: threshold rule (need "+ml.min_samples+" samples)");
  // Gauge
  var util_pct=util.utilization_percentage||0;
  gaugeInst=destroyChart(gaugeInst);
  var gctx=document.getElementById("gaugeChart").getContext("2d");
  gaugeInst=new Chart(gctx,{type:"doughnut",data:{datasets:[{data:[util_pct,100-util_pct],backgroundColor:["#4fc3f7","rgba(255,255,255,0.05)"],borderWidth:0,circumference:180,rotation:270}]},options:{cutout:"75%",plugins:{legend:{display:false},tooltip:{enabled:false}},animation:{duration:600}}});
  setText("gaugeValue",util_pct+"%");
  var gs=document.getElementById("gaugeStatus");
  if(gs){gs.textContent=util.utilization_status;gs.style.color="var(--"+util.utilization_color+")";}
  setText("rawUsed",(util.raw_storage_used||0)+" KB");
  setText("effUsed",(util.active_storage_used||0)+" KB");
  setText("archiveCount",(util.archive_record_count||0)+" records");
  // Costs
  setText("dynCost","$"+(comp.total_dynamic_cost||0));
  setText("statCost","$"+(comp.total_static_cost||0));
  setText("savingsAmt","$"+(comp.savings_amount||0));
  setText("savingsPct","("+(comp.savings_percentage||0)+"%)");
  var ob=document.getElementById("optScore");
  if(ob){ob.textContent=(comp.optimization_score||0)+"%";ob.className="opt-score-badge opt-"+(comp.optimization_color||"red");}
  // SLA
  setText("slaTotal",sla.total_requests||0);
  setText("slaViolations",sla.sla_violations||0);
  setText("slaCompliance",(sla.sla_compliance_pct||100)+"%");
  var slb=document.getElementById("slaBar");
  if(slb){var p2=sla.sla_compliance_pct||100;slb.style.width=p2+"%";slb.style.background=p2>=95?"var(--green)":p2>=80?"var(--yellow)":"var(--red)";}
  // Scaling
  setText("nodeCount",scaling.node_count||2);
  var nb=document.getElementById("nodeBar");
  if(nb){nb.innerHTML="";for(var i=0;i<10;i++){var d=document.createElement("div");d.className="node-dot"+(i<(scaling.node_count||2)?" active":"");nb.appendChild(d);}}
  var sl2=document.getElementById("scalingLog");
  if(sl2){var evts=scaling.scaling_events_log||[];sl2.innerHTML=evts.length?evts.slice(-5).reverse().map(function(e){return \'<div class="scale-event"><span class="ev-time">\'+(e.timestamp?e.timestamp.substring(11,19):"")+\'</span> <span class="\'+(e.action==="scale-up"?"green":"yellow")+'">'+e.action+\'</span> &rarr; \'+e.nodes_after+\' nodes</div>\';}).join(""):"No scaling events yet.";}
  // Tiering
  var total_kb=(tiering.hot_storage_kb||0)+(tiering.cold_storage_kb||0);
  setText("hotCount",tiering.hot_record_count||0);
  setText("hotKB",(tiering.hot_storage_kb||0)+" KB");
  setText("coldCount",tiering.cold_record_count||0);
  setText("coldKB",(tiering.cold_storage_kb||0)+" KB");
  var hb2=document.getElementById("hotBar"),cb2=document.getElementById("coldBar");
  if(hb2&&total_kb>0)hb2.style.width=Math.round((tiering.hot_storage_kb/total_kb)*100)+"%";
  if(cb2&&total_kb>0)cb2.style.width=Math.round((tiering.cold_storage_kb/total_kb)*100)+"%";
  // Trend
  var arrows={"rising":"&#8593;","falling":"&#8595;","stable":"&#8594;"};
  var tColors={"rising":"var(--red)","falling":"var(--green)","stable":"var(--accent)"};
  var ta=document.getElementById("trendArrow");
  if(ta){ta.innerHTML=arrows[trend.trend_direction]||"&#8594;";ta.style.color=tColors[trend.trend_direction]||"var(--accent)";}
  setText("trendDir",trend.trend_direction||"stable");
  setText("trendStr",trend.trend_strength||"--");
  setText("trendSlope","Slope: "+(trend.slope||0));
  // DevOps
  setText("devopsRps",devops.rps||0);
  setText("devopsMs",(devops.avg_processing_ms||0)+" ms");
  setText("devopsErr",(devops.error_rate_pct||0)+"%");
  setText("devopsHealth",devops.health_score||0);
  var dbar=document.getElementById("devopsBar");
  if(dbar){var hs=devops.health_score||0;dbar.style.width=hs+"%";dbar.style.background=devops.health_color==="green"?"var(--green)":devops.health_color==="yellow"?"var(--yellow)":"var(--red)";}
  // Carbon
  setText("carbonDyn",(carbon.dynamic_carbon_kg||0).toFixed(4)+" kg");
  setText("carbonStat",(carbon.static_carbon_kg||0).toFixed(4)+" kg");
  setText("carbonSaved",(carbon.saved_carbon_kg||0).toFixed(4)+" kg");
  var gs2=document.getElementById("greenScore");
  if(gs2){gs2.textContent=(carbon.green_score_pct||0)+"%";gs2.style.color="var(--%s)".replace("%s",carbon.green_color||"accent");}
  var gbar=document.getElementById("greenBar");
  if(gbar){gbar.style.width=Math.min(100,carbon.green_score_pct||0)+"%";gbar.style.background=carbon.green_color==="green"?"var(--green)":carbon.green_color==="yellow"?"var(--yellow)":"var(--red)";}
  setText("carbonNote","Active Nodes: "+(carbon.active_nodes||0)+" | Total Data: "+(carbon.total_data_kb||0).toFixed(0)+" KB");
  // Baseline
  var bs=baseline.static||{},bd=baseline.dynamic||{};
  setText("blStatCost","$"+(bs.total_cost||0));
  setText("blDynCost","$"+(bd.total_cost||0));
  setText("blStatSla",(bs.sla_compliance||100)+"%");
  setText("blDynSla",(bd.sla_compliance||0)+"%");
  setText("blDynScale",bd.scaling_events||0);
  setText("blStatCarbon",(bs.carbon_kg||0).toFixed(4));
  setText("blDynCarbon",(bd.carbon_kg||0).toFixed(4));
  setText("blEfficiency",(bd.efficiency_pct||0)+"%");
  // Charts
  buildLineChart(logs);
  buildPieChart(stats);
  buildBarChart(comp);
  buildRegionChart(regions);
  buildDonutChart(costBreak);
  // Table
  buildTable(logs);
}

function buildLineChart(logs){
  var last20=logs.slice(-20);
  setChartVisible("lineChart","lineNoData",last20.length>0);
  if(!last20.length)return;
  lineInst=destroyChart(lineInst);
  var ctx=document.getElementById("lineChart").getContext("2d");
  var grad=ctx.createLinearGradient(0,0,0,200);
  grad.addColorStop(0,"rgba(79,195,247,0.35)");
  grad.addColorStop(1,"rgba(79,195,247,0.0)");
  lineInst=new Chart(ctx,{type:"line",data:{labels:last20.map(function(r){return r.timestamp?String(r.timestamp).substring(11,19):"";}),datasets:[{label:"Data Size (KB)",data:last20.map(function(r){return parseFloat(r.data_size)||0;}),borderColor:"#4fc3f7",backgroundColor:grad,fill:true,tension:0.4,pointRadius:3,pointHoverRadius:6}]},options:{responsive:true,plugins:{legend:{display:false}},scales:{x:{ticks:{maxRotation:45,font:{size:9}}},y:{beginAtZero:true}},animation:{duration:400}}});
}
function buildPieChart(stats){
  var hasData=(stats.total_low||0)+(stats.total_high||0)>0;
  setChartVisible("pieChart","pieNoData",hasData);
  if(!hasData)return;
  pieInst=destroyChart(pieInst);
  pieInst=new Chart(document.getElementById("pieChart").getContext("2d"),{type:"doughnut",data:{labels:["LOW","HIGH"],datasets:[{data:[stats.total_low||0,stats.total_high||0],backgroundColor:["#43a047","#e53935"],borderWidth:2,borderColor:"#151821"}]},options:{responsive:true,plugins:{legend:{position:"bottom",labels:{color:"#c8d0e0"}}},animation:{duration:400}}});
}
function buildBarChart(comp){
  var hasData=(comp.total_dynamic_cost||0)+(comp.total_static_cost||0)>0;
  setChartVisible("barChart","barNoData",hasData);
  if(!hasData)return;
  barInst=destroyChart(barInst);
  barInst=new Chart(document.getElementById("barChart").getContext("2d"),{type:"bar",data:{labels:["Dynamic","Static"],datasets:[{data:[comp.total_dynamic_cost||0,comp.total_static_cost||0],backgroundColor:["rgba(67,160,71,0.8)","rgba(229,57,53,0.8)"],borderColor:["#43a047","#e53935"],borderWidth:1}]},options:{responsive:true,plugins:{legend:{display:false}},scales:{y:{beginAtZero:true}},animation:{duration:400}}});
}
function buildRegionChart(regions){
  var labels=Object.keys(regions);
  var hasData=labels.some(function(k){return (regions[k].count||0)>0;});
  setChartVisible("regionBarChart","regionBarNoData",hasData);
  var grid=document.getElementById("regionGrid");
  if(grid)grid.innerHTML=labels.map(function(reg){return \'<div class="region-stat-item"><div class="region-name">\'+reg+\'</div><div class="region-count">\'+(regions[reg].count||0)+\' records</div><div class="region-cost accent">$\'+(regions[reg].total_cost||0).toFixed(4)+\'</div></div>\';}).join("");
  if(!hasData)return;
  regionBarInst=destroyChart(regionBarInst);
  regionBarInst=new Chart(document.getElementById("regionBarChart").getContext("2d"),{type:"bar",data:{labels:labels,datasets:[{label:"LOW",data:labels.map(function(k){return regions[k].low_count||0;}),backgroundColor:"rgba(67,160,71,0.75)"},{label:"HIGH",data:labels.map(function(k){return regions[k].high_count||0;}),backgroundColor:"rgba(229,57,53,0.75)"}]},options:{responsive:true,plugins:{legend:{position:"bottom",labels:{color:"#c8d0e0"}}},scales:{x:{stacked:true},y:{stacked:true,beginAtZero:true}},animation:{duration:400}}});
}
function buildDonutChart(cb){
  var vals=[cb.hot_storage_cost||0,cb.cold_storage_cost||0,cb.scaling_cost||0,cb.sla_penalty_cost||0];
  var hasData=vals.some(function(v){return v>0;});
  setChartVisible("donutChart","donutNoData",hasData);
  if(!hasData)return;
  donutInst=destroyChart(donutInst);
  donutInst=new Chart(document.getElementById("donutChart").getContext("2d"),{type:"doughnut",data:{labels:["Hot Storage","Cold Storage","Scaling","SLA Penalty"],datasets:[{data:vals,backgroundColor:["#fb8c00","#4fc3f7","#43a047","#e53935"],borderWidth:2,borderColor:"#151821"}]},options:{responsive:true,plugins:{legend:{position:"bottom",labels:{color:"#c8d0e0",font:{size:10}}}},animation:{duration:400}}});
}
function buildTable(logs){
  var tbody=document.getElementById("recordsBody");
  if(!tbody)return;
  var last10=logs.slice(-10).reverse();
  if(!last10.length){tbody.innerHTML=\'<tr><td colspan="8" style="text-align:center;color:var(--muted)">No records yet</td></tr>\';return;}
  tbody.innerHTML=last10.map(function(r){
    var wl=r.workload==="HIGH"?\'<span class="badge-high">HIGH</span>\':\'<span class="badge-low">LOW</span>\';
    var an=(String(r.anomaly).toLowerCase()==="true"||r.anomaly===true)?\'<span class="badge-anom">YES</span>\':\'<span class="badge-ok">NO</span>\';
    var ts=r.timestamp?String(r.timestamp).substring(0,19).replace("T"," "):"--";
    var mdl=r.model_used||"threshold";
    return "<tr><td>"+(r.device_id||"--")+"</td><td>"+ts+"</td><td>"+parseFloat(r.data_size||0).toFixed(2)+"</td><td>"+wl+"</td><td>$"+parseFloat(r.cost||0).toFixed(4)+"</td><td>"+an+"</td><td>"+(r.region||"--")+"</td><td><span class=\\"model-badge model-"+mdl+"\\">"+mdl+"</span></td></tr>";
  }).join("");
}

// Init
refresh();
loadEventLog();
loadRegionHealth();
setInterval(refresh,5000);
setInterval(loadRegionHealth,8000);
</script>
</body>
</html>'''

dest = pathlib.Path(r'C:\Users\Ankith\OneDrive\Desktop\iot-cloud-storage\backend\templates\dashboard.html')
dest.write_text(HTML, encoding='utf-8')
print(f"Written: {dest}, lines={HTML.count(chr(10))}")
