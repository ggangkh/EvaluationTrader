1. Project Overview
본 프로젝트는 사용자가 매매 전략을 직접 짜는 대신, AI가 시장 상황을 보고 스스로 파이썬 코드를 작성, 테스트, 수정하며 최적의 전략으로 진화하는 과정을 증명하는 '자가 수정 매매 시스템'이다. 4시간 내에 동작 가능한 MVP를 목표로 한다.

2. Core Loop (The Evolution Cycle)
Analyze: 최근 5일간의 시장 데이터(BTC-USD 등)를 로드한다.

Execute: 현재 strategy.py에 작성된 로직을 실행하여 수익률을 계산한다.

Reflect: 수익률과 지표를 바탕으로 "왜 수익/손실이 났는가?"를 분석한다.

Evolve: 분석 결과를 바탕으로 strategy.py의 소스코드 자체를 리팩토링하여 덮어쓴다.

Repeat: 위 과정을 무한 반복하며 세대별로 진화시킨다.

3. Technical Requirements (Cursor Optimized)
A. File Architecture
main.py: 루프 제어, 데이터 수집, strategy.py 동적 로드(importlib), LLM API 호출 및 파일 쓰기.

strategy.py: calculate_signals(df) 함수를 포함하며, 오직 AI에 의해 실시간으로 수정됨.

dashboard.py: Streamlit을 사용하여 실시간 진화 현황을 시각화.

B. Functional Specs
Dynamic Loading: main.py는 프로세스 종료 없이 수정된 strategy.py를 즉시 반영해야 함.

Prompt Engineering: LLM에게 전략 수정 요청 시 "이전 수익률", "사용 가능한 지표 목록", "파이썬 문법 준수" 조건을 명시함.

Safety Net: AI가 문법 오류가 있는 코드를 생성할 경우, 이전 버전으로 롤백하거나 재시도를 요청하는 예외 처리를 포함함.

C. Visual Goals (For Demo)
Code Diff: 이전 세대 코드와 현재 세대 코드가 어떻게 바뀌었는지(예: RSI 추가, 파라미터 변경) 화면에 표시.

Equity Curve: 세대가 거듭될수록 변화하는 누적 수익률 그래프 표시.

4. Implementation Plan (4-Hour Sprint)
Phase 1 (1h): 데이터 파이프라인 및 가상 매매 엔진(Backtester) 연동.

Phase 2 (1h): LLM API를 통한 소스코드 자동 수정/저장 로직 구현.

Phase 3 (1h): Streamlit 대시보드 인터페이스 구축.

Phase 4 (1h): 전체 루프 테스트 및 데모용 시나리오 최적화.