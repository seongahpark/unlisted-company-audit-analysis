"""
llm_engine.py — LLM prompt templates and analysis functions.

All prompts are Korean-language financial audit analysis prompts
tuned for DART external audit reports (감사보고서 주석).
"""

from __future__ import annotations

import json
import re
from typing import Optional


# ── Try OpenAI SDK (v1+) ──────────────────────────────────────────────────────
try:
    from openai import OpenAI as _OpenAI
    _OAI_AVAILABLE = True
except ImportError:
    _OAI_AVAILABLE = False


# ─────────────────────────────────────────────────────────────────────────────
# Prompt Templates
# ─────────────────────────────────────────────────────────────────────────────

_SYSTEM_PROMPT = """당신은 공인회계사(CPA) 자격을 갖춘 한국 비상장기업 전문 재무분석가입니다.
제공된 감사보고서 텍스트를 근거로, 요청된 재무·회계적 관점에서 구체적이고 전문적인 분석을 제공하세요.
수치와 근거를 명확히 인용하고, 리스크 등급(높음/보통/낮음)을 명시하세요.
답변은 반드시 한국어로 작성하세요."""


PROMPTS: dict[str, str] = {

    "사업 기초 이해": """
다음 감사보고서 텍스트를 바탕으로 아래 항목을 분석하세요.

1. **비즈니스 모델 요약**: 핵심 수익원, 주요 사업 영역, 고객 구조
2. **주요 회계정책**: 수익인식, 감가상각, 주요 추정·판단 사항
3. **산업 포지셔닝**: 시장 특성 및 경쟁 환경 관련 언급 사항

[감사보고서 텍스트]
{report_text}

분석 결과를 마크다운 형식으로 제공하세요.
""",

    "현금흐름 및 차입금": """
다음 감사보고서 텍스트를 바탕으로 아래 항목을 분석하세요.

1. **차입금 구조 분석**
   - 단기차입금 금액 및 전기 대비 증감율(YoY)
   - 장기차입금 금액 및 전기 대비 증감율(YoY)
   - 리스부채 금액
2. **유동성 리스크 평가**
   - 유동비율 및 당좌비율
   - 1년 내 만기 도래 차입금 규모
   - 약정 한도 대비 사용률 (언급된 경우)
3. **차입금 의존도**: 총차입금 / 총자산 비율 계산 또는 언급 인용
4. **리스크 등급**: [높음 / 보통 / 낮음] 및 근거

[감사보고서 텍스트]
{report_text}

분석 결과를 마크다운 형식으로 제공하세요.
""",

    "매출채권": """
다음 감사보고서 텍스트를 바탕으로 아래 항목을 분석하세요.

1. **매출채권 현황**: 장부금액, 대손충당금 금액 및 설정비율
2. **대손충당금 설정 기준**: 채권연령분석, 개별평가 기준 등
3. **불수취채권 인식 기준**: 90일/180일 기준 또는 기타 기준
4. **YoY 비교**: 전기 대비 장부금액 및 충당금 변동
5. **신용리스크 평가**: [높음 / 보통 / 낮음] 및 근거

[감사보고서 텍스트]
{report_text}

분석 결과를 마크다운 형식으로 제공하세요.
""",

    "재고자산": """
다음 감사보고서 텍스트를 바탕으로 아래 항목을 분석하세요.

1. **재고자산 평가방법**: 총평균법, 선입선출법 등
2. **재고자산 평가충당금**: 금액, 설정 사유 (순실현가능가치 하락 등)
3. **재고자산 회전율**: 언급된 경우 인용, 없으면 N/A
4. **재고자산 리스크**: [높음 / 보통 / 낮음] 및 근거

[감사보고서 텍스트]
{report_text}

분석 결과를 마크다운 형식으로 제공하세요.
""",

    "우발부채": """
다음 감사보고서 텍스트를 바탕으로 아래 항목을 분석하세요.

1. **소송·분쟁**: 계류 중인 소송 건수, 청구금액 합계, 예상 결과
2. **지급보증**: 제공한 지급보증 대상 및 금액
3. **우발채무 충당금**: 설정 금액 및 근거
4. **약정 사항**: 담보 제공, 특약 사항 등
5. **우발부채 리스크 등급**: [높음 / 보통 / 낮음] 및 근거

[감사보고서 텍스트]
{report_text}

분석 결과를 마크다운 형식으로 제공하세요.
""",

    "회계정책 및 공정가치": """
다음 감사보고서 텍스트를 바탕으로 아래 항목을 분석하세요.

1. **공정가치 평가 방법**: Level 1/2/3 분류, 주요 평가 기법 (DCF, 시장접근법 등)
2. **손상검토 가정**: 사용가치 할인율, 성장률 가정, 회수가능액 산정 방식
3. **손상차손 인식**: 금액, 대상 자산, 전기 대비 변동
4. **회계정책 변경**: 당기 중 회계정책 변경 사항 (있는 경우)
5. **회계 리스크**: [높음 / 보통 / 낮음] 및 근거

[감사보고서 텍스트]
{report_text}

분석 결과를 마크다운 형식으로 제공하세요.
""",
}


# ─────────────────────────────────────────────────────────────────────────────
# Risk Infographic Prompt
# ─────────────────────────────────────────────────────────────────────────────

