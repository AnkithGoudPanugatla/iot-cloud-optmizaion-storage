"""
Scalability-Aware Cloud Storage Optimization for Dynamic IoT Workloads
Flask Backend - app.py  v6.0  Research Edition

New in v6.0 (all v5.0 features preserved):
  - System Event Log  (/event-log)  -- scrollable timeline, 50 events
  - Region Failure Simulation (/simulate-region-failure, /region-health)
  - Carbon Footprint Simulation (/carbon)
  - Baseline vs Optimised Comparison (/baseline-comparison)
  - DevOps Monitoring Panel (/devops) -- RPS, error rate, health score
  - ML workload classifier (scikit-learn LogisticRegression, /ml-status)
  - Detailed Cost Breakdown (/cost-breakdown)
  - All previous v5.0 routes unchanged
"""

import csv
import io
import json
import os
import random
import threading
import time
from collections import deque
from datetime import datetime

import requests
from flask import Flask, jsonify, render_template, request, send_file
from flask_socketio import SocketIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (HRFlowable, Paragraph, SimpleDocTemplate,
                                 Spacer, Table, TableStyle)

from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

app = Flask(__name__)
app.config["SECRET_KEY"] = "iot-secret-v6"
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")

RECEIVE_DATA_URL     = "http://127.0.0.1:5000/receive-data"
DEFAULT_THRESHOLD_KB = 500
COST_RATE_LOW        = 0.02
COST_RATE_HIGH       = 0.05
COST_RATE_STATIC     = 0.05
ANOMALY_THRESHOLD_KB = 950
SYSTEM_CAPACITY_KB   = 100_000
ACTIVE_WINDOW        = 100
SIMULATOR_INTERVAL   = 3
COMPRESS_LOW         = 0.30
COMPRESS_HIGH        = 0.10
COLD_THRESHOLD       = 60
SLA_LIMIT_MS         = 120.0
SCALING_HIGH_UP      = 70.0
SCALING_HIGH_DOWN    = 40.0
MIN_NODES            = 1
MAX_NODES            = 10
REGIONS              = ["US-East", "Europe", "Asia-Pacific"]

CARBON_PER_NODE_HOUR  = 0.05
CARBON_PER_KB_DYNAMIC = 0.00002
CARBON_PER_KB_STATIC  = 0.00005

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FILE = os.path.join(BASE_DIR, "metadata_log.csv")

CSV_HEADERS = ["device_id", "timestamp", "data_size",
               "workload", "storage_type", "cost", "anomaly", "region"]

_cache_lock = threading.Lock()
_log_cache  = []


def _init_cache():
    global _log_cache
    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, "w", newline="") as f:
            csv.writer(f).writerow(CSV_HEADERS)
        _log_cache = []
        return
    try:
        with open(LOG_FILE, "r", newline="") as f:
            _log_cache = list(csv.DictReader(f))
    except Exception:
        _log_cache = []


_init_cache()

_simulator_active = threading.Event()
_simulator_active.set()

_perf_lock       = threading.Lock()
_api_call_count  = 0
_response_times  = []
_sla_violations  = 0
_error_count     = 0
_rps_window      = deque(maxlen=60)

_scaling_lock       = threading.Lock()
_node_count         = 2
_scaling_events_log = []

_event_log_lock = threading.Lock()
_event_log      = deque(maxlen=50)

EVENT_TYPES = {
    "DATA_RECEIVED"  : "accent",
    "ANOMALY"        : "red",
    "SCALE_UP"       : "green",
    "SCALE_DOWN"     : "yellow",
    "SLA_VIOLATION"  : "orange",
    "REGION_FAILOVER": "purple",
    "TIER_MIGRATION" : "blue",
    "ML_PREDICT"     : "teal",
}


def push_event(event_type, description):
    entry = {
        "timestamp"  : datetime.now().isoformat(),
        "event_type" : event_type,
        "color"      : EVENT_TYPES.get(event_type, "muted"),
        "description": description
    }
    with _event_log_lock:
        _event_log.appendleft(entry)
    socketio.emit("event_log_update", entry)


_region_health_lock = threading.Lock()
_region_health      = {r: "online" for r in REGIONS}

_ml_lock    = threading.Lock()
_ml_model   = None
_ml_scaler  = None
_ml_trained = False
_ml_samples = 0


def _train_ml_model():
    global _ml_model, _ml_scaler, _ml_trained, _ml_samples
    rows = get_logs()
    if len(rows) < 20:
        return
    X, y = [], []
    thresh = get_dynamic_threshold()
    for r in rows:
        try:
            X.append([float(r["data_size"]), thresh])
            y.append(1 if r.get("workload") == "HIGH" else 0)
        except Exception:
            continue
    if len(set(y)) < 2:
        return
    with _ml_lock:
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        model = LogisticRegression(max_iter=200)
        model.fit(X_scaled, y)
        _ml_model   = model
        _ml_scaler  = scaler
        _ml_trained = True
        _ml_samples = len(rows)


def ml_predict(data_size):
    with _ml_lock:
        trained = _ml_trained
        model   = _ml_model
        scaler  = _ml_scaler
    if not trained or model is None:
        thresh = get_dynamic_threshold()
        label  = "HIGH" if data_size >= thresh else "LOW"
        return label, None, "threshold"
    thresh   = get_dynamic_threshold()
    X_in     = scaler.transform([[data_size, thresh]])
    pred     = model.predict(X_in)[0]
    proba    = model.predict_proba(X_in)[0]
    label    = "HIGH" if pred == 1 else "LOW"
    confidence = round(float(max(proba)) * 100, 1)
    return label, confidence, "ML"


def get_logs():
    with _cache_lock:
        return list(_log_cache)


def append_log(row):
    with _cache_lock:
        _log_cache.append(row)
    with open(LOG_FILE, "a", newline="") as f:
        csv.writer(f).writerow([row.get(k, "") for k in CSV_HEADERS])


def get_dynamic_threshold():
    rows = get_logs()
    if len(rows) < 10:
        return DEFAULT_THRESHOLD_KB
    return round(sum(float(r["data_size"]) for r in rows[-10:]) / 10, 2)


