# 📊 비상장기업 감사보고서 분석 및 리스크 시각화 대시보드
> **DART 감사보고서 자동 수집 + AI(GPT-4o) 주석 분석 + 리스크 인포그래픽 시각화**

본 프로젝트는 금융감독원 DART(전자공시시스템)에서 비상장기업의 외감 감사보고서를 실시간으로 수집하고, OpenAI GPT-4o를 활용하여 복잡한 재무 주석 데이터를 분석하여 한눈에 들어오는 리스크 인포그래픽과 상세 분석 리포트를 제공하는 서비스입니다.

---

## 🚀 주요 기능

### 1. 실시간 감사보고서 수집 및 파싱
- **DART Open API 연동**: 법인명 검색을 통한 정확한 `corp_code` 추출 및 최신 감사보고서(`rcept_no`) 조회.
- **강력한 텍스트 추출 엔진**: 첨부된 PDF 주석 파일을 다운로드하여 텍스트로 변환. (스캔본 판별, XML/XBRL/HTML 등 다양한 공시 포맷 대응)
- **원본 다운로드**: AI 분석에 사용된 DART 원본 파일을 즉시 다운로드하여 직접 검증 가능.

### 2. AI 기반 주석 상세 분석 (7대 핵심 영역)
GPT-4o가 방대한 감사보고서 주석 중에서 투자 및 리스크 관리에 핵심적인 정보를 요약 분석합니다.
- **🏢 사업 기초 이해**: 비즈니스 모델 및 주요 회계 정책
- **💰 현금흐름 및 차입금**: 단기/장기 차입금 구조 및 상환 압력
- **📋 매출채권**: 채권 건전성 및 대손충당금 설정 현황
- **📦 재고자산**: 자산 가치 평가 및 손상 가능성
- **⚖️ 우발부채**: 소송, 지급보증 등 잠재적 재무 리스크
- **🔍 회계정책 및 공정가치**: 공정가치 서열체계 및 손상검토 가정

### 3. 리스크 인포그래픽 시각화
- **종합 리스크 스코어링**: 시장, 신용, 유동성 리스크를 1~10점으로 정량화.
- **핵심 KPI 대시보드**: 부채비율, 차입금 의존도, 충당금 설정률 등 핵심 지표 시각화.
- **AI 리스크 발견사항**: AI가 포착한 핵심 리스크 팩터 3~5개를 직관적인 카드로 제시.

### 4. 보안 및 사용 편의성
- **API 키 암호화 저장**: DART 및 OpenAI API 키를 로컬에 암호화(`fernet`) 저장하여 새로고침 시에도 재입력 불필요.
- **데모 모드 지원**: API 키 없이도 준비된 샘플 데이터를 통해 모든 기능을 체험 가능.

---

## 🛠 기술 스택

- **Framework**: Streamlit
- **Data Collection**: OpenDartReader (DART Open API)
- **AI/LLM Engine**: OpenAI API (GPT-4o 모델)
- **PDF Processing**: pdfplumber
- **Security**: Cryptography (Fernet symmetric encryption)
- **Visualization**: HTML/CSS (Custom glassmorphism design), SVG

---

## 📦 시작하기 (Quick Start)

### 1. 필수 라이브러리 설치
```bash
pip install streamlit OpenDartReader openai pdfplumber cryptography python-dotenv
```

### 2. 실행
```bash
streamlit run app.py
```

### 3. 설정 (사이드바)
1. 앱 실행 후 왼쪽 사이드바의 **🔧 API 키 관리** 메뉴를 엽니다.
2. [DART API Key](https://opendart.fss.or.kr)와 [OpenAI API Key](https://platform.openai.com)를 입력합니다.
3. 입력된 키는 로컬에 암호화되어 안전하게 저장됩니다.

---

## ⚠️ 유의 사항
- 본 앱에서 제공하는 분석 결과는 AI가 감사보고서 원문을 요약한 것으로, 오차가 발생할 수 있습니다.
- 모든 투자 결정의 책임은 사용자 본인에게 있으며, 반드시 DART 원본 보고서를 함께 대조 확인하시기 바랍니다.

---

## 👨‍💻 Author
**seongahpark** (sksmsekekek21@naver.com)
