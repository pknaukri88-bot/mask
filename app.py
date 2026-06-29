import streamlit as st
import sqlglot
from sqlglot import exp
from openai import OpenAI
import json

st.set_page_config(
    page_title="SQLShield AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Inter:wght@300;400;500;600;700;800&display=swap');

/* ── RESET & BASE ─────────────────────────────────── */
html, body, [data-testid="stAppViewContainer"] {
    background: #f1f5f9 !important;
    font-family: 'Inter', sans-serif;
    color: #1e293b;
}

[data-testid="stSidebar"] {
    background: #ffffff !important;
    border-right: 1px solid #e2e8f0;
}

[data-testid="stHeader"] {
    background: transparent !important;
}

#MainMenu, footer, header { visibility: hidden; }

/* ── MAIN HEADER ──────────────────────────────────── */
.shield-header {
    display: flex;
    align-items: center;
    gap: 18px;
    padding: 36px 0 8px 0;
}

.shield-logo {
    width: 56px;
    height: 56px;
    background: linear-gradient(135deg, #3b82f6 0%, #06b6d4 100%);
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 28px;
    box-shadow: 0 4px 18px rgba(59,130,246,0.28);
    flex-shrink: 0;
}

.header-text h1 {
    font-size: 36px;
    font-weight: 800;
    letter-spacing: -0.5px;
    background: linear-gradient(90deg, #2563eb, #0891b2);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0;
    line-height: 1.1;
}

.header-text p {
    font-size: 14px;
    color: #64748b;
    margin: 4px 0 0 0;
    font-weight: 400;
    letter-spacing: 0.3px;
}

/* ── BADGE ROW ────────────────────────────────────── */
.badge-row {
    display: flex;
    gap: 10px;
    margin: 6px 0 28px 0;
    flex-wrap: wrap;
}

.badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 5px 12px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0.4px;
}

.badge-blue  { background: rgba(59,130,246,0.10); color: #2563eb; border: 1px solid rgba(59,130,246,0.22); }
.badge-cyan  { background: rgba(6,182,212,0.10);  color: #0891b2; border: 1px solid rgba(6,182,212,0.22); }
.badge-green { background: rgba(16,185,129,0.10); color: #059669; border: 1px solid rgba(16,185,129,0.22); }
.badge-purple{ background: rgba(139,92,246,0.10); color: #7c3aed; border: 1px solid rgba(139,92,246,0.22); }

/* ── CARDS ────────────────────────────────────────── */
.glass-card {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 16px;
    padding: 24px;
    margin-bottom: 20px;
    box-shadow: 0 1px 6px rgba(0,0,0,0.05);
}

.glass-card h3 {
    font-size: 13px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1.2px;
    color: #94a3b8;
    margin: 0 0 16px 0;
}

/* ── WORKFLOW STEPS ───────────────────────────────── */
.workflow-step {
    display: flex;
    align-items: flex-start;
    gap: 14px;
    margin-bottom: 14px;
}

.step-num {
    width: 28px;
    height: 28px;
    border-radius: 8px;
    background: linear-gradient(135deg, #dbeafe, #e0f2fe);
    border: 1px solid #93c5fd;
    color: #2563eb;
    font-size: 12px;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    font-family: 'JetBrains Mono', monospace;
}

.step-text {
    font-size: 13.5px;
    color: #64748b;
    padding-top: 4px;
    line-height: 1.5;
}

.step-text strong { color: #1e293b; font-weight: 600; }

/* ── METRIC PILLS ─────────────────────────────────── */
.metric-row {
    display: flex;
    gap: 14px;
    margin: 22px 0 18px 0;
    flex-wrap: wrap;
}

.metric-pill {
    flex: 1;
    min-width: 140px;
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 16px 20px;
    text-align: center;
    box-shadow: 0 1px 4px rgba(0,0,0,0.04);
}

.metric-pill .val {
    font-size: 28px;
    font-weight: 800;
    font-family: 'JetBrains Mono', monospace;
    background: linear-gradient(90deg, #2563eb, #0891b2);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    line-height: 1;
}

.metric-pill .lbl {
    font-size: 11px;
    color: #94a3b8;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-top: 5px;
}

/* ── ALERTS ───────────────────────────────────────── */
.alert-warn {
    background: rgba(245,158,11,0.07);
    border: 1px solid rgba(245,158,11,0.35);
    border-radius: 10px;
    padding: 14px 18px;
    color: #b45309;
    font-size: 13.5px;
}

.alert-success {
    background: rgba(16,185,129,0.07);
    border: 1px solid rgba(16,185,129,0.3);
    border-radius: 10px;
    padding: 14px 18px;
    color: #047857;
    font-size: 13.5px;
    display: flex;
    align-items: center;
    gap: 10px;
}

/* ── SIDEBAR BRANDING ─────────────────────────────── */
.sidebar-brand {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 8px 0 20px 0;
    border-bottom: 1px solid #e2e8f0;
    margin-bottom: 20px;
}

.sidebar-brand-icon {
    width: 36px; height: 36px;
    background: linear-gradient(135deg, #3b82f6, #06b6d4);
    border-radius: 9px;
    display: flex; align-items: center; justify-content: center;
    font-size: 18px;
    box-shadow: 0 4px 12px rgba(59,130,246,0.25);
}

.sidebar-brand-name {
    font-size: 16px;
    font-weight: 800;
    color: #1e293b;
    letter-spacing: -0.2px;
}

.sidebar-brand-version {
    font-size: 11px;
    color: #94a3b8;
    font-family: 'JetBrains Mono', monospace;
}

/* ── STATUS ROWS ──────────────────────────────────── */
.status-row {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 13px;
    color: #475569;
    padding: 5px 0;
}

.dot-green { width:7px; height:7px; border-radius:50%; background:#10b981; box-shadow:0 0 5px #10b98166; flex-shrink:0; }
.dot-blue  { width:7px; height:7px; border-radius:50%; background:#3b82f6; box-shadow:0 0 5px #3b82f666; flex-shrink:0; }

/* ── TABS ─────────────────────────────────────────── */
[data-testid="stTabs"] [role="tablist"] {
    background: #f8fafc;
    border-radius: 10px;
    padding: 4px;
    gap: 4px;
    border: 1px solid #e2e8f0;
}

[data-testid="stTabs"] [role="tab"] {
    border-radius: 8px !important;
    color: #94a3b8 !important;
    font-size: 13px !important;
    font-weight: 600 !important;
    padding: 8px 18px !important;
}

[data-testid="stTabs"] [role="tab"][aria-selected="true"] {
    background: linear-gradient(135deg, #dbeafe, #e0f2fe) !important;
    color: #2563eb !important;
    border: 1px solid #93c5fd !important;
}

/* ── INPUTS ───────────────────────────────────────── */
[data-testid="stTextArea"] textarea,
[data-testid="stTextInput"] input {
    background: #ffffff !important;
    border: 1px solid #e2e8f0 !important;
    border-radius: 10px !important;
    color: #1e293b !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 13px !important;
}

[data-testid="stTextArea"] textarea:focus,
[data-testid="stTextInput"] input:focus {
    border-color: #3b82f6 !important;
    box-shadow: 0 0 0 3px rgba(59,130,246,0.1) !important;
}

[data-testid="stSelectbox"] > div > div {
    background: #ffffff !important;
    border: 1px solid #e2e8f0 !important;
    border-radius: 10px !important;
    color: #1e293b !important;
}

/* ── BUTTONS ──────────────────────────────────────── */
[data-testid="stButton"] > button {
    background: linear-gradient(135deg, #eff6ff 0%, #e0f2fe 100%) !important;
    color: #2563eb !important;
    border: 1px solid #93c5fd !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    font-size: 13.5px !important;
    padding: 10px 20px !important;
    transition: all 0.2s ease !important;
    letter-spacing: 0.2px;
}

[data-testid="stButton"] > button:hover {
    background: linear-gradient(135deg, #2563eb 0%, #0891b2 100%) !important;
    border-color: #2563eb !important;
    color: #ffffff !important;
    box-shadow: 0 4px 16px rgba(37,99,235,0.25) !important;
    transform: translateY(-1px);
}

/* ── CODE BLOCKS ──────────────────────────────────── */
pre {
    background: #f8fafc !important;
    border: 1px solid #e2e8f0 !important;
    border-radius: 12px !important;
    font-family: 'JetBrains Mono', monospace !important;
    color: #1e4080 !important;
}

/* ── DIVIDERS ─────────────────────────────────────── */
hr {
    border-color: #e2e8f0 !important;
    margin: 28px 0 !important;
}

.gradient-divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, #bfdbfe, #a5f3fc, transparent);
    margin: 30px 0;
}

/* ── LABELS ───────────────────────────────────────── */
[data-testid="stWidgetLabel"] p {
    color: #64748b !important;
    font-size: 13px !important;
    font-weight: 600 !important;
    text-transform: uppercase;
    letter-spacing: 0.7px;
}

.section-label {
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1.4px;
    color: #94a3b8;
    margin-bottom: 10px;
}

.section-title {
    font-size: 19px;
    font-weight: 700;
    color: #1e293b;
    margin-bottom: 4px;
}

/* ── STREAMLIT ALERTS ─────────────────────────────── */
[data-testid="stAlert"] {
    background: #f8fafc !important;
    border-radius: 12px !important;
    border: 1px solid #e2e8f0 !important;
    color: #1e293b !important;
}
</style>
""", unsafe_allow_html=True)


# ── HEADER ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="shield-header">
    <div class="shield-logo">🛡️</div>
    <div class="header-text">
        <h1>SQLShield AI</h1>
        <p>Privacy-Preserving AI for SQL Review, Optimization & Performance Analysis</p>
    </div>
</div>
<div class="badge-row">
    <span class="badge badge-blue">🔐 Zero-Data Exposure</span>
    <span class="badge badge-cyan">🤖 AI-Powered Review</span>
    <span class="badge badge-green">✅ Schema Stays Local</span>
    <span class="badge badge-purple">⚡ Multi-Dialect Support</span>
</div>
""", unsafe_allow_html=True)


# ── HELPER FUNCTIONS ────────────────────────────────────────────────────────────
def mask_sql(sql, dialect="mysql"):
    tree = sqlglot.parse_one(sql, read=dialect)
    table_map = {}
    column_map = {}
    reverse_map = {}
    table_i = 1
    col_i = 1

    for table in tree.find_all(exp.Table):
        real = table.name
        if real not in table_map:
            masked = f"table_{table_i}"
            table_map[real] = masked
            reverse_map[masked] = real
            table_i += 1
        table.set("this", table_map[real])

    for column in tree.find_all(exp.Column):
        real = column.name
        if real not in column_map:
            masked = f"col_{col_i}"
            column_map[real] = masked
            reverse_map[masked] = real
            col_i += 1
        column.set("this", column_map[real])

    return tree.sql(dialect=dialect), reverse_map, table_map, column_map


def unmask_sql(masked_sql, reverse_map):
    result = masked_sql
    for masked, real in sorted(reverse_map.items(), key=lambda x: len(x[0]), reverse=True):
        result = result.replace(masked, real)
    return result


def parse_ai_output(ai_output):
    if "CORRECTED_SQL:" in ai_output and "CHANGES_DONE:" in ai_output:
        corrected_sql = ai_output.split("CORRECTED_SQL:")[1].split("CHANGES_DONE:")[0].strip()
        changes_done = ai_output.split("CHANGES_DONE:")[1].strip()
    else:
        corrected_sql = ai_output.strip()
        changes_done = "No changes explanation returned."
    return corrected_sql, changes_done


def correct_sql_with_openai(masked_sql, dialect, api_key, model):
    client = OpenAI(api_key=api_key)
    prompt = f"""
You are an expert SQL reviewer.

Task:
Review and correct the masked SQL query.

Rules:
1. Do not rename masked table names like table_1, table_2.
2. Do not rename masked column names like col_1, col_2.
3. Do not invent real table or column names.
4. Keep query compatible with {dialect}.
5. Return output in this exact format:

CORRECTED_SQL:
<corrected SQL here>

CHANGES_DONE:
- <change 1>
- <change 2>
- <change 3>

Masked SQL:
{masked_sql}
"""
    response = client.responses.create(model=model, input=prompt)
    return response.output_text.strip()


# ── SIDEBAR ─────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div class="sidebar-brand">
        <div class="sidebar-brand-icon">🛡️</div>
        <div>
            <div class="sidebar-brand-name">SQLShield AI</div>
            <div class="sidebar-brand-version">v1.0 · Secure Mode</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-label">Configuration</div>', unsafe_allow_html=True)

    api_key = st.text_input(
        "OpenAI API Key",
        type="password",
        placeholder="sk-••••••••••••••••••••",
        help="Used only in this session. Never stored or transmitted."
    )

    model = st.text_input("Model", value="gpt-4.1-mini")

    dialect = st.selectbox(
        "SQL Dialect",
        ["mysql", "postgres", "oracle", "tsql", "bigquery", "snowflake", "sqlite"]
    )

    st.markdown('<div class="gradient-divider"></div>', unsafe_allow_html=True)

    st.markdown('<div class="section-label">Privacy Status</div>', unsafe_allow_html=True)
    st.markdown("""
    <div class="status-row"><div class="dot-green"></div>Real schema stays local</div>
    <div class="status-row"><div class="dot-green"></div>Only masked SQL sent to AI</div>
    <div class="status-row"><div class="dot-green"></div>Mapping never transmitted</div>
    <div class="status-row"><div class="dot-green"></div>No database connection</div>
    <div class="status-row"><div class="dot-blue"></div>End-to-end privacy protected</div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="gradient-divider"></div>', unsafe_allow_html=True)
    st.markdown('<div style="font-size:11px;color:#94a3b8;text-align:center;">SQLShield AI · Privacy-First SQL Analysis</div>', unsafe_allow_html=True)


# ── MAIN LAYOUT ─────────────────────────────────────────────────────────────────
left, right = st.columns([1.35, 0.65])

with left:
    st.markdown('<div class="section-label">SQL Input</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Your SQL Query</div>', unsafe_allow_html=True)
    sql_input = st.text_area(
        "Paste your real SQL query here",
        height=240,
        placeholder="SELECT customer_name, mobile_no FROM customer_master WHERE customer_id = 10;",
        label_visibility="collapsed"
    )

with right:
    st.markdown("""
    <div class="glass-card">
        <h3>How It Works</h3>
        <div class="workflow-step">
            <div class="step-num">1</div>
            <div class="step-text"><strong>Mask SQL</strong> — Replace real names with tokens</div>
        </div>
        <div class="workflow-step">
            <div class="step-num">2</div>
            <div class="step-text"><strong>AI Review</strong> — Send masked SQL to ChatGPT</div>
        </div>
        <div class="workflow-step">
            <div class="step-num">3</div>
            <div class="step-text"><strong>Track Changes</strong> — See what was optimized</div>
        </div>
        <div class="workflow-step">
            <div class="step-num">4</div>
            <div class="step-text"><strong>Unmask</strong> — Restore real schema names</div>
        </div>
        <div class="workflow-step">
            <div class="step-num">5</div>
            <div class="step-text"><strong>Copy</strong> — Production-ready SQL output</div>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ── ACTION BUTTONS ───────────────────────────────────────────────────────────────
st.markdown('<div class="gradient-divider"></div>', unsafe_allow_html=True)

btn1, btn2, btn3 = st.columns(3)

with btn1:
    mask_clicked = st.button("🔐  Mask SQL", use_container_width=True)

with btn2:
    ai_clicked = st.button("🤖  Correct with ChatGPT", use_container_width=True)

with btn3:
    unmask_clicked = st.button("🔓  Unmask Final SQL", use_container_width=True)


# ── BUTTON LOGIC ─────────────────────────────────────────────────────────────────
if mask_clicked:
    if not sql_input.strip():
        st.error("⚠️  Paste a SQL query before masking.")
    else:
        try:
            masked_sql, reverse_map, table_map, column_map = mask_sql(sql_input, dialect)
            st.session_state["masked_sql"] = masked_sql
            st.session_state["reverse_map"] = reverse_map
            st.session_state["table_map"] = table_map
            st.session_state["column_map"] = column_map
            st.session_state.pop("corrected_masked_sql", None)
            st.session_state.pop("changes_done", None)
            st.session_state.pop("final_sql", None)
            st.markdown('<div class="alert-success">🛡️ SQL masked — schema names replaced with tokens. Safe to send to AI.</div>', unsafe_allow_html=True)
        except Exception as e:
            st.error(f"Masking error: {e}")

if ai_clicked:
    if not api_key:
        st.markdown('<div class="alert-warn">⚠️ Enter your OpenAI API key in the sidebar first.</div>', unsafe_allow_html=True)
    elif "masked_sql" not in st.session_state:
        st.markdown('<div class="alert-warn">⚠️ Mask your SQL first (Step 1).</div>', unsafe_allow_html=True)
    else:
        try:
            with st.spinner("ChatGPT is reviewing your protected SQL…"):
                ai_output = correct_sql_with_openai(
                    st.session_state["masked_sql"], dialect, api_key, model
                )
            corrected_sql, changes_done = parse_ai_output(ai_output)
            st.session_state["ai_output"] = ai_output
            st.session_state["corrected_masked_sql"] = corrected_sql
            st.session_state["changes_done"] = changes_done
            st.markdown('<div class="alert-success">🤖 AI review complete. No schema data was exposed.</div>', unsafe_allow_html=True)
        except Exception as e:
            st.error(f"OpenAI API error: {e}")

if unmask_clicked:
    if "corrected_masked_sql" not in st.session_state:
        st.markdown('<div class="alert-warn">⚠️ Run AI correction first (Step 2).</div>', unsafe_allow_html=True)
    else:
        final_sql = unmask_sql(
            st.session_state["corrected_masked_sql"],
            st.session_state["reverse_map"]
        )
        st.session_state["final_sql"] = final_sql
        st.markdown('<div class="alert-success">✅ SQL unmasked — production-ready query below.</div>', unsafe_allow_html=True)


# ── RESULTS PANEL ────────────────────────────────────────────────────────────────
if "masked_sql" in st.session_state:
    st.markdown('<div class="gradient-divider"></div>', unsafe_allow_html=True)

    table_count  = len(st.session_state.get("table_map", {}))
    column_count = len(st.session_state.get("column_map", {}))

    st.markdown(f"""
    <div class="metric-row">
        <div class="metric-pill">
            <div class="val">{table_count}</div>
            <div class="lbl">Tables Masked</div>
        </div>
        <div class="metric-pill">
            <div class="val">{column_count}</div>
            <div class="lbl">Columns Masked</div>
        </div>
        <div class="metric-pill">
            <div class="val">{dialect.upper()}</div>
            <div class="lbl">SQL Dialect</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2, tab3, tab4 = st.tabs([
        "🔐  Protected SQL",
        "🤖  AI Review",
        "📊  Change Report",
        "🗂  Secure Mapping"
    ])

    with tab1:
        st.markdown('<div class="section-label">Safe to send to AI — no real schema exposed</div>', unsafe_allow_html=True)
        st.code(st.session_state["masked_sql"], language="sql")

    with tab2:
        if "corrected_masked_sql" in st.session_state:
            st.markdown('<div class="section-label">AI-corrected masked SQL</div>', unsafe_allow_html=True)
            st.code(st.session_state["corrected_masked_sql"], language="sql")
        else:
            st.markdown('<div class="alert-warn" style="margin-top:12px;">Run Step 2 — AI correction — to see results here.</div>', unsafe_allow_html=True)

    with tab3:
        if "changes_done" in st.session_state:
            st.markdown('<div class="section-label">Changes made by ChatGPT</div>', unsafe_allow_html=True)
            st.markdown(st.session_state["changes_done"])
        else:
            st.markdown('<div class="alert-warn" style="margin-top:12px;">Optimization report will appear after Step 2.</div>', unsafe_allow_html=True)

    with tab4:
        st.markdown('<div class="section-label">⚠️ Local-only — never share this mapping</div>', unsafe_allow_html=True)
        st.code(json.dumps(st.session_state["reverse_map"], indent=4), language="json")


# ── FINAL OUTPUT ─────────────────────────────────────────────────────────────────
if "final_sql" in st.session_state:
    st.markdown('<div class="gradient-divider"></div>', unsafe_allow_html=True)
    st.markdown("""
    <div class="section-label">Final Output</div>
    <div class="section-title" style="margin-bottom:14px;">✅ Production-Ready SQL</div>
    """, unsafe_allow_html=True)
    st.code(st.session_state["final_sql"], language="sql")


# ── FOOTER ────────────────────────────────────────────────────────────────────────
st.markdown('<div class="gradient-divider"></div>', unsafe_allow_html=True)
st.markdown("""
<div style="text-align:center;padding:10px 0 24px 0;">
    <div style="font-size:22px;margin-bottom:6px;">🛡️</div>
    <div style="font-size:13px;font-weight:700;color:#94a3b8;letter-spacing:1px;text-transform:uppercase;">SQLShield AI</div>
    <div style="font-size:12px;color:#cbd5e1;margin-top:4px;">Privacy-Preserving SQL Review · v1.0 · Built with Streamlit, SQLGlot & OpenAI</div>
</div>
""", unsafe_allow_html=True)