def calculate_cost(data_size, workload):
    rate = COST_RATE_LOW if workload == "LOW" else COST_RATE_HIGH
    return round(data_size * rate, 4)


def compression_rate(workload):
    return COMPRESS_LOW if workload == "LOW" else COMPRESS_HIGH


def effective_size(data_size, workload):
    return round(data_size * (1 - compression_rate(workload)), 4)


def is_anomaly(data_size):
    return data_size > ANOMALY_THRESHOLD_KB


def _record_response(elapsed_ms, is_error=False):
    global _api_call_count, _response_times, _sla_violations, _error_count
    now = time.time()
    with _perf_lock:
        _api_call_count += 1
        _response_times.append(elapsed_ms)
        if len(_response_times) > 200:
            _response_times = _response_times[-200:]
        _rps_window.append(now)
        if elapsed_ms > SLA_LIMIT_MS:
            _sla_violations += 1
            push_event("SLA_VIOLATION",
                       f"Response {elapsed_ms:.0f}ms exceeded {SLA_LIMIT_MS:.0f}ms limit")
        if is_error:
            _error_count += 1


def _run_autoscaling():
    global _node_count
    rows       = get_logs()
    total      = len(rows)
    if total == 0:
        return
    high_count = sum(1 for r in rows if r.get("workload") == "HIGH")
    high_pct   = high_count / total * 100
    with _scaling_lock:
        if high_pct > SCALING_HIGH_UP and _node_count < MAX_NODES:
            _node_count += 1
            push_event("SCALE_UP",
                       f"Scaled to {_node_count} nodes (HIGH={high_pct:.1f}%)")
            _scaling_events_log.append({
                "timestamp"  : datetime.now().isoformat(),
                "action"     : "scale-up",
                "nodes_after": _node_count,
                "reason"     : f"HIGH%={high_pct:.1f}"
            })
        elif high_pct < SCALING_HIGH_DOWN and _node_count > MIN_NODES:
            _node_count -= 1
            push_event("SCALE_DOWN",
                       f"Scaled to {_node_count} nodes (HIGH={high_pct:.1f}%)")
            _scaling_events_log.append({
                "timestamp"  : datetime.now().isoformat(),
                "action"     : "scale-down",
                "nodes_after": _node_count,
                "reason"     : f"HIGH%={high_pct:.1f}"
            })
        if len(_scaling_events_log) > 50:
            _scaling_events_log.pop(0)


def _linear_regression_slope(values):
    n = len(values)
    if n < 2:
        return 0.0
    xs     = list(range(n))
    x_mean = (n - 1) / 2
    y_mean = sum(values) / n
    num = sum((xs[i] - x_mean) * (values[i] - y_mean) for i in range(n))
    den = sum((xs[i] - x_mean) ** 2 for i in range(n))
    return round(num / den, 4) if den else 0.0


def _get_rps():
    now = time.time()
    with _perf_lock:
        recent = [t for t in _rps_window if now - t <= 10.0]
    return round(len(recent) / 10.0, 2)


@app.route("/", methods=["GET"])
def dashboard():
    return render_template("dashboard.html")


@app.route("/status", methods=["GET"])
def system_status():
    with _scaling_lock:
        nodes = _node_count
    return jsonify({
        "status"   : "online",
        "system"   : "Scalability-Aware Cloud Storage Optimization",
        "version"  : "6.0",
        "simulator": "running" if _simulator_active.is_set() else "stopped",
        "nodes"    : nodes
    }), 200


@app.route("/receive-data", methods=["POST"])
def receive_data():
    _t_start = time.time()
    payload  = request.get_json(silent=True)
    if not payload:
        return jsonify({"error": "Request body must be valid JSON."}), 400

    device_id = payload.get("device_id")
    data_size = payload.get("data_size")
    timestamp = payload.get("timestamp")

    missing = [k for k, v in {"device_id": device_id,
                               "data_size": data_size,
                               "timestamp": timestamp}.items() if v is None]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400
    if not isinstance(data_size, (int, float)) or data_size < 0:
        return jsonify({"error": "'data_size' must be non-negative."}), 400

    with _region_health_lock:
        health_snap = dict(_region_health)
    dev_idx = sum(ord(c) for c in str(device_id)) % len(REGIONS)
    region  = REGIONS[dev_idx]
    if health_snap.get(region) == "offline":
        for alt in REGIONS:
            if health_snap.get(alt) != "offline":
                push_event("REGION_FAILOVER",
                           f"{device_id} re-routed {region} -> {alt}")
                region = alt
                break

    threshold = get_dynamic_threshold()
    workload, confidence, model_used = ml_predict(data_size)
    storage_type = ("Scalable Cloud Storage" if workload == "HIGH"
                    else "Normal Cloud Storage")
    cost    = calculate_cost(data_size, workload)
    anomaly = is_anomaly(data_size)

    simulated_rt = round(random.uniform(50, 140), 2)
    elapsed_ms   = round((time.time() - _t_start) * 1000 + simulated_rt, 2)
    _record_response(elapsed_ms)

    row = {
        "device_id"   : device_id,
        "timestamp"   : timestamp,
        "data_size"   : data_size,
        "workload"    : workload,
        "storage_type": storage_type,
        "cost"        : cost,
        "anomaly"     : anomaly,
        "region"      : region
    }
    append_log(row)
    _run_autoscaling()

    push_event("DATA_RECEIVED",
               f"{device_id} | {data_size} KB | {workload} | {region}")
    if anomaly:
        push_event("ANOMALY",
                   f"Spike: {device_id} sent {data_size} KB")

    all_rows = get_logs()
    if len(all_rows) == COLD_THRESHOLD + 1:
        push_event("TIER_MIGRATION",
                   f"Records past {COLD_THRESHOLD} moved to cold storage")
    if len(all_rows) % 20 == 0:
        threading.Thread(target=_train_ml_model, daemon=True).start()

    response_body = {
        **row,
        "threshold" : threshold,
        "model_used": model_used,
        "confidence": confidence
    }
    socketio.emit("new_data", response_body)
    return jsonify(response_body), 200


@app.route("/logs", methods=["GET"])
def api_logs():
    return jsonify(get_logs()), 200


