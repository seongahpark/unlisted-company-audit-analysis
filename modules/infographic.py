"""
infographic.py — Generates the HTML risk infographic panel from LLM risk data.

The HTML block is fully self-contained (no external JS/CSS dependencies)
and is rendered via st.components.v1.html().
"""

from __future__ import annotations

import math


def _risk_color(score: float) -> tuple[str, str, str]:
    """Return (hex_color, bg_color, label) for a 1-10 risk score."""
    if score >= 7:
        return "#f85149", "rgba(248,81,73,0.12)", "높음"
    if score >= 4:
        return "#d29922", "rgba(210,153,34,0.12)", "보통"
    return "#3fb950", "rgba(63,185,80,0.12)", "낮음"


def _overall_pill(level: str) -> str:
    colors = {"높음": "#f85149", "보통": "#d29922", "낮음": "#3fb950"}
    bgs    = {"높음": "rgba(248,81,73,0.15)", "보통": "rgba(210,153,34,0.15)", "낮음": "rgba(63,185,80,0.15)"}
    c = colors.get(level, "#8b949e")
    bg = bgs.get(level, "rgba(139,148,158,0.15)")
    return (
        f'<span style="background:{bg};color:{c};padding:4px 14px;border-radius:999px;'
        f'font-weight:700;font-size:0.85rem;border:1px solid {c}44;">{level}</span>'
    )


def _progress_arc(value: float, max_val: float, color: str) -> str:
    """Return an SVG circular arc progress indicator."""
    pct  = min(value / max_val, 1.0) if max_val else 0
    r    = 36
    circ = 2 * math.pi * r
    dash = pct * circ
    gap  = circ - dash
    return f"""
    <svg width="90" height="90" viewBox="0 0 90 90">
      <circle cx="45" cy="45" r="{r}" fill="none" stroke="rgba(255,255,255,0.08)" stroke-width="7"/>
      <circle cx="45" cy="45" r="{r}" fill="none" stroke="{color}" stroke-width="7"
              stroke-dasharray="{dash:.1f} {gap:.1f}"
              stroke-dashoffset="{circ/4:.1f}"
              stroke-linecap="round"/>
      <text x="45" y="50" text-anchor="middle"
            style="fill:#e6edf3;font-size:13px;font-weight:700;font-family:Inter,sans-serif;">
        {value:.0f}%
      </text>
    </svg>
    """


def _score_bar(score: float, color: str) -> str:
    pct = score * 10
    return f"""
    <div style="background:rgba(255,255,255,0.06);border-radius:999px;height:6px;margin-top:6px;overflow:hidden;">
      <div style="width:{pct}%;height:100%;background:{color};border-radius:999px;
                  transition:width 1s ease;"></div>
    </div>
    """


def _findings_list(findings: list[str]) -> str:
    items = ""
    for i, f in enumerate(findings, 1):
        items += f"""
        <div style="display:flex;gap:12px;align-items:flex-start;
                    padding:10px 14px;margin:6px 0;
                    background:rgba(255,255,255,0.04);border-radius:8px;
                    border-left:3px solid #f85149;">
          <span style="color:#f85149;font-weight:700;font-size:0.8rem;
                       min-width:22px;margin-top:2px;">#{i}</span>
          <span style="color:#c9d1d9;font-size:0.84rem;line-height:1.5;">{f}</span>
        </div>
        """
    return items