RISK_SYNTHESIS_PROMPT = """
당신은 재무 데이터 시각화 전문가입니다. 다음 감사보고서 텍스트에서 리스크 정보를 추출하고,
아래 JSON 스키마에 맞게 구조화된 결과를 반환하세요.

[추출 항목]
1. market_risk: 시장리스크 요약 (1~2문장), score: 1-10
2. credit_risk: 신용리스크 요약, score: 1-10
3. liquidity_risk: 유동성리스크 요약, score: 1-10
4. debt_ratio: 부채비율 (숫자만, 단위 %)
5. borrowing_dependence: 차입금 의존도 (숫자만, 단위 %)
6. provision_level: 충당금 비율 (숫자만, 단위 %)
7. overall_risk: "높음" / "보통" / "낮음"
8. key_findings: 핵심 리스크 발견사항 리스트 (3~5개)

[감사보고서 텍스트]
{report_text}

반드시 유효한 JSON만 반환하세요. 추가 설명 없이 JSON 객체만 출력하세요.
예시 형식:
{{
  "market_risk": "...",
  "market_risk_score": 7,
  "credit_risk": "...",
  "credit_risk_score": 5,
  "liquidity_risk": "...",
  "liquidity_risk_score": 8,
  "debt_ratio": 215,
  "borrowing_dependence": 42,
  "provision_level": 2.3,
  "overall_risk": "높음",
  "key_findings": ["...", "...", "..."]
}}
"""


# ─────────────────────────────────────────────────────────────────────────────
# Engine Class
# ─────────────────────────────────────────────────────────────────────────────

class LLMEngine:
    """Wrapper that calls the OpenAI Chat Completions API."""

    def __init__(self, api_key: str, model: str = "gpt-4o") -> None:
        self.api_key = api_key
        self.model   = model
        self._client: Optional[object] = None

        if _OAI_AVAILABLE and api_key:
            try:
                self._client = _OpenAI(api_key=api_key)
            except Exception:
                self._client = None

    # ── Tab analysis ─────────────────────────────────────────────────────────

    def analyze_tab(self, tab_name: str, report_text: str) -> str:
        """Run the named prompt template against *report_text* and return markdown."""
        if tab_name not in PROMPTS:
            return f"[알 수 없는 분석 탭: {tab_name}]"

        prompt = PROMPTS[tab_name].format(report_text=report_text[:12000])

        if not self._client:
            return self._demo_analysis(tab_name)

        try:
            resp = self._client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": _SYSTEM_PROMPT},
                    {"role": "user",   "content": prompt},
                ],
                temperature=0.2,
                max_tokens=2000,
            )
            result = resp.choices[0].message.content or "[응답 없음]"
            return self._clean_markdown_response(result)
        except Exception as exc:
            return f"[LLM 호출 오류: {exc}]\n\n{self._demo_analysis(tab_name)}"

    @staticmethod
    def _clean_markdown_response(text: str) -> str:
        """Strip markdown code fences (```markdown ... ```) if the LLM wraps the result."""
        text = text.strip()
        # Remove opening ```markdown or ```
        text = re.sub(r"^```(?:markdown)?\n?", "", text, flags=re.IGNORECASE)
        # Remove closing ```
        text = re.sub(r"\n?```$", "", text)
        return text.strip()

    # ── Risk synthesis ────────────────────────────────────────────────────────

    def synthesize_risk(self, report_text: str) -> dict:
        """Return a risk dict parsed from the LLM JSON response."""
        prompt = RISK_SYNTHESIS_PROMPT.format(report_text=report_text[:12000])

        if not self._client:
            return _DEMO_RISK_DATA

        try:
            resp = self._client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "당신은 재무 분석 JSON 생성 전문가입니다. 유효한 JSON만 출력하세요."},
                    {"role": "user",   "content": prompt},
                ],
                temperature=0.1,
                max_tokens=1000,
                response_format={"type": "json_object"},
            )
            raw = resp.choices[0].message.content or "{}"
            return json.loads(raw)
        except Exception:
            try:
                # Try without response_format for older models
                resp = self._client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "당신은 재무 분석 JSON 생성 전문가입니다. 유효한 JSON만 출력하세요."},
                        {"role": "user",   "content": prompt},
                    ],
                    temperature=0.1,
                    max_tokens=1000,
                )
                raw = resp.choices[0].message.content or "{}"
                # Extract JSON from response
                import re
                match = re.search(r"\{.*\}", raw, re.DOTALL)
                if match:
                    return json.loads(match.group())
            except Exception:
                pass
            return _DEMO_RISK_DATA

    # ── Demo fallback (Strict Data Mode) ──────────────────────────────────────

    @staticmethod
    def _demo_analysis(tab_name: str) -> str:
        return f"""## {tab_name} — 분석 오류

> ❌ **LLM API 키가 설정되지 않거나 유효하지 않아 분석을 수행할 수 없습니다.**
> 사이드바의 [🔑 API 키 설정]에서 올바른 OpenAI API 키를 입력해 주세요.
"""


# ── No hardcoded demo risk data to ensure strict state handling ──────────────
_DEMO_RISK_DATA = {
    "market_risk": "OpenAI API 키 없음",
    "market_risk_score": 0,
    "credit_risk": "OpenAI API 키 없음",
    "credit_risk_score": 0,
    "liquidity_risk": "OpenAI API 키 없음",
    "liquidity_risk_score": 0,
    "debt_ratio": 0,
    "borrowing_dependence": 0,
    "provision_level": 0.0,
    "overall_risk": "-",
    "key_findings": ["사이드바에서 OpenAI API 키를 입력하면 정확한 리스크가 계산됩니다."],
}