@app.route("/dashboard-data", methods=["GET"])
def dashboard_data():
    """Single aggregated endpoint for all KPI cards."""
    rows          = get_logs()
    total_records = len(rows)
    total_low     = sum(1 for r in rows if r.get("workload") == "LOW")
    total_high    = sum(1 for r in rows if r.get("workload") == "HIGH")
    total_cost    = round(sum(float(r.get("cost", 0)) for r in rows), 4)
    avg_data_size = (
        round(sum(float(r.get("data_size", 0)) for r in rows) / total_records, 2)
        if total_records else 0.0
    )
    total_static = round(
        sum(float(r.get("data_size", 0)) * COST_RATE_STATIC for r in rows), 4
    )
    savings = round(total_static - total_cost, 4)
    with _perf_lock:
        calls = _api_call_count
        times = list(_response_times)
    avg_rt     = round(sum(times) / len(times), 1) if times else 0.0
    anom_count = sum(1 for r in rows if str(r.get("anomaly", "")).lower() in ("true", "1"))
    anom_rate  = round(anom_count / total_records * 100, 2) if total_records else 0.0
    return jsonify({
        "total_records"   : total_records,
        "low_workload"    : total_low,
        "high_workload"   : total_high,
        "avg_data_size"   : avg_data_size,
        "total_cost"      : total_cost,
        "dynamic_cost"    : total_cost,
        "static_cost"     : total_static,
        "cost_savings"    : savings,
        "avg_response_time": avg_rt,
        "api_calls"       : calls,
        "anomaly_rate"    : anom_rate,
        "dynamic_threshold": get_dynamic_threshold()
    }), 200


@app.route("/stats", methods=["GET"])
def get_stats():
    rows          = get_logs()
    total_records = len(rows)
    total_low     = sum(1 for r in rows if r.get("workload") == "LOW")
    total_high    = sum(1 for r in rows if r.get("workload") == "HIGH")
    total_cost    = round(sum(float(r.get("cost", 0)) for r in rows), 4)
    avg_data_size = (
        round(sum(float(r.get("data_size", 0)) for r in rows) / total_records, 2)
        if total_records else 0.0
    )
    return jsonify({
        "total_records"    : total_records,
        "total_low"        : total_low,
        "total_high"       : total_high,
        "average_data_size": avg_data_size,
        "total_cost"       : total_cost,
        "dynamic_threshold": get_dynamic_threshold()
    }), 200


@app.route("/comparison", methods=["GET"])
def get_comparison():
    rows          = get_logs()
    total_dynamic = round(sum(float(r.get("cost", 0)) for r in rows), 4)
    total_static  = round(
        sum(float(r.get("data_size", 0)) * COST_RATE_STATIC for r in rows), 4
    )
    savings     = round(total_static - total_dynamic, 4)
    savings_pct = round(savings / total_static * 100, 2) if total_static else 0.0
    opt_score   = savings_pct
    opt_color   = "green" if opt_score >= 10 else ("yellow" if opt_score >= 5 else "red")
    return jsonify({
        "total_dynamic_cost" : total_dynamic,
        "total_static_cost"  : total_static,
        "savings_amount"     : savings,
        "savings_percentage" : savings_pct,
        "optimization_score" : opt_score,
        "optimization_color" : opt_color
    }), 200


@app.route("/health", methods=["GET"])
def get_health():
    rows       = get_logs()
    total      = len(rows)
    high_count = sum(1 for r in rows if r.get("workload") == "HIGH")
    high_pct   = round(high_count / total * 100, 2) if total else 0.0
    if high_pct < 40:
        status, color = "System Stable", "green"
    elif high_pct <= 70:
        status, color = "Moderate Load", "yellow"
    else:
        status, color = "Critical Load", "red"
    return jsonify({"status": status, "high_percentage": high_pct, "color": color}), 200


@app.route("/prediction", methods=["GET"])
def get_prediction():
    rows = get_logs()
    if len(rows) < 5:
        return jsonify({"predicted_data_size": None,
                        "predicted_workload": "Insufficient data"}), 200
    last5    = rows[-5:]
    avg_size = round(sum(float(r["data_size"]) for r in last5) / 5, 2)
    thresh   = get_dynamic_threshold()
    pred_wl  = "HIGH" if avg_size >= thresh else "LOW"
    return jsonify({"predicted_data_size": avg_size,
                    "predicted_workload": pred_wl}), 200


@app.route("/utilization", methods=["GET"])
def get_utilization():
    rows        = get_logs()
    active_rows = rows[-ACTIVE_WINDOW:] if len(rows) >= ACTIVE_WINDOW else rows
    archive_rows = rows[:-ACTIVE_WINDOW] if len(rows) > ACTIVE_WINDOW else []
    raw_used = round(sum(float(r.get("data_size", 0)) for r in active_rows), 2)
    eff_used = round(
        sum(effective_size(float(r.get("data_size", 0)), r.get("workload", "HIGH"))
            for r in active_rows), 2
    )
    archive_count = len(archive_rows)
    util_pct      = round(eff_used / SYSTEM_CAPACITY_KB * 100, 2)
    if util_pct >= 98:
        util_color, util_status = "red",    "Critical"
    elif util_pct >= 90:
        util_color, util_status = "orange", "Warning"
    else:
        util_color, util_status = "green",  "Normal"
    return jsonify({
        "raw_storage_used"      : raw_used,
        "active_storage_used"   : eff_used,
        "archive_record_count"  : archive_count,
        "capacity_kb"           : SYSTEM_CAPACITY_KB,
        "utilization_percentage": util_pct,
        "utilization_color"     : util_color,
        "utilization_status"    : util_status
    }), 200


@app.route("/performance", methods=["GET"])
def get_performance():
    with _perf_lock:
        calls = _api_call_count
        times = list(_response_times)
    avg_rt     = round(sum(times) / len(times), 1) if times else round(random.uniform(50, 150), 1)
    rows       = get_logs()
    total      = len(rows)
    anom_count = sum(1 for r in rows if str(r.get("anomaly", "")).lower() in ("true", "1"))
    anom_rate  = round(anom_count / total * 100, 2) if total else 0.0
    return jsonify({
        "avg_response_time_ms": avg_rt,
        "total_api_calls"     : calls,
        "anomaly_rate_pct"    : anom_rate
    }), 200


