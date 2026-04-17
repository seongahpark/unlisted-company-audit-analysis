"""
ui_main.py — Main content area: hero banner, analysis tabs, and risk infographic.
"""

from __future__ import annotations

import streamlit as st
import streamlit.components.v1 as components

from modules.llm_engine  import PROMPTS
from modules.infographic import build_infographic_html


# ── Tab definitions ─────────────────────────────────────────────────────────
TAB_META = [
    ("🏢", "사업 기초 이해",       "Business Model & Key Accounting Policies"),
    ("💰", "현금흐름 및 차입금",   "Cash Flow & Debt Structure"),
    ("📋", "매출채권",             "Trade Receivables & Credit Quality"),
    ("📦", "재고자산",             "Inventory Valuation & Allowances"),
    ("⚖️", "우발부채",             "Contingent Liabilities & Provisions"),
    ("🔍", "회계정책 및 공정가치", "Fair Value & Impairment Assumptions"),
]


def render_main() -> None:
    """Render the full main area."""
    _render_hero()

    # Strict Fetch: Use live_report_text if REAL, otherwise fallback to demo report_text
    data_source = st.session_state.get("data_source", "UNKNOWN")
    if data_source == "REAL":
        active_report_str = st.session_state.get("live_report_text")
    else:
        active_report_str = st.session_state.get("report_text")

    if not active_report_str:
        _render_empty_state()
        return

    # ── Key metrics row ──────────────────────────────────────────────────────
    _render_metrics_row()

    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

    # ── Risk Infographic ─────────────────────────────────────────────────────
    _render_risk_infographic(active_report_str)

    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

    # ── Analysis Tabs ────────────────────────────────────────────────────────
    st.markdown("## 📑 주석 분석 엔진")
    st.caption("각 탭을 클릭하면 해당 영역의 AI 분석이 시작됩니다.")

    tab_labels = [f"{icon} {name}" for icon, name, _ in TAB_META]
    tabs = st.tabs(tab_labels)

    for tab_widget, (icon, name, subtitle) in zip(tabs, TAB_META):
        with tab_widget:
            _render_analysis_tab(name, subtitle, active_report_str)


# ── Private helpers ──────────────────────────────────────────────────────────

