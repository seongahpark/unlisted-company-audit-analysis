"""
styles.py — Global CSS injected into the Streamlit app via st.markdown.

Design: Dark mode · glassmorphism panels · Korean serif accents
"""

import streamlit as st

_CSS = """
<style>
/* ── Google Fonts ──────────────────────────────────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Noto+Sans+KR:wght@300;400;500;700&display=swap');

/* ── CSS Variables ─────────────────────────────────────────────────────── */
:root {
  --bg-primary:    #0d1117;
  --bg-panel:      rgba(22, 27, 34, 0.85);
  --bg-glass:      rgba(255,255,255,0.04);
  --border:        rgba(255,255,255,0.10);
  --accent-blue:   #58a6ff;
  --accent-green:  #3fb950;
  --accent-yellow: #d29922;
  --accent-red:    #f85149;
  --text-primary:  #e6edf3;
  --text-muted:    #8b949e;
  --radius-lg:     16px;
  --radius-md:     10px;
  --shadow:        0 8px 32px rgba(0,0,0,0.4);
}

/* ── Base ───────────────────────────────────────────────────────────────── */
html, body, [class*="css"] {
  font-family: 'Inter', 'Noto Sans KR', sans-serif !important;
}

.stApp {
  background: linear-gradient(135deg, #0d1117 0%, #131920 50%, #0d1520 100%);
  min-height: 100vh;
}

/* ── Sidebar ────────────────────────────────────────────────────────────── */
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #0d1117 0%, #111827 100%) !important;
  border-right: 1px solid var(--border);
}
[data-testid="stSidebar"] .stMarkdown h3 {
  color: var(--accent-blue);
  font-size: 0.85rem;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  margin-bottom: 0.5rem;
}

/* ── Tabs ───────────────────────────────────────────────────────────────── */
.stTabs [data-baseweb="tab-list"] {
  background: var(--bg-glass);
  border-radius: var(--radius-md);
  border: 1px solid var(--border);
  padding: 4px;
  gap: 4px;
}
.stTabs [data-baseweb="tab"] {
  background: transparent;
  color: var(--text-muted) !important;
  border-radius: 8px;
  font-size: 0.82rem;
  font-weight: 500;
  transition: all 0.2s ease;
}
.stTabs [aria-selected="true"] {
  background: var(--accent-blue) !important;
  color: #fff !important;
}

/* ── Buttons ────────────────────────────────────────────────────────────── */
.stButton > button {
  background: linear-gradient(135deg, #1f6feb 0%, #388bfd 100%);
  color: #fff;
  border: none;
  border-radius: var(--radius-md);
  font-weight: 600;
  font-size: 0.9rem;
  letter-spacing: 0.02em;
  padding: 0.6rem 1.4rem;
  transition: all 0.25s ease;
  box-shadow: 0 4px 15px rgba(31,111,235,0.4);
}
.stButton > button:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(31,111,235,0.6);
  background: linear-gradient(135deg, #388bfd 0%, #58a6ff 100%);
}

/* ── Text inputs / selects ─────────────────────────────────────────────── */
.stTextInput > div > div > input,
.stSelectbox > div > div > div {
  background: var(--bg-glass) !important;
  border: 1px solid var(--border) !important;
  color: var(--text-primary) !important;
  border-radius: var(--radius-md) !important;
}

/* ── Metric cards ───────────────────────────────────────────────────────── */
[data-testid="stMetric"] {
  background: var(--bg-glass);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  padding: 1rem 1.2rem;
  backdrop-filter: blur(10px);
}
[data-testid="stMetricLabel"] { color: var(--text-muted) !important; font-size:0.78rem; }
[data-testid="stMetricValue"] { color: var(--text-primary) !important; }

/* ── Info / warning / success banners ────────────────────────────────────── */
.stAlert {
  border-radius: var(--radius-md) !important;
  border: none !important;
  backdrop-filter: blur(8px);
}

/* ── Spinner ─────────────────────────────────────────────────────────────── */
.stSpinner > div {
  border-top-color: var(--accent-blue) !important;
}

/* ── Scrollbars ───────────────────────────────────────────────────────────── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: var(--text-muted); }

/* ── Dashboard hero header ────────────────────────────────────────────── */
.dash-header {
  background: linear-gradient(135deg, rgba(31,111,235,0.15) 0%, rgba(63,185,80,0.08) 100%);
  border: 1px solid rgba(88,166,255,0.2);
  border-radius: var(--radius-lg);
  padding: 2rem 2.5rem;
  margin-bottom: 1.5rem;
  backdrop-filter: blur(12px);
}
.dash-header h1 {
  font-size: 1.8rem;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 0.4rem 0;
  line-height: 1.3;
}
.dash-header p {
  color: var(--text-muted);
  margin: 0;
  font-size: 0.9rem;
}

/* ── Status badge ─────────────────────────────────────────────────────── */
.status-badge {
  display: inline-block;
  padding: 0.25rem 0.75rem;
  border-radius: 999px;
  font-size: 0.75rem;
  font-weight: 600;
  letter-spacing: 0.05em;
}
.badge-green  { background: rgba(63,185,80,0.15);  color: #3fb950; border: 1px solid rgba(63,185,80,0.3); }
.badge-yellow { background: rgba(210,153,34,0.15); color: #d29922; border: 1px solid rgba(210,153,34,0.3); }
.badge-red    { background: rgba(248,81,73,0.15);  color: #f85149; border: 1px solid rgba(248,81,73,0.3); }
.badge-blue   { background: rgba(88,166,255,0.15); color: #58a6ff; border: 1px solid rgba(88,166,255,0.3); }

/* ── Section divider  ─────────────────────────────────────────────────── */
.section-divider {
  height: 1px;
  background: linear-gradient(90deg, transparent, var(--border), transparent);
  margin: 1.5rem 0;
}

/* ── Analysis content panel ───────────────────────────────────────────── */
.analysis-panel {
  background: var(--bg-glass);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 1.5rem;
  backdrop-filter: blur(8px);
  margin-top: 1rem;
}
</style>
"""


def inject_global_styles() -> None:
    """Call this once at app startup to inject all global CSS."""
    st.markdown(_CSS, unsafe_allow_html=True)