@app.route("/control-simulator", methods=["POST"])
def control_simulator():
    body   = request.get_json(silent=True) or {}
    action = body.get("action", "").lower()
    if action == "start":
        _simulator_active.set()
        return jsonify({"simulator": "running"}), 200
    elif action == "stop":
        _simulator_active.clear()
        return jsonify({"simulator": "stopped"}), 200
    return jsonify({"error": "action must be 'start' or 'stop'"}), 400


@app.route("/scaling-status", methods=["GET"])
def scaling_status():
    rows       = get_logs()
    total      = len(rows)
    high_count = sum(1 for r in rows if r.get("workload") == "HIGH")
    high_pct   = round(high_count / total * 100, 2) if total else 0.0
    with _scaling_lock:
        nodes  = _node_count
        events = list(_scaling_events_log[-10:])
    return jsonify({
        "node_count"        : nodes,
        "high_pct"          : high_pct,
        "scaling_events_log": events
    }), 200


@app.route("/sla-status", methods=["GET"])
def sla_status():
    with _perf_lock:
        calls      = _api_call_count
        times      = list(_response_times)
        violations = _sla_violations
    avg_rt     = round(sum(times) / len(times), 1) if times else 0.0
    compliance = round((1 - violations / calls) * 100, 2) if calls else 100.0
    return jsonify({
        "total_requests"      : calls,
        "sla_violations"      : violations,
        "sla_compliance_pct"  : compliance,
        "avg_response_time_ms": avg_rt,
        "sla_limit_ms"        : SLA_LIMIT_MS
    }), 200


@app.route("/region-stats", methods=["GET"])
def region_stats():
    rows   = get_logs()
    result = {}
    for reg in REGIONS:
        subset = [r for r in rows if r.get("region") == reg]
        result[reg] = {
            "count"     : len(subset),
            "low_count" : sum(1 for r in subset if r.get("workload") == "LOW"),
            "high_count": sum(1 for r in subset if r.get("workload") == "HIGH"),
            "total_cost": round(sum(float(r.get("cost", 0)) for r in subset), 4)
        }
    return jsonify(result), 200


@app.route("/storage-tiering", methods=["GET"])
def storage_tiering():
    rows = get_logs()
    hot  = rows[-COLD_THRESHOLD:] if len(rows) >= COLD_THRESHOLD else rows
    cold = rows[:-COLD_THRESHOLD] if len(rows) > COLD_THRESHOLD else []
    return jsonify({
        "hot_record_count" : len(hot),
        "cold_record_count": len(cold),
        "hot_storage_kb"   : round(sum(float(r.get("data_size", 0)) for r in hot), 2),
        "cold_storage_kb"  : round(sum(float(r.get("data_size", 0)) for r in cold), 2),
        "total_storage_kb" : round(sum(float(r.get("data_size", 0)) for r in rows), 2)
    }), 200


@app.route("/trend", methods=["GET"])
def get_trend():
    rows = get_logs()
    if len(rows) < 2:
        return jsonify({"trend_direction": "stable",
                        "trend_strength": "weak", "slope": 0.0}), 200
    values = [float(r.get("data_size", 0)) for r in rows[-10:]]
    slope  = _linear_regression_slope(values)
    if slope > 5:
        direction, strength = "rising",  "strong"
    elif slope > 1:
        direction, strength = "rising",  "moderate"
    elif slope > 0:
        direction, strength = "rising",  "weak"
    elif slope < -5:
        direction, strength = "falling", "strong"
    elif slope < -1:
        direction, strength = "falling", "moderate"
    elif slope < 0:
        direction, strength = "falling", "weak"
    else:
        direction, strength = "stable",  "weak"
    return jsonify({"trend_direction": direction,
                    "trend_strength": strength, "slope": slope}), 200


