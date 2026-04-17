"""
ui_sidebar.py — Sidebar UI: API key management and DART report fetching.
"""

from __future__ import annotations

import streamlit as st


# ── Known unlisted companies (pre-populated examples) ────────────────────────
PRESET_COMPANIES = [
    "직접 입력",
    "비바리퍼블리카",
    "두나무홀딩스",
    "크래프톤",
    "카카오페이",
    "무신사",
    "컬리",
    "야놀자",
    "오아시스마켓",
    "지마켓글로벌",
]


def render_sidebar(cfg: dict) -> None:
    """Render the full sidebar UI."""
    with st.sidebar:
        # ── Logo / Title ──────────────────────────────────────────────────────
        st.markdown(
            """
            <div style="text-align:center; padding: 1.5rem 0 1rem 0;">
              <div style="font-size:2.5rem;">📊</div>
              <h2 style="color:#58a6ff; font-size:1rem; font-weight:700;
                         letter-spacing:0.05em; margin:0.3rem 0 0.1rem 0;">
                DART 감사보고서
              </h2>
              <p style="color:#8b949e; font-size:0.75rem; margin:0;">
                비상장기업 리스크 분석 대시보드
              </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.divider()

        # ── API Keys section ─────────────────────────────────────────────────
        st.markdown("### 🔑 API 키 설정")

        # ── Status Badges (Actual connection check)
        dart = st.session_state.get("dart_client")
        dart_ok = dart.is_valid if dart else False
        openai_ok = bool(st.session_state.get("openai_api_key"))

        col1, col2 = st.columns(2)
        with col1:
            if dart_ok:
                st.markdown('<span class="status-badge badge-green">✅ DART 연결됨</span>', unsafe_allow_html=True)
            else:
                st.markdown('<span class="status-badge badge-red">❌ DART 미연결</span>', unsafe_allow_html=True)
                if dart and dart.error_message:
                    st.caption(f":red[{dart.error_message}]")
        with col2:
            status_oai = "✅ OpenAI" if openai_ok else "❌ OpenAI"
            badge_class = "badge-green" if openai_ok else "badge-red"
            st.markdown(f'<span class="status-badge {badge_class}">{status_oai}</span>', unsafe_allow_html=True)

        # ── Bug 1 Fix: Always visible and editable API Key inputs
        with st.expander("🔧 API 키 관리", expanded=not (dart_ok and openai_ok)):
            st.caption("키를 입력하거나 수정할 수 있습니다. 입력 시 로컬에 암호화 저장되어 유지됩니다.")
            
            from modules.config import save_config

            # DART Key Input
            current_dart_key = st.session_state.get("dart_api_key", "")
            new_dart_input = st.text_input(
                "DART API Key",
                value=current_dart_key,
                type="password",
                key="dart_key_input_persist",
                placeholder="https://opendart.fss.or.kr 에서 발급",
            )
            if new_dart_input != current_dart_key:
                st.session_state["dart_api_key"] = new_dart_input
                from modules.dart_client import DartClient
                st.session_state["dart_client"] = DartClient(new_dart_input)
                save_config(new_dart_input, st.session_state.get("openai_api_key", ""))
                st.rerun()

            # OpenAI Key Input
            current_openai_key = st.session_state.get("openai_api_key", "")
            new_openai_input = st.text_input(
                "OpenAI API Key",
                value=current_openai_key,
                type="password",
                key="oai_key_input_persist",
                placeholder="sk-...",
            )
            if new_openai_input != current_openai_key:
                st.session_state["openai_api_key"] = new_openai_input
                from modules.llm_engine import LLMEngine
                current_model = st.session_state.get("openai_model", "gpt-4o")
                st.session_state["llm_engine"] = LLMEngine(new_openai_input, current_model)
                save_config(st.session_state.get("dart_api_key", ""), new_openai_input)
                st.rerun()

            model_sel = st.selectbox(
                "모델 선택",
                ["gpt-4o", "gpt-4o-mini", "gpt-4-turbo", "gpt-3.5-turbo"],
                key="model_select",
            )
            if new_openai_input != current_openai_key:
                st.session_state["openai_api_key"] = new_openai_input
                from modules.llm_engine import LLMEngine
                st.session_state["llm_engine"] = LLMEngine(new_openai_input, model_sel)
                st.rerun()

        st.divider()

        # ── Company Selection ────────────────────────────────────────────────
        st.markdown("### 🏢 기업 선택")

        company_choice = st.selectbox(
            "기업 선택",
            PRESET_COMPANIES,
            key="company_selectbox",
            label_visibility="collapsed",
        )

        corp_name = ""
        if company_choice == "직접 입력":
            corp_name = st.text_input(
                "기업명 직접 입력",
                key="corp_name_manual",
                placeholder="예: 토스뱅크, 오늘의집",
                label_visibility="collapsed",
            ).strip()
        else:
            corp_name = company_choice

        # ── Report year ──────────────────────────────────────────────────────
        report_year = st.selectbox(
            "보고서 기준연도",
            [2024, 2023, 2022, 2021],
            key="report_year",
        )

        st.divider()

        # ── Fetch Button ─────────────────────────────────────────────────────
        st.markdown("### 📥 감사보고서 수집")
        fetch_disabled = not corp_name
        if st.button(
            "🔍 보고서 수집 및 분석 시작",
            key="btn_fetch",
            disabled=fetch_disabled,
            use_container_width=True,
        ):
            _fetch_report(corp_name, report_year)

        # ── Current report status ─────────────────────────────────────────────
        if st.session_state.get("corp_name"):
            st.markdown(
                f"""
                <div style="margin-top:1rem; padding:0.8rem 1rem;
                            background:rgba(88,166,255,0.08);
                            border:1px solid rgba(88,166,255,0.2);
                            border-radius:10px;">
                  <div style="color:#8b949e; font-size:0.72rem; margin-bottom:0.3rem;">현재 로드된 보고서</div>
                  <div style="color:#e6edf3; font-weight:600; font-size:0.9rem;">
                    {st.session_state['corp_name']}
                  </div>
                  {'<div style="color:#8b949e;font-size:0.72rem;margin-top:0.2rem;">rcept: ' + st.session_state.get('rcept_no','—') + '</div>' if st.session_state.get('rcept_no') else ''}
                </div>
                """,
                unsafe_allow_html=True,
            )
            # ── Moved: Download button right under the status box
            _render_download_button()

        st.divider()

        # ── Demo mode hint ──────────────────────────────────────────────────
        st.info(
            "💡 **데모 모드**: API 키 없이도 샘플 데이터로 "
            "대시보드 기능을 미리 체험할 수 있습니다.",
            icon="ℹ️",
        )
        if st.button("🎮 데모 데이터 로드", key="btn_demo", use_container_width=True):
            _load_demo("비바리퍼블리카 (데모)")

        # ── Footer ───────────────────────────────────────────────────────────
        st.markdown(
            "<div style='color:#3d444d;font-size:0.68rem;text-align:center;margin-top:2rem;'>"
            "Data: DART Open API · LLM: OpenAI GPT-4o<br/>© 2025 DART Audit Analyzer"
            "</div>",
            unsafe_allow_html=True,
        )


# ── Private helpers ──────────────────────────────────────────────────────────

def _fetch_report(corp_name: str, year: int) -> None:
    """
    Fetch the DART report and store in session_state.
    Transparency Refactor: NO MORE SILENT FALLBACKS.
    """
    dart: object = st.session_state.get("dart_client")
    
    if not dart or not dart.is_valid:
        st.sidebar.error("❌ DART 연결이 활성화되지 않았습니다. API 키를 확인해 주세요.")
        if dart and dart.error_message:
             st.sidebar.caption(f"Error Detail: {dart.error_message}")
        return

    msg = st.sidebar.empty()
    msg.info(f"🔍 '{corp_name}' 검색 중...")

    with st.spinner(f"DART에서 '{corp_name}' 감사보고서 수집 중…"):
        try:
            # ── 1. Get corp code ────────────────────────────────────────────
            corp_code = dart.search_corp_code(corp_name)
            if not corp_code:
                st.sidebar.error(f"❌ '{corp_name}' 법인코드를 찾을 수 없습니다.")
                st.sidebar.info("해당 기업이 DART에 등록된 정확한 명칭인지 확인해 주세요.")
                return

            msg.info(f"✅ 법인코드 확인: {corp_code}")

            # ── 2. Get latest report metadata ───────────────────────────────
            report_meta = dart.get_latest_report(corp_code, year)
            if not report_meta or not report_meta.get("rcept_no"):
                st.sidebar.warning(f"⚠️ {year}년 감사보고서가 존재하지 않습니다.")
                st.sidebar.info("비상장사는 연 1회 감사보고서를 제출하므로 해당 연도 공시가 없을 수 있습니다.")
                return

            rcept_no = report_meta["rcept_no"]
            msg.info(f"✅ 보고서 번호 확인: {rcept_no}")

            # ── 3. Download and extract text ────────────────────────────────
            report_text, raw_bytes, raw_filename = dart.download_report_text(rcept_no)
            
            # Check if extraction actually returned real data
            if not report_text or report_text.strip() == "":
                st.sidebar.error("❌ 감사보고서 주석 파일은 있으나 텍스트 추출에 실패했습니다.")
                st.sidebar.info("PDF 보안 설정이나 파일 형식 문제일 수 있습니다.")
                return

            # ── 4. Persist Real Data ────────────────────────────────────────
            st.session_state["corp_name"]      = corp_name
            st.session_state["corp_code"]      = corp_code
            st.session_state["rcept_no"]       = rcept_no
            st.session_state["live_report_text"] = report_text # strictly named live variable
            st.session_state["raw_bytes"]      = raw_bytes
            st.session_state["raw_filename"]   = raw_filename or f"{rcept_no}_report.txt"
            st.session_state["data_source"]    = "REAL"  # ── MARK AS REAL DATA
            
            # EXPLICITLY OVERWRITE / DELETE DEMO VARIABLES
            if "report_text" in st.session_state:
                del st.session_state["report_text"]
            st.session_state["analysis_cache"] = {}   
            st.session_state["risk_html"]      = None  
            st.session_state["_risk_data"]     = None 

            msg.success(f"🎉 '{corp_name}' 실시간 수집 완료!")

        except Exception as exc:
            st.sidebar.error(f"❌ 수집 과정 중 기술적 오류: {str(exc)}")
            return

    st.rerun()


def _load_demo(label: str) -> None:
    """Load demo data without calling DART."""
    # Local demo text since we removed it from the global pipeline
    _demo_text = "[감사보고서 샘플 텍스트 — 실제 다운로드 결과로 대체됩니다]\n1. 회사의 개요\n당사는 국내 비상장 핀테크 기업으로..."
    st.session_state["corp_name"]      = label
    st.session_state["corp_code"]      = "DEMO"
    st.session_state["rcept_no"]       = "20241231DEMO"
    st.session_state["report_text"]    = _demo_text
    st.session_state["data_source"]    = "DEMO"  # ── MARK AS DEMO DATA
    st.session_state["raw_bytes"]      = None
    st.session_state["raw_filename"]   = None
    if "live_report_text" in st.session_state:
        del st.session_state["live_report_text"]
    st.session_state["analysis_cache"] = {}
    st.session_state["risk_html"]      = None
    st.session_state["_risk_data"]     = None
    st.rerun()


def _render_download_button() -> None:
    """Offer the raw fetched DART document as a download if available in the session."""
    raw_bytes = st.session_state.get("raw_bytes")
    raw_filename = st.session_state.get("raw_filename")
    
    if raw_bytes and raw_filename:
        st.sidebar.markdown("---")
        st.sidebar.markdown("### 📥 문서 원본 다운로드")
        st.sidebar.download_button(
            label="보고서 원본 파일 다운로드",
            data=raw_bytes,
            file_name=raw_filename,
            mime="application/octet-stream",
            use_container_width=True,
            help="DART에서 실제로 수집된 원본 파일(PDF 또는 ZIP)을 다운로드하여 직접 확인합니다."
        )