def build_infographic_html(risk_data: dict, corp_name: str) -> str:
    """
    Build and return the full self-contained HTML infographic.

    Parameters
    ----------
    risk_data  : dict from LLMEngine.synthesize_risk()
    corp_name  : company name to display in the header
    """
    mr  = risk_data.get("market_risk",         "정보 없음")
    cr  = risk_data.get("credit_risk",          "정보 없음")
    lr  = risk_data.get("liquidity_risk",       "정보 없음")
    mrs = float(risk_data.get("market_risk_score",   5))
    crs = float(risk_data.get("credit_risk_score",   5))
    lrs = float(risk_data.get("liquidity_risk_score",5))
    dr  = float(risk_data.get("debt_ratio",         0))
    bd  = float(risk_data.get("borrowing_dependence",0))
    pl  = float(risk_data.get("provision_level",    0))
    ov  = risk_data.get("overall_risk", "보통")
    findings = risk_data.get("key_findings", [])

    # Per-risk colors
    mc, mb, ml = _risk_color(mrs)
    cc, cb, cl = _risk_color(crs)
    lc, lb, ll = _risk_color(lrs)

    dr_color  = "#f85149" if dr  > 200 else ("#d29922" if dr  > 100 else "#3fb950")
    bd_color  = "#f85149" if bd  > 40  else ("#d29922" if bd  > 25  else "#3fb950")
    pl_color  = "#f85149" if pl  > 3   else ("#d29922" if pl  > 1.5 else "#3fb950")

    return f"""
<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Noto+Sans+KR:wght@400;500;700&display=swap" rel="stylesheet"/>
<style>
  * {{ box-sizing:border-box; margin:0; padding:0; }}
  body {{
    background: linear-gradient(135deg,#0d1117 0%,#131920 60%,#0d1520 100%);
    font-family: 'Inter','Noto Sans KR',sans-serif;
    color:#e6edf3;
    padding:20px;
    min-height:100vh;
  }}
  .header {{
    background:linear-gradient(135deg,rgba(31,111,235,0.18),rgba(63,185,80,0.08));
    border:1px solid rgba(88,166,255,0.25);
    border-radius:16px; padding:24px 28px; margin-bottom:20px;
    display:flex; justify-content:space-between; align-items:center;
    flex-wrap:wrap; gap:12px;
  }}
  .header-left h1 {{ font-size:1.35rem;font-weight:700;color:#e6edf3; }}
  .header-left p  {{ font-size:0.78rem;color:#8b949e;margin-top:4px; }}
  .grid-3 {{ display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-bottom:20px; }}
  .grid-2 {{ display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-bottom:20px; }}
  .card {{
    background:rgba(255,255,255,0.04);
    border:1px solid rgba(255,255,255,0.09);
    border-radius:14px; padding:18px 20px;
    backdrop-filter:blur(10px);
    transition:transform 0.2s ease,box-shadow 0.2s ease;
  }}
  .card:hover {{ transform:translateY(-3px);box-shadow:0 12px 30px rgba(0,0,0,0.4); }}
  .risk-card-header {{
    display:flex; justify-content:space-between; align-items:flex-start;
    margin-bottom:10px;
  }}
  .risk-icon {{ font-size:1.6rem; }}
  .risk-label {{ font-size:0.72rem;font-weight:600;letter-spacing:0.08em;text-transform:uppercase;color:#8b949e; }}
  .risk-title {{ font-size:1rem;font-weight:700;margin:4px 0; }}
  .risk-desc  {{ font-size:0.8rem;color:#8b949e;line-height:1.55;margin-top:8px; }}
  .metric-value {{
    font-size:2rem; font-weight:700; margin:4px 0;
  }}
  .metric-label {{ font-size:0.75rem;color:#8b949e; }}
  .metric-hint  {{ font-size:0.7rem;color:#3d444d;margin-top:4px; }}
  .findings-section {{
    background:rgba(255,255,255,0.03);
    border:1px solid rgba(255,255,255,0.08);
    border-radius:14px; padding:20px 22px;
  }}
  .findings-title {{
    font-size:0.9rem;font-weight:700;color:#58a6ff;
    margin-bottom:14px;letter-spacing:0.03em;
  }}
  .footer {{ text-align:center;color:#3d444d;font-size:0.68rem;margin-top:20px; }}
  @media(max-width:700px) {{
    .grid-3,.grid-2 {{ grid-template-columns:1fr; }}
  }}
</style>
</head>
<body>

<!-- Header -->
<div class="header">
  <div class="header-left">
    <h1>📊 {corp_name} — 종합 리스크 인포그래픽</h1>
    <p>DART 외부감사보고서 기반 · AI 자동 분석</p>
  </div>
  <div>
    <div style="font-size:0.72rem;color:#8b949e;margin-bottom:4px;">종합 리스크 등급</div>
    {_overall_pill(ov)}
  </div>
</div>

<!-- Risk Categories -->
<div class="grid-3">

  <!-- Market Risk -->
  <div class="card" style="border-top:3px solid {mc};">
    <div class="risk-card-header">
      <div>
        <div class="risk-label">시장 리스크</div>
        <div class="risk-title" style="color:{mc};">Market Risk</div>
      </div>
      <span style="font-size:1.8rem;">📈</span>
    </div>
    <div style="display:flex;align-items:center;gap:14px;">
      <div>
        <div style="font-size:2rem;font-weight:700;color:{mc};">{mrs:.0f}<span style="font-size:1rem;">/10</span></div>
        <div style="font-size:0.7rem;color:#8b949e;">리스크 점수</div>
        <span style="background:{mb};color:{mc};padding:2px 10px;border-radius:999px;
                     font-size:0.72rem;font-weight:600;border:1px solid {mc}44;margin-top:4px;display:inline-block;">
          {ml}
        </span>
      </div>
    </div>
    {_score_bar(mrs, mc)}
    <div class="risk-desc">{mr}</div>
  </div>

  <!-- Credit Risk -->
  <div class="card" style="border-top:3px solid {cc};">
    <div class="risk-card-header">
      <div>
        <div class="risk-label">신용 리스크</div>
        <div class="risk-title" style="color:{cc};">Credit Risk</div>
      </div>
      <span style="font-size:1.8rem;">💳</span>
    </div>
    <div style="display:flex;align-items:center;gap:14px;">
      <div>
        <div style="font-size:2rem;font-weight:700;color:{cc};">{crs:.0f}<span style="font-size:1rem;">/10</span></div>
        <div style="font-size:0.7rem;color:#8b949e;">리스크 점수</div>
        <span style="background:{cb};color:{cc};padding:2px 10px;border-radius:999px;
                     font-size:0.72rem;font-weight:600;border:1px solid {cc}44;margin-top:4px;display:inline-block;">
          {cl}
        </span>
      </div>
    </div>
    {_score_bar(crs, cc)}
    <div class="risk-desc">{cr}</div>
  </div>

  <!-- Liquidity Risk -->
  <div class="card" style="border-top:3px solid {lc};">
    <div class="risk-card-header">
      <div>
        <div class="risk-label">유동성 리스크</div>
        <div class="risk-title" style="color:{lc};">Liquidity Risk</div>
      </div>
      <span style="font-size:1.8rem;">💧</span>
    </div>
    <div style="display:flex;align-items:center;gap:14px;">
      <div>
        <div style="font-size:2rem;font-weight:700;color:{lc};">{lrs:.0f}<span style="font-size:1rem;">/10</span></div>
        <div style="font-size:0.7rem;color:#8b949e;">리스크 점수</div>
        <span style="background:{lb};color:{lc};padding:2px 10px;border-radius:999px;
                     font-size:0.72rem;font-weight:600;border:1px solid {lc}44;margin-top:4px;display:inline-block;">
          {ll}
        </span>
      </div>
    </div>
    {_score_bar(lrs, lc)}
    <div class="risk-desc">{lr}</div>
  </div>

</div>

<!-- Financial Metric KPIs -->
<div class="grid-2">

  <div class="card" style="text-align:center;">
    {_progress_arc(dr, 400, dr_color)}
    <div class="metric-label" style="margin-top:6px;">부채비율</div>
    <div class="metric-hint">Debt Ratio · 200% 초과 시 위험</div>
  </div>

  <div class="card" style="text-align:center;">
    {_progress_arc(bd, 100, bd_color)}
    <div class="metric-label" style="margin-top:6px;">차입금 의존도</div>
    <div class="metric-hint">Borrowing Dependence · 40% 초과 주의</div>
  </div>

  <div class="card" style="text-align:center;">
    {_progress_arc(pl, 10, pl_color)}
    <div class="metric-label" style="margin-top:6px;">대손충당금 설정률</div>
    <div class="metric-hint">Provision Level · 매출채권 대비</div>
  </div>

</div>

<!-- Key Findings -->
<div class="findings-section">
  <div class="findings-title">🚨 핵심 리스크 발견사항</div>
  {_findings_list(findings)}
</div>

<div class="footer">
  본 인포그래픽은 DART 감사보고서 원문을 AI가 분석한 결과이며, 투자 권유 목적이 아닙니다.<br/>
  원문 감사보고서를 직접 확인하시기 바랍니다.
</div>

</body>
</html>
"""