@app.route("/generate-report", methods=["GET"])
def generate_report():
    rows       = get_logs()
    total      = len(rows)
    total_low  = sum(1 for r in rows if r.get("workload") == "LOW")
    total_high = sum(1 for r in rows if r.get("workload") == "HIGH")
    total_cost = round(sum(float(r.get("cost", 0)) for r in rows), 4)
    anom_count = sum(1 for r in rows if str(r.get("anomaly", "")).lower() in ("true","1"))
    threshold  = get_dynamic_threshold()
    with _perf_lock:
        calls      = _api_call_count
        times      = list(_response_times)
        violations = _sla_violations
    avg_rt     = round(sum(times)/len(times), 1) if times else 0.0
    compliance = round((1-violations/calls)*100, 2) if calls else 100.0
    with _scaling_lock:
        nodes = _node_count
    buf  = io.BytesIO()
    doc  = SimpleDocTemplate(buf, pagesize=A4,
                              leftMargin=2*cm, rightMargin=2*cm,
                              topMargin=2*cm, bottomMargin=2*cm)
    styles     = getSampleStyleSheet()
    title_style = ParagraphStyle("title", parent=styles["Title"],
                                  textColor=colors.HexColor("#1565C0"), spaceAfter=6)
    h2_style   = ParagraphStyle("h2", parent=styles["Heading2"],
                                  textColor=colors.HexColor("#0D47A1"),
                                  spaceBefore=12, spaceAfter=4)
    body_style = styles["BodyText"]
    story      = []
    story.append(Paragraph("IoT Cloud Storage Optimization Report v6.0", title_style))
    story.append(Paragraph(
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", body_style))
    story.append(HRFlowable(width="100%", thickness=1,
                             color=colors.HexColor("#1565C0"), spaceAfter=10))
    summary_data = [
        ["Metric", "Value"],
        ["Total Records", str(total)],
        ["LOW / HIGH Workload", f"{total_low} / {total_high}"],
        ["Anomalies Detected", str(anom_count)],
        ["Dynamic Threshold", f"{threshold} KB"],
        ["Total Dynamic Cost", f"${total_cost}"],
        ["Avg Response Time", f"{avg_rt} ms"],
        ["SLA Compliance", f"{compliance}%"],
        ["Active Nodes", str(nodes)],
    ]
    t = Table(summary_data, colWidths=[9*cm, 7*cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1565C0")),
        ("TEXTCOLOR",  (0,0), (-1,0), colors.white),
        ("FONTNAME",   (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",   (0,0), (-1,-1), 10),
        ("ROWBACKGROUNDS", (0,1), (-1,-1),
         [colors.HexColor("#EEF2FF"), colors.white]),
        ("GRID",       (0,0), (-1,-1), 0.5, colors.HexColor("#BBDEFB")),
        ("LEFTPADDING",  (0,0), (-1,-1), 8),
        ("RIGHTPADDING", (0,0), (-1,-1), 8),
        ("TOPPADDING",   (0,0), (-1,-1), 5),
        ("BOTTOMPADDING",(0,0), (-1,-1), 5),
    ]))
    story.append(Paragraph("Summary Statistics", h2_style))
    story.append(t)
    story.append(Spacer(1, 0.4*cm))
    story.append(Paragraph("Recent Records (Last 10)", h2_style))
    rec_data = [["Device","Timestamp","Size (KB)","Workload","Cost ($)","Region"]]
    for r in rows[-10:][::-1]:
        rec_data.append([
            str(r.get("device_id","")),
            str(r.get("timestamp",""))[:19].replace("T"," "),
            f"{float(r.get('data_size',0)):.2f}",
            str(r.get("workload","")),
            f"${float(r.get('cost',0)):.4f}",
            str(r.get("region",""))
        ])
    rt = Table(rec_data, colWidths=[3.5*cm,4.5*cm,2.5*cm,2.5*cm,2.5*cm,2.5*cm])
    rt.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#0D47A1")),
        ("TEXTCOLOR", (0,0),(-1,0),colors.white),
        ("FONTNAME",  (0,0),(-1,0),"Helvetica-Bold"),
        ("FONTSIZE",  (0,0),(-1,-1),8),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.HexColor("#E8EAF6"),colors.white]),
        ("GRID",      (0,0),(-1,-1),0.4,colors.HexColor("#C5CAE9")),
        ("LEFTPADDING",(0,0),(-1,-1),5),
        ("TOPPADDING",(0,0),(-1,-1),4),
        ("BOTTOMPADDING",(0,0),(-1,-1),4),
    ]))
    story.append(rt)
    story.append(Spacer(1, 0.3*cm))
    story.append(HRFlowable(width="100%",thickness=0.5,color=colors.grey,spaceAfter=4))
    story.append(Paragraph(
        "End of Report -- IoT Cloud Storage Optimization System v6.0",
        ParagraphStyle("footer", parent=body_style,
                       textColor=colors.grey, fontSize=8)))
    doc.build(story)
    buf.seek(0)
    filename = f"iot_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    return send_file(buf, as_attachment=True,
                     download_name=filename, mimetype="application/pdf")


# ----- v6.0 NEW ROUTES -------------------------------------------------------

@app.route("/event-log", methods=["GET"])
def event_log():
    with _event_log_lock:
        events = list(_event_log)
    return jsonify(events), 200


@app.route("/region-health", methods=["GET"])
def region_health():
    with _region_health_lock:
        health = dict(_region_health)
    return jsonify(health), 200


@app.route("/simulate-region-failure", methods=["POST"])
def simulate_region_failure():
    body   = request.get_json(silent=True) or {}
    reg    = body.get("region")
    action = body.get("action", "fail").lower()
    if reg not in REGIONS:
        return jsonify({"error": f"Unknown region. Choose from {REGIONS}"}), 400
    with _region_health_lock:
        if action == "fail":
            _region_health[reg] = "offline"
            push_event("REGION_FAILOVER",
                       f"Region {reg} OFFLINE -- traffic rerouting active")
        else:
            _region_health[reg] = "online"
            push_event("REGION_FAILOVER",
                       f"Region {reg} RECOVERED -- traffic restored")
    return jsonify({"region": reg, "status": _region_health[reg]}), 200


@app.route("/carbon", methods=["GET"])
def carbon_footprint():
    rows     = get_logs()
    total_kb = sum(float(r.get("data_size", 0)) for r in rows)
    with _scaling_lock:
        nodes = _node_count
    hours          = max(len(rows) * SIMULATOR_INTERVAL / 3600, 0.001)
    node_carbon    = round(nodes * hours * CARBON_PER_NODE_HOUR, 6)
    dynamic_carbon = round(total_kb * CARBON_PER_KB_DYNAMIC + node_carbon, 6)
    static_carbon  = round(total_kb * CARBON_PER_KB_STATIC, 6)
    saved_carbon   = round(static_carbon - dynamic_carbon, 6)
    green_score    = round(saved_carbon / static_carbon * 100, 2) if static_carbon else 0.0
    green_color    = "green" if green_score >= 40 else ("yellow" if green_score >= 20 else "red")
    return jsonify({
        "dynamic_carbon_kg": dynamic_carbon,
        "static_carbon_kg" : static_carbon,
        "saved_carbon_kg"  : saved_carbon,
        "green_score_pct"  : green_score,
        "green_color"      : green_color,
        "active_nodes"     : nodes,
        "total_data_kb"    : round(total_kb, 2)
    }), 200


