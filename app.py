import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random
import time

# ── Try importing serial ──────────────────────────────────────────────────────
try:
    import serial
    import serial.tools.list_ports
    SERIAL_AVAILABLE = True
except ImportError:
    SERIAL_AVAILABLE = False

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Air Quality Monitoring System",
    page_icon="🌬️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .stApp { background-color: #1a1a2e; }
    section[data-testid="stSidebar"] { background-color: #16213e; }
    section[data-testid="stSidebar"] * { color: #fff !important; }
    header[data-testid="stHeader"] { background: transparent; }

    div[data-testid="metric-container"] {
        background: #ffffff; border-radius: 16px;
        padding: 16px 20px; box-shadow: 0 1px 6px rgba(0,0,0,0.12);
    }
    div[data-testid="metric-container"] label { color: #333 !important; font-size: 13px !important; font-weight: 600 !important; }
    div[data-testid="metric-container"] div[data-testid="stMetricValue"] { color: #1a1a2e !important; font-size: 32px !important; }

    .white-card {
        background: #ffffff; border-radius: 16px;
        padding: 20px 22px; box-shadow: 0 2px 8px rgba(0,0,0,0.10); margin-bottom: 12px;
    }
    .white-card h4 { color: #111; margin: 0 0 10px 0; font-size: 15px; font-weight: 600; }

    .dash-card {
        background: #ffffff; border-radius: 16px;
        padding: 20px 22px; box-shadow: 0 2px 8px rgba(0,0,0,0.10);
        margin-bottom: 12px; min-height: 130px;
        display: flex; flex-direction: column; justify-content: space-between;
    }
    .card-label { color: #111 !important; font-size: 13px; margin-bottom: 6px; font-weight: 600; }
    .card-sub   { color: #555 !important; font-size: 13px; margin-top: 4px; }

    .badge { display: inline-block; padding: 4px 14px; border-radius: 20px; font-size: 13px; font-weight: 500; }
    .badge-good   { background:#e8f5e9; color:#2e7d32; }
    .badge-mod    { background:#fffbeb; color:#92400e; }
    .badge-warn   { background:#fff7ed; color:#9a3412; }
    .badge-bad    { background:#fef2f2; color:#991b1b; }
    .badge-haz    { background:#fff1f2; color:#9f1239; }
    .badge-blue   { background:#e3f2fd; color:#1976d2; }
    .badge-danger { background:#ffebee; color:#c62828; }
    .badge-alert  { background:#fff3e0; color:#e65100; }

    .alert-banner-red   { background:#fff5f5; border:1px solid #fecaca; border-radius:16px; padding:16px 20px; margin-bottom:12px; }
    .alert-banner-green { background:#f0fdf4; border:1px solid #bbf7d0; border-radius:16px; padding:16px 20px; margin-bottom:12px; }
    .alert-card { border-left:4px solid; border-radius:0 16px 16px 0; padding:16px 20px; margin-bottom:12px; }

    .page-title { color:#fff !important; font-size:36px; font-weight:800; margin-bottom:20px; letter-spacing:-0.5px; }

    .footer-bar {
        background:#2d2d44; border-radius:12px; padding:10px 20px;
        display:flex; justify-content:space-between; margin-top:16px; font-size:12px;
    }

    .dot-green  { width:10px;height:10px;border-radius:50%;background:#22c55e;display:inline-block;margin-right:6px; }
    .dot-red    { width:10px;height:10px;border-radius:50%;background:#ef4444;display:inline-block;margin-right:6px; }
    .dot-yellow { width:10px;height:10px;border-radius:50%;background:#f59e0b;display:inline-block;margin-right:6px; }

    .ai-card { background:#fff; border-radius:16px; padding:16px 20px; box-shadow:0 1px 6px rgba(0,0,0,0.08); margin-bottom:12px; }
    .ai-top-card { border-top:4px solid; border-radius:16px; padding:16px 20px; background:#fff; box-shadow:0 1px 6px rgba(0,0,0,0.08); }

    .section-title { color:#111; font-size:17px; font-weight:700; margin:0 0 10px 0; padding:0; }

    .settings-row { display:flex; justify-content:space-between; align-items:center; padding:14px 0; border-bottom:1px solid #f0f0f0; }
    .settings-val { font-weight:600; color:#333; background:#f1f5f9; padding:4px 14px; border-radius:6px; font-size:14px; }

    div[data-testid="stSidebarNav"] { display:none; }
    .stRadio label { color: rgba(255,255,255,0.85) !important; font-size:14px !important; }
    .stRadio div[role="radiogroup"] { gap:2px; }

    div[data-testid="stPlotlyChart"] { margin-top: -10px; }
    div[data-testid="stPlotlyChart"] > div { border-radius: 16px; overflow: hidden; }

    .conn-banner-ok  { background:#f0fdf4; border:1px solid #bbf7d0; border-radius:12px; padding:10px 16px; margin-bottom:10px; color:#166534; font-size:13px; font-weight:600; }
    .conn-banner-err { background:#fff5f5; border:1px solid #fecaca; border-radius:12px; padding:10px 16px; margin-bottom:10px; color:#c62828; font-size:13px; font-weight:600; }
    .conn-banner-sim { background:#fffbeb; border:1px solid #fde68a; border-radius:12px; padding:10px 16px; margin-bottom:10px; color:#92400e; font-size:13px; font-weight:600; }

    .graph-spacer { height: 20px; }

    .led-indicator { width:32px; height:32px; border-radius:50%; display:inline-block; margin-right:10px; vertical-align:middle; }
    .led-ind-green { background:#22c55e; box-shadow:0 0 16px 5px #22c55e99; }
    .led-ind-white { background:#e0e7ff; box-shadow:0 0 16px 5px #a5b4fc99; border:2px solid #bbb; }
    .led-ind-red   { background:#ef4444; box-shadow:0 0 16px 5px #ef444499; }
    .led-ind-off   { background:#555; border:2px solid #888; }
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# CONSTANTS
# ══════════════════════════════════════════════════════════════════════════════

BAUD_RATE          = 115200
READ_INTERVAL      = 2
FORCE_RESEND_SECS  = 8
BUZZER_AUTO_OFF_SECS = 2         # ← Buzzer stops after this many seconds
SKIP_PREFIXES      = ("WARMING", "READY", "#", "DEBUG", "AIR", "//")

GAS_GOOD_MAX = 400
GAS_MOD_MAX  = 700
AQI_GOOD_MAX = 100
AQI_MOD_MAX  = 200


# ══════════════════════════════════════════════════════════════════════════════
# SERIAL HELPERS
# ══════════════════════════════════════════════════════════════════════════════

def find_esp32_port():
    if not SERIAL_AVAILABLE:
        return None
    ports = serial.tools.list_ports.comports()
    keywords = ["CH340", "CP210", "USB", "ESP32", "UART", "Silicon"]
    for p in ports:
        desc = (p.description or "") + (p.manufacturer or "")
        if any(k.lower() in desc.lower() for k in keywords):
            return p.device
    if ports:
        return ports[0].device
    return None


def open_serial(port):
    if not SERIAL_AVAILABLE or not port:
        return None
    try:
        ser = serial.Serial(port, BAUD_RATE, timeout=3)
        time.sleep(2)
        ser.flushInput()
        return ser
    except Exception as e:
        st.session_state.serial_error = str(e)
        return None


def get_serial_connection(port):
    ser = st.session_state.get("serial_obj")
    if ser and ser.is_open and ser.port == port:
        return ser
    if ser:
        try:
            ser.close()
        except Exception:
            pass
    new_ser = open_serial(port)
    st.session_state.serial_obj = new_ser
    return new_ser


def read_from_esp32(port):
    if not SERIAL_AVAILABLE or not port:
        return None
    try:
        ser = get_serial_connection(port)
        if ser is None or not ser.is_open:
            st.session_state.serial_error = f"Cannot open {port}"
            return None

        for _ in range(20):
            raw  = ser.readline()
            line = raw.decode("utf-8", errors="ignore").strip()
            if not line:
                continue
            if any(line.startswith(p) for p in SKIP_PREFIXES):
                continue
            if "," not in line:
                continue
            parts = line.split(",")
            if len(parts) >= 4:
                try:
                    gas  = int(float(parts[0]))
                    temp = round(float(parts[1]), 1)
                    hum  = int(float(parts[2]))
                    aqi  = int(float(parts[3]))
                    if (0 <= gas <= 1000 and -10 <= temp <= 80 and
                            0 <= hum <= 100 and 0 <= aqi <= 500):
                        st.session_state.serial_error = ""
                        return {"gas": gas, "temp": temp, "humidity": hum, "aqi": aqi}
                except ValueError:
                    continue
        return None

    except Exception as e:
        st.session_state.serial_error = str(e)
        st.session_state.serial_obj   = None
        return None


def send_command(port, command: str) -> bool:
    if not SERIAL_AVAILABLE or not port:
        return False
    try:
        ser = get_serial_connection(port)
        if ser is None or not ser.is_open:
            return False
        ser.write(f"{command}\n".encode())
        ser.flush()
        time.sleep(0.05)
        return True
    except Exception as e:
        st.session_state.serial_error = str(e)
        st.session_state.serial_obj   = None
        return False


def determine_led_command(gas, aqi) -> str:
    if gas >= GAS_MOD_MAX or aqi > AQI_MOD_MAX:
        return "RED"
    elif gas >= GAS_GOOD_MAX or aqi > AQI_GOOD_MAX:
        return "WHITE"
    else:
        return "GREEN"


def send_hardware_commands(port, led_cmd, buzzer_cmd):
    """Send LED + buzzer commands, with auto-stop buzzer after BUZZER_AUTO_OFF_SECS."""
    now_ts      = time.time()
    force       = (now_ts - st.session_state.last_force_send) >= FORCE_RESEND_SECS
    led_changed = (led_cmd    != st.session_state.last_led)
    buz_changed = (buzzer_cmd != st.session_state.last_buzzer)

    # Auto-stop buzzer logic
    if buzzer_cmd == "BUZZER_ON":
        if st.session_state.buzzer_start_time == 0.0:
            st.session_state.buzzer_start_time = now_ts
        elif (now_ts - st.session_state.buzzer_start_time) >= BUZZER_AUTO_OFF_SECS:
            buzzer_cmd = "BUZZER_OFF"   # auto-stop
    else:
        st.session_state.buzzer_start_time = 0.0   # reset timer when not RED

    if led_changed or force:
        if send_command(port, led_cmd):
            st.session_state.last_led = led_cmd

    if buz_changed or force:
        if send_command(port, buzzer_cmd):
            st.session_state.last_buzzer = buzzer_cmd

    if force:
        st.session_state.last_force_send = now_ts


# ══════════════════════════════════════════════════════════════════════════════
# STATUS / CHART HELPERS
# ══════════════════════════════════════════════════════════════════════════════

def get_aqi_status(aqi):
    if aqi <= AQI_GOOD_MAX:
        return {"level":"Good",                    "color":"#22c55e","bg":"#e8f5e9","text":"#2e7d32","face":"😊","desc":"Air quality is satisfactory.","badge":"badge-good"}
    if aqi <= AQI_MOD_MAX:
        return {"level":"Moderate",                "color":"#f59e0b","bg":"#fffbeb","text":"#92400e","face":"😐","desc":"Acceptable air quality.",      "badge":"badge-mod"}
    if aqi <= 150:
        return {"level":"Unhealthy for Sensitive", "color":"#f97316","bg":"#fff7ed","text":"#9a3412","face":"😷","desc":"Sensitive groups may be affected.","badge":"badge-warn"}
    if aqi <= 200:
        return {"level":"Unhealthy",               "color":"#ef4444","bg":"#fef2f2","text":"#991b1b","face":"🤢","desc":"Everyone may experience effects.","badge":"badge-bad"}
    return     {"level":"Hazardous",               "color":"#9f1239","bg":"#fff1f2","text":"#9f1239","face":"☠️","desc":"Health warnings of emergency conditions.","badge":"badge-haz"}


def get_risk_status(aqi):
    if aqi <= AQI_GOOD_MAX: return {"label":"Low Risk",       "color":"#22c55e","icon":"✅"}
    if aqi <= AQI_MOD_MAX:  return {"label":"Moderate Risk",  "color":"#f59e0b","icon":"⚠️"}
    if aqi <= 150:          return {"label":"High Risk",      "color":"#ef4444","icon":"🚨"}
    return                         {"label":"Very High Risk", "color":"#9f1239","icon":"☠️"}


def generate_ai_prediction(sd):
    if sd["aqi"] <= AQI_GOOD_MAX:
        return {
            "shortTermRisks":  ["Minimal irritation for extremely sensitive individuals","Pollen may still affect allergy sufferers","Low-level VOCs from indoor sources possible"],
            "longTermRisks":   ["No significant long-term risk at this level","Good ventilation reduces cumulative exposure","Regular monitoring ensures sustained air quality"],
            "vulnerableGroups":["Individuals with severe asthma","People with rare chemical sensitivities"],
            "predictedAQI24h": 48, "healthScore": 95, "urgencyLevel": "Low", "recLevel": "low",
            "topRecommendation": ["Air quality is healthy and stable.","Maintain proper room ventilation.","Continue regular air quality monitoring.","Environment is safe for daily activities.","Stay hydrated and maintain clean surroundings."],
        }
    elif sd["aqi"] <= AQI_MOD_MAX:
        return {
            "shortTermRisks":  ["Mild throat irritation for sensitive individuals","Slight reduction in lung function for asthmatics","Eye irritation during prolonged outdoor exposure"],
            "longTermRisks":   ["Repeated moderate exposure may reduce lung capacity","Increased risk of respiratory infections","Cardiovascular strain in elderly with long-term exposure"],
            "vulnerableGroups":["Children and elderly","Asthma and COPD patients","Pregnant women"],
            "predictedAQI24h": 95, "healthScore": 72, "urgencyLevel": "Moderate", "recLevel": "medium",
            "topRecommendation": ["Improve indoor ventilation immediately.","Keep windows open for fresh airflow.","Avoid smoke and chemical exposure.","Monitor air quality regularly.","Stay hydrated and reduce prolonged exposure."],
        }
    else:
        return {
            "shortTermRisks":  ["Respiratory distress — coughing and wheezing likely","Eye and throat irritation for everyone","Aggravation of existing heart and lung conditions"],
            "longTermRisks":   ["Significant increased risk of chronic respiratory disease","Elevated cardiovascular risk with sustained exposure","Potential neurological effects from high VOC concentrations"],
            "vulnerableGroups":["Children under 12","Elderly over 65","Anyone with asthma, COPD, or heart disease","Outdoor workers"],
            "predictedAQI24h": 185, "healthScore": 28, "urgencyLevel": "Critical", "recLevel": "high",
            "topRecommendation": ["Stay indoors with windows closed.","Use an air purifier or proper ventilation system.","Wear an N95 mask if going outside.","Avoid physical activity in polluted areas.","Sensitive individuals should seek medical attention if symptoms occur."],
        }


def make_line_chart(datasets, labels, title="", height=280):
    fig = go.Figure()
    for ds in datasets:
        fig.add_trace(go.Scatter(
            x=labels, y=ds["data"], mode="lines+markers",
            name=ds["label"], line=dict(color=ds["color"], width=2),
            marker=dict(size=6, color=ds["color"]),
        ))
    has_title = bool(title)
    fig.update_layout(
        title=dict(text=title, font=dict(size=15, color="#111"), x=0, xanchor="left", pad=dict(l=8, t=8)) if has_title else None,
        plot_bgcolor="#fff", paper_bgcolor="#fff",
        font=dict(family="sans-serif", size=11, color="#111"),
        margin=dict(l=50, r=20, t=50 if has_title else 36, b=40),
        legend=dict(orientation="h", yanchor="top", y=-0.18, xanchor="left", x=0, font=dict(color="#333", size=11)),
        xaxis=dict(showgrid=True, gridcolor="#f0f0f0", tickfont=dict(color="#111", size=12), linecolor="#ccc"),
        yaxis=dict(showgrid=True, gridcolor="#f0f0f0", tickfont=dict(color="#111", size=12), linecolor="#ccc"),
        height=height,
    )
    return fig


def get_live_labels(n=6, step_minutes=2):
    now = datetime.now()
    return [(now - timedelta(minutes=step_minutes * (n - 1 - i))).strftime("%H:%M") for i in range(n)]


def get_live_data(base, n=6, variance=5):
    random.seed(int(time.time() // 10))
    return [round(base + random.uniform(-variance, variance), 1) for _ in range(n)]


def get_history_rows(sd, aqi_s):
    now  = datetime.now()
    rows = []
    for i in range(12, 0, -1):
        t = now - timedelta(minutes=5 * i)
        random.seed(i * 7)
        gas  = round(sd["gas"]      + random.uniform(-15, 15))
        temp = round(sd["temp"]     + random.uniform(-1.5, 1.5), 1)
        hum  = round(sd["humidity"] + random.uniform(-5, 5))
        aqi  = round(sd["aqi"]      + random.uniform(-8, 8))
        rows.append({"Time": t.strftime("%I:%M %p"), "Gas (ppm)": gas, "Temp (°C)": temp,
                     "Humidity (%)": hum, "AQI": aqi, "Status": get_aqi_status(aqi)["level"]})
    rows.append({"Time": now.strftime("%I:%M %p"), "Gas (ppm)": sd["gas"], "Temp (°C)": sd["temp"],
                 "Humidity (%)": sd["humidity"], "AQI": sd["aqi"], "Status": aqi_s["level"]})
    return rows


# ══════════════════════════════════════════════════════════════════════════════
# SESSION STATE INIT
# ══════════════════════════════════════════════════════════════════════════════

for key, default in {
    "simulate_bad":        False,
    "simulate_green":      False,
    "simulate_blue":       False,
    "ai_result":           None,
    "esp_port":            None,
    "esp_connected":       False,
    "serial_error":        "",
    "last_led":            "",
    "last_buzzer":         "",
    "last_force_send":     0.0,
    "buzzer_start_time":   0.0,      # ← for auto-stop
    "sensor_data":         None,
    "last_read_time":      0,
    "serial_obj":          None,
    "led_test_results":    [],
    "led_test_running":    False,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

if st.session_state.esp_port is None and SERIAL_AVAILABLE:
    detected = find_esp32_port()
    if detected:
        st.session_state.esp_port = detected


# ══════════════════════════════════════════════════════════════════════════════
# READ SENSOR DATA
# ══════════════════════════════════════════════════════════════════════════════

now_ts = time.time()

# ── Determine which demo mode is active ──────────────────────────────────────
if st.session_state.simulate_bad:
    sd     = {"gas": 750, "temp": 38.2, "humidity": 88, "aqi": 220}
    source = "demo"
    st.session_state.esp_connected = False

elif st.session_state.simulate_green:
    sd     = {"gas": 150, "temp": 26.0, "humidity": 55, "aqi": 45}
    source = "demo"
    st.session_state.esp_connected = False

elif st.session_state.simulate_blue:
    sd     = {"gas": 520, "temp": 30.5, "humidity": 70, "aqi": 145}
    source = "demo"
    st.session_state.esp_connected = False

else:
    if (now_ts - st.session_state.last_read_time) >= READ_INTERVAL:
        live = read_from_esp32(st.session_state.esp_port)
        if live:
            st.session_state.sensor_data    = live
            st.session_state.esp_connected  = True
            st.session_state.last_read_time = now_ts
            st.session_state.serial_error   = ""
        else:
            st.session_state.esp_connected = False

    if st.session_state.sensor_data and st.session_state.esp_connected:
        sd     = st.session_state.sensor_data
        source = "live"
    else:
        sd     = {"gas": 156, "temp": 29.4, "humidity": 58, "aqi": 50}
        source = "fallback"

aqi_s     = get_aqi_status(sd["aqi"])
risk_s    = get_risk_status(sd["aqi"])
has_alert = sd["aqi"] > AQI_GOOD_MAX

led_cmd    = determine_led_command(sd["gas"], sd["aqi"])
buzzer_cmd = "BUZZER_ON" if led_cmd == "RED" else "BUZZER_OFF"

# Override LED if green/blue demo is on
if st.session_state.simulate_green:
    led_cmd    = "GREEN"
    buzzer_cmd = "BUZZER_OFF"
elif st.session_state.simulate_blue:
    led_cmd    = "WHITE"
    buzzer_cmd = "BUZZER_OFF"

if source == "live":
    send_hardware_commands(st.session_state.esp_port, led_cmd, buzzer_cmd)

labels       = get_live_labels(6, 2)
gas_history  = get_live_data(sd["gas"],      6, 20 if source == "demo" else 8)
temp_history = get_live_data(sd["temp"],     6, 1.2 if source == "demo" else 0.8)
hum_history  = get_live_data(sd["humidity"], 6, 4   if source == "demo" else 5)
gas_history[-1]  = sd["gas"]
temp_history[-1] = sd["temp"]
hum_history[-1]  = sd["humidity"]

if sd["aqi"] <= AQI_GOOD_MAX:
    recs = [("✅", "#22c55e", "Air quality is good — GREEN LED on"),
            ("✅", "#22c55e", "Environment is healthy"),
            ("✅", "#22c55e", "Safe for normal activities"),
            ("✅", "#22c55e", "Keep ventilation maintained")]
elif sd["aqi"] <= AQI_MOD_MAX:
    recs = [("⚠️", "#f59e0b", "Moderate pollution — WHITE LED on"),
            ("⚠️", "#f59e0b", "Improve room ventilation"),
            ("⚠️", "#f59e0b", "Keep doors/windows open"),
            ("⚠️", "#f59e0b", "Avoid overcrowded rooms"),
            ("⚠️", "#f59e0b", "Monitor air quality regularly")]
else:
    recs = [("🚨", "#ef4444", "DANGER — RED LED on · Buzzer beeping"),
            ("🚨", "#ef4444", "Open windows immediately"),
            ("🚨", "#ef4444", "Avoid staying in this room"),
            ("🚨", "#ef4444", "Turn on fan or ventilation"),
            ("🚨", "#ef4444", "Wear a mask if necessary"),
            ("🚨", "#ef4444", "Check for smoke or gas leakage"),
            ("🚨", "#ef4444", "Sensitive people should leave the area")]


# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════

with st.sidebar:
    st.markdown("### 🌬️ Air Quality Monitor")
    st.markdown("---")

    page = st.radio(
        "Navigation",
        ["🏠 Dashboard", "📊 Live Data", "📈 Graphs", "🤖 AI Health Prediction",
         "🔔 Alerts", "📜 History", "⚙️ Settings", "ℹ️ About"],
        label_visibility="collapsed",
    )
    st.markdown("---")

    # ── Connection status ─────────────────────────────────────────────────────
    if st.session_state.simulate_bad:
        st.markdown('<span class="dot-yellow"></span> **Demo Mode (Bad Air 🔴)**', unsafe_allow_html=True)
    elif st.session_state.simulate_green:
        st.markdown('<span class="dot-green"></span> **Demo Mode (Good Air 🟢)**', unsafe_allow_html=True)
    elif st.session_state.simulate_blue:
        st.markdown('<span class="dot-yellow"></span> **Demo Mode (Moderate Air ⚪)**', unsafe_allow_html=True)
    elif st.session_state.esp_connected:
        port_label = st.session_state.esp_port or "Unknown"
        st.markdown(f'<span class="dot-green"></span> **ESP32 Connected**  \n{port_label}', unsafe_allow_html=True)
    else:
        st.markdown('<span class="dot-red"></span> **ESP32 Not Found**  \nUsing fallback data', unsafe_allow_html=True)
        if st.session_state.serial_error:
            st.markdown(f'<span style="color:#f87171;font-size:11px">{st.session_state.serial_error[:80]}</span>', unsafe_allow_html=True)

    st.markdown("")

    if SERIAL_AVAILABLE:
        available_ports = [p.device for p in serial.tools.list_ports.comports()]
        if available_ports:
            st.markdown(f'<span style="color:#86efac;font-size:12px">Available: {", ".join(available_ports)}</span>', unsafe_allow_html=True)
        else:
            st.markdown('<span style="color:#f87171;font-size:12px">No COM ports detected</span>', unsafe_allow_html=True)

    st.markdown("")

    with st.expander("🔧 Serial Port Settings"):
        manual_port = st.text_input("COM Port",
                                    value=st.session_state.esp_port or "COM3",
                                    key="manual_port_input")
        if st.button("Connect", key="connect_btn"):
            if st.session_state.serial_obj:
                try:
                    st.session_state.serial_obj.close()
                except Exception:
                    pass
            st.session_state.serial_obj      = None
            st.session_state.esp_port        = manual_port
            st.session_state.sensor_data     = None
            st.session_state.last_read_time  = 0
            st.session_state.esp_connected   = False
            st.session_state.serial_error    = ""
            st.session_state.last_led        = ""
            st.session_state.last_buzzer     = ""
            st.session_state.last_force_send = 0.0
            st.session_state.buzzer_start_time = 0.0
            st.rerun()
        if not SERIAL_AVAILABLE:
            st.warning("pyserial not installed.\nRun: pip install pyserial")

    st.markdown("---")
    st.markdown('<span style="color:#aaa;font-size:12px;font-weight:600">🎮 DEMO MODES</span>', unsafe_allow_html=True)
    st.markdown("")

    # ── Toggle Bad Air ────────────────────────────────────────────────────────
    bad_on  = st.session_state.simulate_bad
    bad_label = "🚨 Bad Air ON  (click to turn OFF)" if bad_on else "🔴 Toggle Bad Air"
    bad_style = "background:#c62828;color:#fff;border-radius:8px;padding:2px 0;" if bad_on else ""
    if st.button(bad_label, use_container_width=True, key="btn_bad"):
        new_val = not st.session_state.simulate_bad
        st.session_state.simulate_bad    = new_val
        st.session_state.simulate_green  = False
        st.session_state.simulate_blue   = False
        st.session_state.ai_result       = None
        st.session_state.last_led        = ""
        st.session_state.last_buzzer     = ""
        st.session_state.last_force_send = 0.0
        st.session_state.buzzer_start_time = 0.0
        if new_val and st.session_state.esp_connected:
            send_command(st.session_state.esp_port, "RED")
            send_command(st.session_state.esp_port, "BUZZER_ON")
            st.session_state.last_led    = "RED"
            st.session_state.last_buzzer = "BUZZER_ON"
            st.session_state.buzzer_start_time = time.time()
        st.rerun()

    # ── Toggle Green Air ──────────────────────────────────────────────────────
    green_on = st.session_state.simulate_green
    green_label = "🟢 Good Air ON  (click to turn OFF)" if green_on else "🟢 Toggle Good Air"
    if st.button(green_label, use_container_width=True, key="btn_green"):
        new_val = not st.session_state.simulate_green
        st.session_state.simulate_green  = new_val
        st.session_state.simulate_bad    = False
        st.session_state.simulate_blue   = False
        st.session_state.ai_result       = None
        st.session_state.last_led        = ""
        st.session_state.last_buzzer     = ""
        st.session_state.last_force_send = 0.0
        st.session_state.buzzer_start_time = 0.0
        if new_val and st.session_state.esp_connected:
            send_command(st.session_state.esp_port, "GREEN")
            send_command(st.session_state.esp_port, "BUZZER_OFF")
            st.session_state.last_led    = "GREEN"
            st.session_state.last_buzzer = "BUZZER_OFF"
        st.rerun()

    # ── Toggle Blue / Moderate Air ────────────────────────────────────────────
    blue_on = st.session_state.simulate_blue
    blue_label = "⚪ Moderate Air ON  (click to turn OFF)" if blue_on else "⚪ Toggle Moderate Air"
    if st.button(blue_label, use_container_width=True, key="btn_blue"):
        new_val = not st.session_state.simulate_blue
        st.session_state.simulate_blue   = new_val
        st.session_state.simulate_bad    = False
        st.session_state.simulate_green  = False
        st.session_state.ai_result       = None
        st.session_state.last_led        = ""
        st.session_state.last_buzzer     = ""
        st.session_state.last_force_send = 0.0
        st.session_state.buzzer_start_time = 0.0
        if new_val and st.session_state.esp_connected:
            send_command(st.session_state.esp_port, "WHITE")
            send_command(st.session_state.esp_port, "BUZZER_OFF")
            st.session_state.last_led    = "WHITE"
            st.session_state.last_buzzer = "BUZZER_OFF"
        st.rerun()

    st.markdown("---")
    st.markdown(f'<span style="color:#aaa;font-size:11px">Source: {"🟡 Demo" if source=="demo" else "🟢 Live ESP32" if source=="live" else "🔴 Fallback"}</span>', unsafe_allow_html=True)
    st.markdown(f'<span style="color:#aaa;font-size:11px">LED: {led_cmd} · Buzzer: {"ON 🔊" if buzzer_cmd=="BUZZER_ON" else "OFF 🔇"}</span>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# TOP BAR
# ══════════════════════════════════════════════════════════════════════════════

page_name = page.split(" ", 1)[1]
col_title, col_status = st.columns([3, 1])
with col_title:
    st.markdown(f'<p class="page-title">{page_name}</p>', unsafe_allow_html=True)
with col_status:
    dot_cls    = "dot-green" if st.session_state.esp_connected else "dot-red"
    any_demo   = st.session_state.simulate_bad or st.session_state.simulate_green or st.session_state.simulate_blue
    status_txt = "Live ESP32" if st.session_state.esp_connected else ("Demo Mode" if any_demo else "No Hardware")
    st.markdown(f'<div style="text-align:right;padding-top:8px;color:rgba(255,255,255,0.7);font-size:13px"><span class="{dot_cls}"></span>{status_txt}</div>', unsafe_allow_html=True)

if source == "live":
    st.markdown(f'<div class="conn-banner-ok">✅ Reading live data from ESP32 on {st.session_state.esp_port} — LED: {led_cmd} · Buzzer: {"ON 🔊" if buzzer_cmd=="BUZZER_ON" else "OFF 🔇"}</div>', unsafe_allow_html=True)
elif source == "demo":
    st.markdown(f'<div class="conn-banner-sim">🟡 Demo mode — LED: {led_cmd} · Buzzer: {"ON 🔊" if buzzer_cmd=="BUZZER_ON" else "OFF 🔇"}</div>', unsafe_allow_html=True)
else:
    err_detail = f" ({st.session_state.serial_error})" if st.session_state.serial_error else ""
    st.markdown(f'<div class="conn-banner-err">🔴 ESP32 not detected{err_detail}. Check COM port in sidebar.</div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════

if page == "🏠 Dashboard":

    gas_color  = "#ef4444" if sd["gas"] >= GAS_MOD_MAX  else "#f97316" if sd["gas"] >= GAS_GOOD_MAX else "#1a1a2e"
    gas_badge  = "badge-danger" if sd["gas"] >= GAS_MOD_MAX else "badge-warn" if sd["gas"] >= GAS_GOOD_MAX else "badge-good"
    gas_label  = "DANGER 🔴" if sd["gas"] >= GAS_MOD_MAX else ("Moderate ⚪" if sd["gas"] >= GAS_GOOD_MAX else "Good 🟢")
    temp_color = "#ef4444" if sd["temp"] > 35 else "#1a1a2e"
    temp_badge = "badge-danger" if sd["temp"] > 35 else "badge-mod"
    temp_label = "Hot" if sd["temp"] > 35 else "Normal"
    hum_color  = "#1976d2" if sd["humidity"] > 80 else "#1a1a2e"
    hum_label  = "High" if sd["humidity"] > 80 else "Normal"

    c1, c2, c3, c4 = st.columns(4, gap="medium")
    with c1:
        st.markdown(f"""<div class="dash-card">
            <div class="card-label">Air Quality Status</div>
            <div style="font-size:24px;font-weight:800;color:{aqi_s['color']};line-height:1.1">{aqi_s['level'].upper()} {aqi_s['face']}</div>
            <div class="card-sub" style="margin-top:8px">{aqi_s['desc']}</div>
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class="dash-card">
            <div class="card-label">Gas Level (MQ135)</div>
            <div style="font-size:38px;font-weight:800;color:{gas_color};line-height:1.1">{sd['gas']} <span style="font-size:17px;color:#777;font-weight:500">ppm</span></div>
            <div style="margin-top:8px"><span class="badge {gas_badge}">{gas_label}</span></div>
        </div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""<div class="dash-card">
            <div class="card-label">Temperature 🌡️</div>
            <div style="font-size:38px;font-weight:800;color:{temp_color};line-height:1.1">{sd['temp']} <span style="font-size:17px;color:#777;font-weight:500">°C</span></div>
            <div style="margin-top:8px"><span class="badge {temp_badge}">{temp_label}</span></div>
        </div>""", unsafe_allow_html=True)
    with c4:
        st.markdown(f"""<div class="dash-card">
            <div class="card-label">Humidity 💧</div>
            <div style="font-size:38px;font-weight:800;color:{hum_color};line-height:1.1">{sd['humidity']} <span style="font-size:17px;color:#777;font-weight:500">%</span></div>
            <div style="margin-top:8px"><span class="badge badge-blue">{hum_label}</span></div>
        </div>""", unsafe_allow_html=True)

    now = datetime.now()
    c1, c2, c3, c4 = st.columns(4, gap="medium")
    with c1:
        st.markdown(f"""<div class="dash-card">
            <div class="card-label">Air Quality Index (AQI)</div>
            <div style="font-size:38px;font-weight:800;color:{aqi_s['color']};line-height:1.1">{sd['aqi']} <span style="font-size:17px;color:#777;font-weight:500">/ 500</span></div>
            <div style="margin-top:8px"><span class="badge {aqi_s['badge']}">{aqi_s['level']}</span></div>
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class="dash-card">
            <div class="card-label">Health Risk</div>
            <div style="font-size:22px;font-weight:800;color:{risk_s['color']};line-height:1.2;margin-top:4px">{risk_s['icon']} {risk_s['label']}</div>
            <div class="card-sub" style="margin-top:8px">{"No significant health risk." if sd['aqi']<=AQI_GOOD_MAX else "Sensitive groups affected." if sd['aqi']<=AQI_MOD_MAX else "Health effects for everyone."}</div>
        </div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""<div class="dash-card">
            <div class="card-label">Monitoring Time</div>
            <div style="font-size:20px;font-weight:700;color:#1a1a2e;line-height:1.2;margin-top:4px">🕐 {now.strftime('%I:%M:%S %p')}</div>
            <div class="card-sub" style="margin-top:8px">{now.strftime('%d %B %Y')}</div>
        </div>""", unsafe_allow_html=True)
    with c4:
        hw_dot  = "dot-green" if st.session_state.esp_connected else "dot-red"
        hw_txt  = "ESP32 Connected" if st.session_state.esp_connected else "ESP32 Offline"
        hw_sub  = st.session_state.esp_port or "No port"
        buz_txt = "🔊 ON" if buzzer_cmd == "BUZZER_ON" else "🔇 OFF"
        st.markdown(f"""<div class="dash-card">
            <div class="card-label">Hardware Status</div>
            <div style="font-size:16px;font-weight:700;color:#1a1a2e;line-height:1.2;margin-top:4px"><span class="{hw_dot}"></span>{hw_txt}</div>
            <div class="card-sub" style="margin-top:8px">{hw_sub} · LED: <b>{led_cmd}</b> · Buzzer: <b>{buz_txt}</b></div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    col_chart, col_right = st.columns([2, 1], gap="medium")
    with col_chart:
        fig = make_line_chart([
            {"label": "Gas (ppm)",    "data": gas_history,  "color": "#22c55e"},
            {"label": "Temp (°C)",    "data": temp_history, "color": "#ef4444"},
            {"label": "Humidity (%)", "data": hum_history,  "color": "#3b82f6"},
        ], labels, title=f"Live Sensor Data — {datetime.now().strftime('%H:%M:%S')}", height=320)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    with col_right:
        rec_bg     = "#fff5f5" if sd["aqi"] > AQI_MOD_MAX else "#fffbeb" if sd["aqi"] > AQI_GOOD_MAX else "#f0fdf4"
        rec_border = "#fca5a5" if sd["aqi"] > AQI_MOD_MAX else "#fde68a" if sd["aqi"] > AQI_GOOD_MAX else "#bbf7d0"
        rec_tc     = "#c62828" if sd["aqi"] > AQI_MOD_MAX else "#92400e" if sd["aqi"] > AQI_GOOD_MAX else "#166534"
        rec_title  = "🚨 Red Alert — Action Required" if sd["aqi"] > AQI_MOD_MAX else "⚠️ Moderate Risk" if sd["aqi"] > AQI_GOOD_MAX else "✅ Good Air Quality"
        rec_html   = "".join([f'<div style="display:flex;align-items:flex-start;gap:8px;margin-bottom:9px;font-size:13px;font-weight:500;color:#222"><span style="color:{c};flex-shrink:0;font-size:15px">{icon}</span><span>{text}</span></div>' for icon, c, text in recs])
        st.markdown(f'<div class="white-card" style="background:{rec_bg};border:1px solid {rec_border}"><p class="section-title" style="color:{rec_tc};margin-bottom:14px">{rec_title}</p>{rec_html}</div>', unsafe_allow_html=True)

        alert_bg  = "#fff5f5" if has_alert else "#fff"
        alert_col = "#c62828" if has_alert else "#22c55e"
        alert_ico = "🚨" if has_alert else "🔔"
        alert_ttl = "ALERT ACTIVE" if has_alert else "No Alerts"
        alert_msg = f"AQI {sd['aqi']} — gas {sd['gas']} ppm · Buzzer active" if has_alert else "All parameters within safe range."
        st.markdown(f"""<div class="white-card" style="background:{alert_bg}">
            <p class="section-title" style="color:{alert_col}">Alert Status</p>
            <div style="display:flex;align-items:center;gap:12px">
                <span style="font-size:28px">{alert_ico}</span>
                <div>
                    <div style="font-weight:700;font-size:15px;color:{alert_col}">{alert_ttl}</div>
                    <div style="font-size:12px;color:#555;margin-top:2px">{alert_msg}</div>
                </div>
            </div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)
    if st.button("🔄 Refresh Live Data", key="dash_refresh"):
        st.session_state.last_read_time = 0
        st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: LIVE DATA
# ══════════════════════════════════════════════════════════════════════════════

elif page == "📊 Live Data":
    rows = [
        {"param": "Gas Level (MQ135)", "val": sd["gas"],       "unit": "ppm",  "ok": sd["gas"] < GAS_GOOD_MAX,    "safe": f"< {GAS_GOOD_MAX} ppm"},
        {"param": "Temperature",        "val": sd["temp"],      "unit": "°C",   "ok": sd["temp"] < 35,             "safe": "15–35°C"},
        {"param": "Humidity",           "val": sd["humidity"],  "unit": "%",    "ok": sd["humidity"] < 80,         "safe": "30–80%"},
        {"param": "AQI",                "val": sd["aqi"],       "unit": "/500", "ok": sd["aqi"] <= AQI_GOOD_MAX,   "safe": f"0–{AQI_GOOD_MAX}"},
    ]
    df = pd.DataFrame([{
        "Parameter": r["param"], "Value": r["val"], "Unit": r["unit"],
        "Status": "Normal ✅" if r["ok"] else "ALERT 🚨", "Safe Range": r["safe"],
    } for r in rows])

    st.markdown('<div class="white-card"><p class="section-title">📊 Live Sensor Readings</p>', unsafe_allow_html=True)
    st.dataframe(df, use_container_width=True, hide_index=True)
    conn_color = "#22c55e" if st.session_state.esp_connected else "#ef4444"
    conn_text  = "● Live ESP32" if st.session_state.esp_connected else "● Fallback Data"
    st.markdown(f'<div style="color:#333;font-size:13px;margin-top:6px">Last updated: {datetime.now().strftime("%I:%M:%S %p")} &nbsp; <span style="color:{conn_color};font-weight:500">{conn_text}</span></div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    if st.button("🔄 Refresh", key="live_refresh"):
        st.session_state.last_read_time = 0
        st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: GRAPHS
# ══════════════════════════════════════════════════════════════════════════════

elif page == "📈 Graphs":
    st.markdown('<div class="graph-spacer"></div>', unsafe_allow_html=True)
    now_str = datetime.now().strftime("%H:%M:%S")
    st.plotly_chart(make_line_chart([{"label": "Gas (ppm)", "data": gas_history, "color": "#22c55e"}], labels, title=f"Gas Level — MQ135 ppm (Live {now_str})"), use_container_width=True, config={"displayModeBar": False})
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(make_line_chart([{"label": "Temp (°C)", "data": temp_history, "color": "#ef4444"}], labels, title=f"Temperature °C (Live {now_str})"), use_container_width=True, config={"displayModeBar": False})
    with c2:
        st.plotly_chart(make_line_chart([{"label": "Humidity (%)", "data": hum_history, "color": "#3b82f6"}], labels, title=f"Humidity % (Live {now_str})"), use_container_width=True, config={"displayModeBar": False})
    st.plotly_chart(make_line_chart([
        {"label": "Gas (ppm)",    "data": gas_history,  "color": "#22c55e"},
        {"label": "Temp (°C)",    "data": temp_history, "color": "#ef4444"},
        {"label": "Humidity (%)", "data": hum_history,  "color": "#3b82f6"},
    ], labels, title=f"All Parameters Combined (Live {now_str})", height=300), use_container_width=True, config={"displayModeBar": False})

    if st.button("🔄 Refresh Graphs", key="graph_refresh"):
        st.session_state.last_read_time = 0
        st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: AI HEALTH PREDICTION
# ══════════════════════════════════════════════════════════════════════════════

elif page == "🤖 AI Health Prediction":
    urgency_colors = {"Low": "#22c55e", "Moderate": "#f59e0b", "High": "#ef4444", "Critical": "#9f1239"}

    c1, c2, c3, c4 = st.columns(4)
    metrics = [
        ("Gas Level",   f"{sd['gas']} ppm", "#ef4444" if sd["gas"] >= GAS_GOOD_MAX else "#22c55e"),
        ("Temperature", f"{sd['temp']}°C",  "#ef4444" if sd["temp"] > 35 else "#22c55e"),
        ("Humidity",    f"{sd['humidity']}%", "#1976d2"),
        ("AQI",         str(sd["aqi"]),      aqi_s["color"]),
    ]
    for col, (lbl, val, col_hex) in zip([c1, c2, c3, c4], metrics):
        col.markdown(f"""<div style="background:#fff;border-radius:16px;padding:14px 16px;text-align:center;box-shadow:0 1px 6px rgba(0,0,0,0.08)">
            <div style="font-size:12px;color:#333;margin-bottom:4px;font-weight:500">{lbl}</div>
            <div style="font-size:22px;font-weight:700;color:{col_hex}">{val}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

    if st.button("🤖 Run AI Health Analysis", type="primary"):
        with st.spinner("Analyzing sensor data..."):
            time.sleep(0.9)
            st.session_state.ai_result = generate_ai_prediction(sd)

    ai = st.session_state.ai_result
    if ai:
        urg_color = urgency_colors.get(ai["urgencyLevel"], "#22c55e")
        hs_color  = "#22c55e" if ai["healthScore"] >= 70 else "#f59e0b" if ai["healthScore"] >= 40 else "#ef4444"
        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown(f'<div class="ai-top-card" style="border-top-color:{urg_color}"><div style="font-size:12px;color:#333;margin-bottom:6px;font-weight:500">Urgency Level</div><div style="font-size:24px;font-weight:700;color:{urg_color}">{ai["urgencyLevel"]}</div></div>', unsafe_allow_html=True)
        with c2:
            st.markdown(f'<div class="ai-top-card" style="border-top-color:#3b82f6"><div style="font-size:12px;color:#333;margin-bottom:6px;font-weight:500">Health Score</div><div style="font-size:24px;font-weight:700;color:{hs_color}">{ai["healthScore"]}/100</div></div>', unsafe_allow_html=True)
        with c3:
            pred_col = get_aqi_status(ai["predictedAQI24h"])["color"]
            st.markdown(f'<div class="ai-top-card" style="border-top-color:#f59e0b"><div style="font-size:12px;color:#333;margin-bottom:6px;font-weight:500">Predicted AQI (24h)</div><div style="font-size:24px;font-weight:700;color:{pred_col}">{ai["predictedAQI24h"]}</div></div>', unsafe_allow_html=True)

        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        with c1:
            risks_html = "".join([f'<div style="display:flex;gap:8px;margin-bottom:8px;font-size:13px;color:#333"><span style="color:#f59e0b;flex-shrink:0">⚠️</span><span>{r}</span></div>' for r in ai["shortTermRisks"]])
            st.markdown(f'<div class="ai-card"><div style="font-weight:600;color:#f59e0b;margin-bottom:10px">⚡ Short-term Risks (0–24h)</div>{risks_html}</div>', unsafe_allow_html=True)
        with c2:
            long_html = "".join([f'<div style="display:flex;gap:8px;margin-bottom:8px;font-size:13px;color:#333"><span style="color:#ef4444;flex-shrink:0">🔴</span><span>{r}</span></div>' for r in ai["longTermRisks"]])
            st.markdown(f'<div class="ai-card"><div style="font-weight:600;color:#ef4444;margin-bottom:10px">🔴 Long-term Health Risks</div>{long_html}</div>', unsafe_allow_html=True)

        c1, c2 = st.columns(2)
        with c1:
            grp_html = "".join([f'<div style="display:flex;gap:8px;margin-bottom:8px;font-size:13px;color:#333"><span style="color:#8b5cf6">👤</span><span>{g}</span></div>' for g in ai["vulnerableGroups"]])
            st.markdown(f'<div class="ai-card"><div style="font-weight:600;color:#8b5cf6;margin-bottom:10px">👥 Vulnerable Groups</div>{grp_html}</div>', unsafe_allow_html=True)
        with c2:
            rl = ai.get("recLevel", "low")
            rb, rbrd, rhtc, rico, rlbl, rii, ric = (
                ("#fff5f5", "#fca5a5", "#c62828", "🚨", "Critical Recommendations", "⚠️", "#c62828") if rl == "high" else
                ("#fffbeb", "#fde68a", "#92400e", "⚠️", "Recommended Actions",      "⚠️", "#b45309") if rl == "medium" else
                ("#f0fdf4", "#bbf7d0", "#166534", "✅", "Top Recommendations",       "✅", "#166634")
            )
            items_html = "".join([f'<div style="display:flex;gap:10px;align-items:flex-start;margin-bottom:10px"><span style="font-size:14px;flex-shrink:0;margin-top:1px">{rii}</span><span style="font-size:13px;color:#222;font-weight:500;line-height:1.5">{r}</span></div>' for r in ai["topRecommendation"]])
            st.markdown(f'<div class="ai-card" style="background:{rb};border:1px solid {rbrd}"><div style="font-weight:700;color:{rhtc};margin-bottom:14px;font-size:15px">{rico} {rlbl}</div>{items_html}</div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: ALERTS
# ══════════════════════════════════════════════════════════════════════════════

elif page == "🔔 Alerts":
    banner_cls = "alert-banner-red" if has_alert else "alert-banner-green"
    banner_ico = "🚨" if has_alert else "✅"
    banner_col = "#c62828" if has_alert else "#22c55e"
    banner_ttl = "ALERTS ACTIVE" if has_alert else "No Active Alerts"
    banner_msg = "Critical conditions detected — immediate attention required" if has_alert else "All parameters within safe range"
    st.markdown(f'<div class="{banner_cls}"><span style="font-size:36px">{banner_ico}</span> <span style="font-weight:700;font-size:20px;color:{banner_col}">{banner_ttl}</span><br><span style="color:#555;font-size:13px">{banner_msg}</span></div>', unsafe_allow_html=True)

    if has_alert:
        alert_items = []
        if sd["gas"] >= GAS_MOD_MAX:
            alert_items.append({"level": "Critical", "icon": "🚨", "title": "Gas Level in Danger Zone",
                                 "msg": f"MQ135 reading {sd['gas']} ppm ≥ {GAS_MOD_MAX}. RED LED active. Buzzer beeping.",
                                 "time": "Just now", "color": "#c62828", "bg": "#ffebee"})
        elif sd["gas"] >= GAS_GOOD_MAX:
            alert_items.append({"level": "Warning", "icon": "⚠️", "title": "Gas Level Elevated",
                                 "msg": f"MQ135 reading {sd['gas']} ppm — moderate range. WHITE LED active.",
                                 "time": "Just now", "color": "#e65100", "bg": "#fff3e0"})
        if sd["aqi"] > AQI_MOD_MAX:
            alert_items.append({"level": "Critical", "icon": "🚨", "title": "AQI Hazardous",
                                 "msg": f"Current AQI is {sd['aqi']}/500. RED LED + Buzzer active.",
                                 "time": "Just now", "color": "#c62828", "bg": "#ffebee"})
        elif sd["aqi"] > AQI_GOOD_MAX:
            alert_items.append({"level": "Warning", "icon": "⚠️", "title": "AQI in Unhealthy Range",
                                 "msg": f"Current AQI is {sd['aqi']}/500. WHITE LED active.",
                                 "time": "2 min ago", "color": "#e65100", "bg": "#fff3e0"})
        if sd["humidity"] > 80:
            alert_items.append({"level": "Warning", "icon": "⚠️", "title": "High Humidity Detected",
                                 "msg": f"Humidity at {sd['humidity']}% — above 80%.",
                                 "time": "5 min ago", "color": "#1976d2", "bg": "#e3f2fd"})

        for a in alert_items:
            st.markdown(f"""<div class="alert-card" style="background:{a['bg']};border-left-color:{a['color']}">
                <div style="display:flex;justify-content:space-between;align-items:flex-start">
                    <div style="display:flex;gap:10px;align-items:flex-start">
                        <span style="font-size:24px">{a['icon']}</span>
                        <div>
                            <div style="font-weight:700;color:{a['color']};margin-bottom:4px">{a['title']}</div>
                            <div style="font-size:13px;color:#333">{a['msg']}</div>
                        </div>
                    </div>
                    <span style="background:{a['color']};color:#fff;font-size:11px;padding:2px 10px;border-radius:20px;white-space:nowrap;margin-left:12px">{a['level']}</span>
                </div>
                <div style="margin-top:8px;font-size:12px;color:#555">🕐 {a['time']}</div>
            </div>""", unsafe_allow_html=True)
    else:
        st.markdown("""<div class="white-card" style="text-align:center;padding:40px">
            <div style="font-size:48px;margin-bottom:12px">🔔</div>
            <div style="font-weight:600;font-size:16px;color:#333;margin-bottom:6px">No Active Alerts</div>
            <div style="font-size:13px;color:#555">All parameters within safe range. System monitoring continuously.</div>
        </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: HISTORY
# ══════════════════════════════════════════════════════════════════════════════

elif page == "📜 History":
    history_rows = get_history_rows(sd, aqi_s)
    df_hist = pd.DataFrame(history_rows)
    now = datetime.now()
    one_hr_ago = (now - timedelta(hours=1)).strftime("%I:%M %p")
    st.markdown(f'<div class="white-card"><p class="section-title">📜 Historical Data Log &nbsp;<span style="font-size:13px;font-weight:400;color:#555">({one_hr_ago} → {now.strftime("%I:%M %p")})</span></p>', unsafe_allow_html=True)
    st.dataframe(df_hist, use_container_width=True, hide_index=True)
    st.markdown('</div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: SETTINGS  
# ══════════════════════════════════════════════════════════════════════════════

elif page == "⚙️ Settings":

    settings = [
        ("COM Port",                  st.session_state.esp_port or "Not detected"),
        ("Baud Rate",                 str(BAUD_RATE)),
        ("Refresh Interval",          "2 seconds"),
        ("Force Resend Interval",     f"{FORCE_RESEND_SECS} seconds"),
        ("Buzzer Auto-Stop",          f"{BUZZER_AUTO_OFF_SECS} seconds after RED trigger"),
        ("Gas GOOD limit",            f"< {GAS_GOOD_MAX} ppm → GREEN LED"),
        ("Gas MODERATE limit",        f"{GAS_GOOD_MAX}–{GAS_MOD_MAX - 1} ppm → WHITE LED"),
        ("Gas DANGER limit",          f"≥ {GAS_MOD_MAX} ppm → RED LED + Buzzer"),
        ("AQI GOOD limit",            f"≤ {AQI_GOOD_MAX} → GREEN LED"),
        ("AQI MODERATE limit",        f"{AQI_GOOD_MAX + 1}–{AQI_MOD_MAX} → WHITE LED"),
        ("AQI DANGER limit",          f"> {AQI_MOD_MAX} → RED LED + Buzzer"),
        ("Temperature Alert",         "35 °C"),
        ("Humidity Alert",            "80 %"),
        ("pyserial Installed",        "Yes ✅" if SERIAL_AVAILABLE else "No ❌ — run: pip install pyserial"),
        ("Buzzer Control",            "Python → BUZZER_ON / BUZZER_OFF via Serial"),
    ]

    rows_html = "".join([
        f'<div class="settings-row">'
        f'<span style="color:#333;font-size:14px">{s}</span>'
        f'<span class="settings-val">{v}</span>'
        f'</div>'
        for s, v in settings
    ])

    st.markdown(f"""<div class="white-card">
        <p class="section-title">⚙️ Settings</p>
        {rows_html}
        <div style="margin-top:16px;padding:14px;background:#fffbeb;border-radius:10px;font-size:13px;color:#92400e">
            ⚠️ To change COM port, use the Serial Port Settings panel in the sidebar.<br>
            ⚠️ To calibrate gas sensor, update CLEAN_AIR_BASELINE in the Arduino sketch and re-upload.
        </div>
    </div>""", unsafe_allow_html=True)



# ══════════════════════════════════════════════════════════════════════════════
# PAGE: ABOUT
# ══════════════════════════════════════════════════════════════════════════════

elif page == "ℹ️ About":
    about_rows = [
        ("🔬", "Sensors",          "MQ135 (Gas / AQI), DHT11 (Temperature & Humidity)"),
        ("📡", "Microcontroller",  "ESP32 via USB Serial — persistent connection"),
        ("💻", "Dashboard",        "Python · Streamlit · Plotly"),
        ("📊", "Data Points",      "Gas ppm, Temperature °C, Humidity %, AQI"),
        ("⚡", "Update Rate",      "Every 1 second (Arduino) / 2 seconds (dashboard)"),
        ("💡", "LED Control",      "Python → Serial → ESP32 → GREEN / WHITE / RED LED"),
        ("🔊", "Buzzer Control",   f"Python → Serial → BUZZER_ON / OFF → auto-stops after {BUZZER_AUTO_OFF_SECS}s"),
        ("📐", "Thresholds",       f"Gas: <{GAS_GOOD_MAX} Good · {GAS_GOOD_MAX}–{GAS_MOD_MAX-1} Moderate · ≥{GAS_MOD_MAX} Danger"),
    ]
    rows_html = "".join([
        f'<div style="display:flex;gap:12px;margin-bottom:14px;align-items:center">'
        f'<span style="font-size:24px">{icon}</span>'
        f'<div><div style="font-size:12px;color:#555">{lbl}</div>'
        f'<div style="font-size:14px;font-weight:500;color:#111">{val}</div></div></div>'
        for icon, lbl, val in about_rows
    ])
    st.markdown(f"""<div class="white-card" style="text-align:center">
        <div style="padding:20px 0 24px">
            <div style="font-size:56px;margin-bottom:12px">🌬️</div>
            <div style="font-weight:700;font-size:22px;color:#1a1a2e;margin-bottom:6px">Air Quality Monitoring System</div>
            <div style="color:#555;font-size:14px;margin-bottom:4px">Version 4.3 — Full Python Hardware Control</div>
            <div style="color:#555;font-size:13px">ESP32 + MQ135 + DHT11 · LED + Buzzer controlled by Python</div>
        </div>
        <div style="border-top:1px solid #f0f0f0;padding-top:16px;text-align:left">{rows_html}</div>
        <div style="height:16px"></div>
    </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# FOOTER
# ══════════════════════════════════════════════════════════════════════════════

status_color = "#ef4444" if has_alert else "#22c55e"
status_text  = "⚠️ Alert Detected" if has_alert else "All systems normal"
hw_status    = f"ESP32 {st.session_state.esp_port}" if st.session_state.esp_connected else "Hardware offline"
buzz_footer  = "🔊 Buzzer ON" if buzzer_cmd == "BUZZER_ON" else "🔇 Buzzer OFF"
st.markdown(f"""<div class="footer-bar">
    <div style="color:#aaa">System: <span style="color:{status_color}">{status_text}</span></div>
    <div style="color:#aaa">LED: <b style="color:#fff">{led_cmd}</b> &nbsp;·&nbsp; {buzz_footer}</div>
    <div style="color:#aaa">{hw_status} · Air Quality Monitor v4.3</div>
</div>""", unsafe_allow_html=True)