def _render_hero() -> None:
    corp_name   = st.session_state.get("corp_name",  "")
    data_source = st.session_state.get("data_source", "UNKNOWN")
    corp_loaded = bool(corp_name)

    # ── Status indicators ────────────────────────────────────────────────────
    if corp_loaded:
        if data_source == "REAL":
            status_html = f'<span class="status-badge badge-green">✅ {corp_name} — DART 실시간 데이터 로드</span>'
        else:
            status_html = f'<span class="status-badge badge-purple">👾 {corp_name} — 데모 데이터 로드</span>'
    else:
        status_html = '<span class="status-badge badge-blue">⬅ 사이드바에서 기업을 선택하세요</span>'

    st.markdown(
        f"""
        <div class="dash-header">
          <h1>📊 DART 감사보고서 리스크 분석 대시보드</h1>
          <p>비상장기업 외부감사보고서 자동 수집 · AI 주석 분석 · 종합 리스크 시각화</p>
          <div style="margin-top:1rem;">{status_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_empty_state() -> None:
    st.markdown(
        """
        <div style="text-align:center; padding:5rem 2rem;
                    background:rgba(255,255,255,0.02);
                    border:1px dashed rgba(255,255,255,0.1);
                    border-radius:16px; margin-top:2rem;">
          <div style="font-size:4rem; margin-bottom:1rem;">🔎</div>
          <h3 style="color:#58a6ff; font-size:1.2rem; margin-bottom:0.5rem;">
            감사보고서를 수집해 주세요
          </h3>
          <p style="color:#8b949e; max-width:480px; margin:0 auto; font-size:0.9rem;">
            좌측 사이드바에서 분석할 비상장기업을 선택하거나 직접 입력한 후,
            <strong style="color:#e6edf3;">보고서 수집 및 분석 시작</strong> 버튼을 클릭하세요.
            <br/><br/>API 키가 없어도 <strong style="color:#e6edf3;">데모 데이터 로드</strong>로
            대시보드 기능을 미리 체험할 수 있습니다.
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_metrics_row() -> None:
    """Show top-level KPI metrics from session state or demo data."""
    from modules.llm_engine import _DEMO_RISK_DATA

    # Use cached risk data if available
    is_real = st.session_state.get("data_source") == "REAL"
    if st.session_state.get("_risk_data"):
        rd = st.session_state["_risk_data"]
    elif is_real:
        rd = {}  # Don't show demo data if we are analyzing a real report
    else:
        rd = _DEMO_RISK_DATA

    corp_name = st.session_state.get("corp_name", "—")
    rcept_no  = st.session_state.get("rcept_no",  "—")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("🏢 분석 기업",    corp_name)
    with col2:
        dr = rd.get("debt_ratio", "—")
        dr_str = f"{dr:.0f}%" if isinstance(dr, (int, float)) and dr else "—"
        st.metric("📊 부채비율",      dr_str,
                  delta="⚠ 200% 초과" if isinstance(dr, (int, float)) and dr > 200 else None,
                  delta_color="inverse")
    with col3:
        bd = rd.get("borrowing_dependence", "—")
        bd_str = f"{bd:.0f}%" if isinstance(bd, (int, float)) and bd else "—"
        st.metric("💳 차입금 의존도", bd_str,
                  delta="⚠ 40% 초과" if isinstance(bd, (int, float)) and bd > 40 else None,
                  delta_color="inverse")
    with col4:
        pl = rd.get("provision_level", "—")
        pl_str = f"{pl:.1f}%" if isinstance(pl, (int, float)) and pl else "—"
        st.metric("🛡 충당금 설정률", pl_str)


def _render_analysis_tab(tab_name: str, subtitle: str, report_text: str) -> None:
    """Render an individual analysis tab with lazy LLM invocation."""
    st.markdown(
        f"""
        <div style="margin-bottom:1rem;">
          <div style="color:#8b949e;font-size:0.78rem;letter-spacing:0.05em;
                      text-transform:uppercase;margin-bottom:2px;">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    cache: dict = st.session_state.get("analysis_cache", {})

    # ── Use cached result if exists ───────────────────────────────────────────
    if tab_name in cache:
        # ── Bug 3 fix: render markdown properly, not inside a raw HTML wrapper
        st.markdown(cache[tab_name], unsafe_allow_html=True)
        return

    # ── Bug 4 fix: wider column ratio [2, 3] so button text never wraps ───────
    col_btn, col_info = st.columns([2, 3])
    with col_btn:
        btn_key    = f"btn_analyze_{tab_name}"
        do_analyze = st.button(
            "🤖 AI 분석 실행",
            key=btn_key,
            use_container_width=True,   # already present — kept for safety
        )

    with col_info:
        st.caption(
            f"보고서 텍스트 `{len(report_text):,}자` 를 GPT-4o로 분석합니다. "
            "최초 실행 후 결과가 캐시됩니다."
        )

    if do_analyze:
        llm: object = st.session_state.get("llm_engine")
        if not llm:
            st.warning("OpenAI API 키가 설정되지 않았습니다. 데모 분석 결과를 표시합니다.")
            from modules.llm_engine import LLMEngine
            llm = LLMEngine("", "")  # demo mode

        with st.spinner(f"'{tab_name}' 분석 중… (수십 초 소요될 수 있습니다)"):
            result = llm.analyze_tab(tab_name, report_text)

        # ── Bug 2 fix: write to session_state BEFORE rerun so data survives ──
        cache[tab_name] = result
        st.session_state["analysis_cache"] = cache

        # ── Bug 3 fix: use st.markdown for proper rendering ───────────────────
        st.markdown(result, unsafe_allow_html=True)
        st.rerun()   # re-render to show from cache branch above

    else:
        st.info(
            "위 버튼을 클릭하여 이 영역의 AI 분석을 시작하세요. "
            "결과는 탭 전환 후에도 유지됩니다.",
            icon="💡",
        )


def _render_risk_infographic(report_text: str) -> None:
    """Render the comprehensive risk infographic section."""
    st.markdown("## 🎯 종합 리스크 인포그래픽")
    st.caption("LLM이 감사보고서에서 시장·신용·유동성 리스크를 종합적으로 추출합니다.")

    # ── Bug 4 fix: wider [2, 3] column ratio so button text fits on one line ──
    col_gen, col_info = st.columns([2, 3])
    with col_gen:
        regen = st.button(
            "🔄 인포그래픽 생성/갱신",
            key="btn_infographic",
            use_container_width=True,
        )
    with col_info:
        st.caption("최초 생성 후 캐시됩니다. 새 보고서 수집 시 자동 초기화됩니다.")

    # ── Bug 2 fix: generate ONLY on explicit button click, never on bare page load
    if regen:
        llm: object = st.session_state.get("llm_engine")
        corp_name   = st.session_state.get("corp_name", "분석 기업")

        if not llm:
            from modules.llm_engine import LLMEngine
            llm = LLMEngine("", "")  # demo mode

        with st.spinner("리스크 데이터 추출 및 인포그래픽 생성 중…"):
            risk_data: dict = llm.synthesize_risk(report_text)
            # ── Bug 2 fix: persist to session_state BEFORE st.rerun()
            st.session_state["_risk_data"] = risk_data
            html = build_infographic_html(risk_data, corp_name)
            st.session_state["risk_html"] = html

        st.success("✅ 인포그래픽 생성 완료!")
        st.rerun()

    # ── Bug 3 fix: use components.html (not st.write/st.text) for raw HTML ────
    risk_html = st.session_state.get("risk_html")
    if risk_html:
        components.html(risk_html, height=800, scrolling=True)
    else:
        st.info(
            "위 버튼을 클릭하여 종합 리스크 인포그래픽을 생성하세요.",
            icon="🎯",
        )