@app.route("/baseline-comparison", methods=["GET"])
def baseline_comparison():
    rows       = get_logs()
    total      = len(rows)
    high_count = sum(1 for r in rows if r.get("workload") == "HIGH")
    dyn_cost   = round(sum(float(r.get("cost", 0)) for r in rows), 4)
    stat_cost  = round(sum(float(r.get("data_size", 0)) * COST_RATE_STATIC for r in rows), 4)
    savings    = round(stat_cost - dyn_cost, 4)
    efficiency = round(savings / stat_cost * 100, 2) if stat_cost else 0.0
    with _perf_lock:
        calls      = _api_call_count
        violations = _sla_violations
    sla_ok     = round((1 - violations / calls) * 100, 2) if calls else 100.0
    with _scaling_lock:
        scaling_events = len(_scaling_events_log)
        nodes = _node_count
    total_kb    = sum(float(r.get("data_size", 0)) for r in rows)
    hours       = max(total * SIMULATOR_INTERVAL / 3600, 0.001)
    dyn_carbon  = round(total_kb * CARBON_PER_KB_DYNAMIC + nodes * hours * CARBON_PER_NODE_HOUR, 6)
    stat_carbon = round(total_kb * CARBON_PER_KB_STATIC, 6)
    return jsonify({
        "static": {
            "model"         : "Static Baseline",
            "total_cost"    : stat_cost,
            "sla_compliance": 100.0,
            "scaling_events": 0,
            "carbon_kg"     : stat_carbon,
            "efficiency_pct": 0.0
        },
        "dynamic": {
            "model"         : "Dynamic Optimised",
            "total_cost"    : dyn_cost,
            "sla_compliance": sla_ok,
            "scaling_events": scaling_events,
            "carbon_kg"     : dyn_carbon,
            "efficiency_pct": efficiency
        },
        "savings": {
            "cost_savings"   : savings,
            "efficiency_gain": efficiency,
            "carbon_saved"   : round(stat_carbon - dyn_carbon, 6)
        }
    }), 200


@app.route("/devops", methods=["GET"])
def devops_metrics():
    with _perf_lock:
        calls  = _api_call_count
        times  = list(_response_times)
        errors = _error_count
        viols  = _sla_violations
    rps       = _get_rps()
    avg_rt    = round(sum(times) / len(times), 1) if times else 0.0
    err_rate  = round(errors / calls * 100, 2) if calls else 0.0
    sla_ok    = round((1 - viols / calls) * 100, 2) if calls else 100.0
    rt_score  = max(0, 100 - max(0, avg_rt - 50) * 0.5)
    health_score = round((sla_ok * 0.5 + rt_score * 0.3 + (100 - err_rate) * 0.2), 1)
    health_color = "green" if health_score >= 80 else ("yellow" if health_score >= 60 else "red")
    return jsonify({
        "rps"              : rps,
        "avg_processing_ms": avg_rt,
        "error_rate_pct"   : err_rate,
        "health_score"     : health_score,
        "health_color"     : health_color,
        "total_requests"   : calls
    }), 200


@app.route("/cost-breakdown", methods=["GET"])
def cost_breakdown():
    rows = get_logs()
    hot  = rows[-COLD_THRESHOLD:] if len(rows) >= COLD_THRESHOLD else rows
    cold = rows[:-COLD_THRESHOLD] if len(rows) > COLD_THRESHOLD else []
    hot_cost  = round(sum(float(r.get("cost", 0)) for r in hot), 4)
    cold_cost = round(sum(float(r.get("cost", 0)) * 0.5 for r in cold), 4)
    with _scaling_lock:
        scaling_events = len(_scaling_events_log)
    scaling_cost = round(scaling_events * 0.50, 4)
    with _perf_lock:
        violations = _sla_violations
    sla_penalty  = round(violations * 1.00, 4)
    region_costs = {}
    for reg in REGIONS:
        subset = [r for r in rows if r.get("region") == reg]
        region_costs[reg] = round(sum(float(r.get("cost", 0)) for r in subset), 4)
    total = round(hot_cost + cold_cost + scaling_cost + sla_penalty, 4)
    return jsonify({
        "hot_storage_cost" : hot_cost,
        "cold_storage_cost": cold_cost,
        "scaling_cost"     : scaling_cost,
        "sla_penalty_cost" : sla_penalty,
        "region_costs"     : region_costs,
        "total_cost"       : total
    }), 200


@app.route("/ml-status", methods=["GET"])
def ml_status():
    with _ml_lock:
        trained  = _ml_trained
        samples  = _ml_samples
    return jsonify({
        "model_trained"   : trained,
        "training_samples": samples,
        "model_type"      : "LogisticRegression" if trained else "threshold-rule",
        "min_samples"     : 20
    }), 200


# ---------------------------------------------------------------------------
# Self-Adaptive Schema-Agnostic Upload Engine
# ---------------------------------------------------------------------------

# Datetime format strings used for timestamp column detection (no extra deps)
_DT_FMTS = [
    "%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M:%S.%f",
    "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M:%S.%f",
    "%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%Y/%m/%d", "%d-%m-%Y",
]

def _try_parse_dt(s):
    """Return True if s can be parsed as a datetime with any known format."""
    for fmt in _DT_FMTS:
        try:
            datetime.strptime(s, fmt)
            return True
        except ValueError:
            pass
    return False


