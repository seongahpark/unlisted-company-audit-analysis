"""
DART Audit Report Analysis & Risk Visualization Dashboard
For Unlisted Korean Companies

Author  : Senior Financial Data Engineer
Stack   : Streamlit · OpenDartReader · OpenAI · HTML/CSS Infographics
"""

import streamlit as st

# ── Page Config (must be first Streamlit call) ───────────────────────────────
st.set_page_config(
    page_title="비상장기업 감사보고서 리스크 대시보드",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Internal modules ─────────────────────────────────────────────────────────
from modules.config      import load_config
from modules.dart_client import DartClient
from modules.llm_engine  import LLMEngine
from modules.ui_sidebar  import render_sidebar
from modules.ui_main     import render_main
from modules.styles      import inject_global_styles

# ── Bootstrap ────────────────────────────────────────────────────────────────
inject_global_styles()
cfg = load_config()

# ── Session-state defaults ────────────────────────────────────────────────────
defaults = {
    "report_text":     None,   # raw extracted audit-report text
    "corp_name":       None,   # selected company name
    "corp_code":       None,   # DART corp code
    "rcept_no":        None,   # reception number of the report
    "analysis_cache":  {},     # keyed by tab name
    "risk_html":       None,   # rendered infographic HTML
    "dart_client":     None,
    "llm_engine":      None,
    # ── Bug 1 fix: store live key state here so sidebar badges always reflect
    #    the current session value, not the frozen startup cfg dict.
    "dart_api_key":    cfg.get("dart_api_key", ""),
    "openai_api_key":  cfg.get("openai_api_key", ""),
    "_risk_data":      None,   # cached risk dict for KPI row
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# Sync cfg → session_state on first load (keys exist in .env / st.secrets)
if cfg.get("dart_api_key") and not st.session_state["dart_api_key"]:
    st.session_state["dart_api_key"] = cfg["dart_api_key"]
if cfg.get("openai_api_key") and not st.session_state["openai_api_key"]:
    st.session_state["openai_api_key"] = cfg["openai_api_key"]

# ── Instantiate clients if keys are present ───────────────────────────────────
if cfg["dart_api_key"] and st.session_state["dart_client"] is None:
    st.session_state["dart_client"] = DartClient(cfg["dart_api_key"])

if cfg["openai_api_key"] and st.session_state["llm_engine"] is None:
    st.session_state["llm_engine"] = LLMEngine(cfg["openai_api_key"], cfg.get("openai_model", "gpt-4o"))

# ── Render UI ─────────────────────────────────────────────────────────────────
render_sidebar(cfg)
render_main()