def _auto_detect_schema(rows_raw):
    """
    Scan up to 200 rows and classify every column automatically.

    Rules:
      numeric_col   – column with ≥60% parseable floats; pick highest average
                      (largest average → most likely to be a meaningful IoT 'data size')
      timestamp_col – column with ≥60% parseable datetimes (non-numeric cols only)
      workload_col  – categorical column whose unique values ⊆ {HIGH, LOW, ...}
      region_col    – categorical column with ≤20 unique values (not workload)
      device_col    – high-cardinality string column (likely an ID)
      metadata_cols – everything else; stored verbatim in record["metadata"]

    Returns dict or None if rows_raw is empty.
    Hard rule: at least one numeric column is required.
    """
    if not rows_raw:
        return None

    sample   = rows_raw[:200]
    all_keys = list(rows_raw[0].keys())
    n        = len(sample)

    numeric_stats    = {}   # col -> {"avg": float, "variance": float}
    timestamp_scores = {}   # col -> int (count of successful parses)
    cat_uniques      = {}   # col -> set of normalised unique non-empty values

    for col in all_keys:
        vals     = [str(r.get(col, "") or "").strip() for r in sample]
        nonempty = [v for v in vals if v]
        if not nonempty:
            continue

        # ── numeric detection ──────────────────────────────────────────────
        nums = []
        for v in nonempty:
            try:
                nums.append(float(v))
            except ValueError:
                pass
        if len(nums) / len(nonempty) >= 0.6 and nums:
            avg = sum(nums) / len(nums)
            var = (sum((x - avg) ** 2 for x in nums) / len(nums)
                   if len(nums) > 1 else 0.0)
            numeric_stats[col] = {"avg": avg, "variance": var}

        # ── timestamp detection (skip numeric-dominant cols) ───────────────
        if col not in numeric_stats:
            ok = sum(1 for v in nonempty[:50] if _try_parse_dt(v))
            if ok / max(len(nonempty[:50]), 1) >= 0.6:
                timestamp_scores[col] = ok

        # ── categorical tracking ──────────────────────────────────────────
        cat_uniques[col] = set(v.upper() for v in nonempty if v)

    # ── best numeric column: highest average ───────────────────────────────
    all_nums_list = sorted(numeric_stats,
                           key=lambda c: numeric_stats[c]["avg"], reverse=True)
    numeric_col = all_nums_list[0] if all_nums_list else None

    # ── best timestamp column (exclude numeric cols) ───────────────────────
    ts_cands = [(c, s) for c, s in timestamp_scores.items()
                if c not in numeric_stats]
    timestamp_col = max(ts_cands, key=lambda x: x[1])[0] if ts_cands else None

    # ── workload / region / device from categorical cols ──────────────────
    _WORKLOAD_VALS = {"HIGH", "LOW", "H", "L", "HIGH_WORKLOAD", "LOW_WORKLOAD",
                      "1", "0", "TRUE", "FALSE"}
    workload_col = None
    region_col   = None
    device_col   = None

    for col, uniq in cat_uniques.items():
        if col in numeric_stats or col == timestamp_col:
            continue
        clean = {v for v in uniq if v}
        if not clean:
            continue
        if clean <= _WORKLOAD_VALS and workload_col is None:
            workload_col = col
        elif len(clean) <= 20 and region_col is None and col != workload_col:
            region_col = col
        elif len(clean) > 20 and device_col is None:
            device_col = col

    # ── device_id fallback: any string col not already assigned ───────────
    if device_col is None:
        used = {numeric_col, timestamp_col, workload_col, region_col}
        for col in all_keys:
            if col not in used and col not in numeric_stats:
                device_col = col
                break

    # ── metadata: every column not assigned a primary role ────────────────
    used = set(filter(None, [numeric_col, timestamp_col,
                              workload_col, region_col, device_col]))
    extra_nums    = [c for c in all_nums_list[1:] if c not in used]
    metadata_cols = ([c for c in all_keys if c not in used]
                     + [c for c in extra_nums if c not in used])
    # deduplicate preserving order
    seen = set(); metadata_cols_dedup = []
    for c in metadata_cols:
        if c not in seen:
            seen.add(c); metadata_cols_dedup.append(c)

    return {
        "numeric_col"  : numeric_col,
        "timestamp_col": timestamp_col,
        "workload_col" : workload_col,
        "region_col"   : region_col,
        "device_col"   : device_col,
        "all_nums"     : all_nums_list,
        "all_cats"     : [c for c in cat_uniques
                          if c not in numeric_stats and c != timestamp_col],
        "metadata_cols": metadata_cols_dedup,
    }


def _process_autodetect_record(raw, schema, idx):
    """
    Map one raw row to the internal IoT record format using auto-detected schema.
    Reuses ml_predict, calculate_cost, is_anomaly.
    Returns (row_dict, error_str|None).
    """
    def _val(col):
        return str(raw.get(col, "") or "").strip() if col else ""

    # ── data_size (hard requirement) ───────────────────────────────────────
    ds_raw = _val(schema["numeric_col"])
    try:
        data_size = float(ds_raw)
        if data_size < 0:
            raise ValueError("negative")
    except (TypeError, ValueError):
        col_name = schema["numeric_col"] or "?"
        return None, (f"row {idx}: no valid numeric in column '{col_name}' "
                      f"(got '{ds_raw}')")

    # ── device_id ─────────────────────────────────────────────────────────
    device_id = _val(schema["device_col"]) or f"device_{idx:05d}"

    # ── timestamp ─────────────────────────────────────────────────────────
    ts_raw = _val(schema["timestamp_col"])
    if ts_raw:
        parsed_ts = None
        for fmt in _DT_FMTS:
            try:
                parsed_ts = datetime.strptime(ts_raw, fmt).isoformat()
                break
            except ValueError:
                pass
        timestamp = parsed_ts or datetime.now().isoformat()
    else:
        timestamp = datetime.now().isoformat()

    # ── region ────────────────────────────────────────────────────────────
    region_raw = _val(schema["region_col"])
    if region_raw in REGIONS:
        region = region_raw
    elif region_raw:
        region = REGIONS[sum(ord(c) for c in region_raw) % len(REGIONS)]
    else:
        region = random.choice(REGIONS)

    # region failover
    with _region_health_lock:
        health_snap = dict(_region_health)
    if health_snap.get(region) == "offline":
        for alt in REGIONS:
            if health_snap.get(alt) != "offline":
                push_event("REGION_FAILOVER",
                           f"[Upload] {device_id} re-routed {region} → {alt}")
                region = alt
                break

    # ── workload ──────────────────────────────────────────────────────────
    wl_raw = _val(schema["workload_col"]).upper()
    if wl_raw in ("HIGH", "H", "HIGH_WORKLOAD", "1", "TRUE"):
        workload = "HIGH"; model_used = "provided"
    elif wl_raw in ("LOW", "L", "LOW_WORKLOAD", "0", "FALSE"):
        workload = "LOW";  model_used = "provided"
    else:
        workload, _, model_used = ml_predict(data_size)
        model_used = f"upload-{model_used}"

    # ── metadata: remaining cols ──────────────────────────────────────────
    used_cols = set(filter(None, [schema["numeric_col"], schema["timestamp_col"],
                                   schema["workload_col"], schema["region_col"],
                                   schema["device_col"]]))
    metadata = {k: raw[k] for k in raw if k not in used_cols
                and raw.get(k) is not None and str(raw.get(k, "")).strip()}

    storage_type = ("Scalable Cloud Storage" if workload == "HIGH"
                    else "Normal Cloud Storage")
    cost    = calculate_cost(data_size, workload)
    anomaly = is_anomaly(data_size)

    row = {
        "device_id"   : device_id,
        "timestamp"   : timestamp,
        "data_size"   : data_size,
        "workload"    : workload,
        "storage_type": storage_type,
        "cost"        : cost,
        "anomaly"     : anomaly,
        "region"      : region,
        "model_used"  : model_used,
    }
    if metadata:
        row["metadata"] = metadata
    return row, None


@app.route("/upload-iot-data", methods=["POST"])
def upload_iot_data():
    t_start = time.time()

    if "file" not in request.files:
        return jsonify({"error": "No file attached. Send multipart/form-data with key 'file'."}), 400

    upload_file = request.files["file"]
    filename    = upload_file.filename.lower().strip()
    mode        = request.form.get("mode", "append")   # "append" | "replace"

    # ── read & decode ──────────────────────────────────────────────────────
    try:
        raw_bytes = upload_file.read()
        raw_text  = raw_bytes.decode("utf-8", errors="replace")
    except Exception as exc:
        return jsonify({"error": f"Cannot read file: {exc}"}), 400

    # ── parse ──────────────────────────────────────────────────────────────
    rows_raw = []
    if filename.endswith(".json"):
        try:
            parsed   = json.loads(raw_text)
            rows_raw = parsed if isinstance(parsed, list) else [parsed]
        except json.JSONDecodeError as exc:
            return jsonify({"error": f"Invalid JSON: {exc}"}), 400
    elif filename.endswith(".csv"):
        try:
            reader   = csv.DictReader(io.StringIO(raw_text))
            rows_raw = [dict(r) for r in reader]
        except Exception as exc:
            return jsonify({"error": f"Invalid CSV: {exc}"}), 400
    else:
        return jsonify({"error": "Unsupported file type. Use .csv or .json"}), 400

    if not rows_raw:
        return jsonify({"error": "File contains no data rows"}), 400

    # ── auto-detect schema ─────────────────────────────────────────────────
    schema = _auto_detect_schema(rows_raw)
    if not schema or not schema["numeric_col"]:
        return jsonify({
            "error": ("No numeric column found. At least one column must contain "
                      "numeric values (e.g. sensor readings, payload sizes).")
        }), 400

    print(f"[Upload] Schema detected → numeric='{schema['numeric_col']}' "
          f"ts='{schema['timestamp_col']}' workload='{schema['workload_col']}' "
          f"region='{schema['region_col']}' device='{schema['device_col']}'")

    # ── replace mode ───────────────────────────────────────────────────────
    if mode == "replace":
        with _cache_lock:
            _log_cache.clear()
        with open(LOG_FILE, "w", newline="") as cf:
            csv.writer(cf).writerow(CSV_HEADERS)
        push_event("DATA_RECEIVED", "Upload: existing data cleared (replace mode)")

    # ── process rows ───────────────────────────────────────────────────────
    processed    = 0
    anomalies    = 0
    skipped      = 0
    invalid_rows = []

    for i, raw_row in enumerate(rows_raw):
        if not any(str(v).strip() for v in raw_row.values()):
            continue  # skip completely blank rows
        row, err = _process_autodetect_record(raw_row, schema, i + 1)
        if err:
            skipped += 1
            invalid_rows.append({"row": i + 1, "reason": err})
            continue

        append_log(row)
        _record_response(round(random.uniform(40, 120), 2))
        push_event("DATA_RECEIVED",
                   f"[Upload] {row['device_id']} | {row['data_size']} KB "
                   f"| {row['workload']} | {row['region']}")
        if row["anomaly"]:
            anomalies += 1
            push_event("ANOMALY",
                       f"[Upload] Spike: {row['device_id']} "
                       f"sent {row['data_size']} KB")
        processed += 1

    # ── post-processing ────────────────────────────────────────────────────
    if processed > 0:
        _run_autoscaling()
        threading.Thread(target=_train_ml_model, daemon=True).start()
        socketio.emit("new_data", {"upload": True, "count": processed})

    elapsed_ms = round((time.time() - t_start) * 1000, 1)
    return jsonify({
        "status"            : "success",
        "records_processed" : processed,
        "anomalies_detected": anomalies,
        "records_skipped"   : skipped,
        "invalid_rows"      : invalid_rows[:10],
        "processing_time_ms": elapsed_ms,
        "mode"              : mode,
        "detection_info"    : {
            "numeric_col"   : schema["numeric_col"],
            "timestamp_col" : schema["timestamp_col"],
            "workload_col"  : schema["workload_col"],
            "region_col"    : schema["region_col"],
            "device_col"    : schema["device_col"],
            "all_numeric"   : schema["all_nums"],
            "all_categorical": schema["all_cats"],
            "metadata_cols" : schema["metadata_cols"],
        },
    }), 200


@app.route("/clear-all-data", methods=["POST"])
def clear_all_data():
    """Wipe the in-memory cache and CSV log file."""
    with _cache_lock:
        _log_cache.clear()
    with open(LOG_FILE, "w", newline="") as f:
        csv.writer(f).writerow(CSV_HEADERS)
    push_event("DATA_RECEIVED", "All data cleared by user request")
    socketio.emit("new_data", {"cleared": True})
    return jsonify({"status": "cleared", "message": "All records deleted."}), 200


# ---------------------------------------------------------------------------
# Background Simulator
# ---------------------------------------------------------------------------

def iot_simulator():
    time.sleep(2)
    print("[Simulator] IoT data simulator started (v6.0).")
    while True:
        if not _simulator_active.is_set():
            time.sleep(1)
            continue
        payload = {
            "device_id": f"sensor_{random.randint(1, 5)}",
            "data_size": round(random.uniform(100, 1000), 2),
            "timestamp": datetime.now().isoformat()
        }
        try:
            res = requests.post(RECEIVE_DATA_URL, json=payload, timeout=5)
            d   = res.json()
            print(f"[Sim] {d.get('device_id'):<10} {d.get('data_size'):>8.2f} KB  "
                  f"{d.get('workload'):<5}  {d.get('region'):<14}  "
                  f"${d.get('cost',0):>8.4f}  model={d.get('model_used','?')}")
        except Exception as exc:
            print(f"[Sim] Error: {exc}")
        time.sleep(SIMULATOR_INTERVAL)


if __name__ == "__main__":
    threading.Thread(target=iot_simulator, daemon=True).start()
    socketio.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "5000")),
                 debug=False, use_reloader=False)