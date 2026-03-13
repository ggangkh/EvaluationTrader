# 프로젝트 로드맵

## 개요
- **프로젝트 목표**: AI가 strategy.py 소스코드를 스스로 분석/수정/진화시키며 최적의 매매 전략을 탐색하는 자가 수정 매매 시스템 MVP 구축
- **전체 예상 기간**: 2주 (4개 Phase, 각 Phase = 1 스프린트 약 2-3일)
- **현재 진행 단계**: Phase 1 예정
- **팀 규모**: 1-2명 (소규모)
- **MVP 기준**: 4시간 데모 가능한 동작 프로토타입 (PRD 기준), 실제 개발은 품질을 고려하여 2주 계획

## 진행 상태 범례
- ✅ 완료
- 🔄 진행 중
- 📋 예정
- ⏸️ 보류

---

## 프로젝트 현황 대시보드

| 항목 | 상태 |
|------|------|
| 전체 진행률 | 0% |
| 현재 Phase | Phase 1 (예정) |
| 다음 마일스톤 | 데이터 파이프라인 + 백테스터 동작 확인 |

---

## 기술 아키텍처 결정 사항

| 결정 | 선택 | 이유 |
|------|------|------|
| 언어 | Python 3.11+ | PRD 명시, LLM 코드 생성 대상 |
| 대시보드 | Streamlit | PRD 명시, 빠른 프로토타이핑에 적합 |
| 시장 데이터 | yfinance 또는 ccxt | BTC-USD 무료 데이터 수집, 설치 간편 |
| LLM API | OpenAI GPT-4 또는 Claude API | 코드 생성 품질이 핵심, 프롬프트 엔지니어링 필요 |
| 동적 로딩 | importlib.reload | PRD 명시, 프로세스 재시작 없이 strategy.py 반영 |
| 코드 비교 | difflib (표준 라이브러리) | 세대간 코드 Diff 표시용, 외부 의존성 불필요 |
| 설정 관리 | .env + python-dotenv | API 키 등 민감 정보 분리 |

---

## 의존성 맵

```
Phase 1: 데이터 파이프라인 + 백테스터
    |
    v
Phase 2: LLM 코드 자동 수정 (Phase 1의 백테스터 결과를 입력으로 사용)
    |
    v
Phase 3: Streamlit 대시보드 (Phase 1, 2의 데이터를 시각화)
    |
    v
Phase 4: 통합 루프 + 안정화 (모든 Phase 결합)
```

---

## Phase 1: 데이터 파이프라인 및 백테스터 (Sprint 1)

### 목표
시장 데이터를 수집하고, strategy.py의 시그널을 기반으로 가상 매매 수익률을 계산하는 백테스팅 엔진을 구축한다.

### 작업 목록

- 📋 **프로젝트 초기 설정** (복잡도: 낮음, 약 30분)
  - `requirements.txt` 생성 (yfinance/ccxt, streamlit, openai/anthropic, python-dotenv, pandas, numpy)
  - `.env.example` 파일 생성 (LLM API 키 템플릿)
  - `.gitignore` 업데이트 (.env, __pycache__, *.pyc)
  - 프로젝트 디렉토리 구조 확정: `main.py`, `strategy.py`, `dashboard.py`, `backtest.py`, `data_loader.py`

- 📋 **데이터 수집 모듈 (data_loader.py)** (복잡도: 낮음, 약 30분)
  - `fetch_market_data(symbol, days)` 함수 구현
  - BTC-USD 최근 5일간 OHLCV 데이터를 pandas DataFrame으로 반환
  - yfinance 사용 (설치 간편, 무료)
  - 네트워크 오류 시 재시도 로직 (최대 3회)
  - 반환 DataFrame 컬럼: Open, High, Low, Close, Volume, Date

- 📋 **초기 strategy.py 작성** (복잡도: 낮음, 약 20분)
  - `calculate_signals(df: pd.DataFrame) -> pd.Series` 함수 정의
  - 초기 전략: 단순 이동평균 크로스오버 (SMA 5 vs SMA 20)
  - 반환값: 1(매수), -1(매도), 0(관망) 시그널 Series
  - 함수 시그니처와 반환 타입을 명확히 고정 (LLM이 수정해도 시그니처는 유지)

- 📋 **백테스팅 엔진 (backtest.py)** (복잡도: 중간, 약 1시간)
  - `run_backtest(df, signals)` 함수 구현
  - 입력: OHLCV DataFrame + 시그널 Series
  - 포지션 추적: 시그널 기반 진입/청산
  - 수익률 계산: 단순 수익률 (거래 수수료 미적용, MVP 단순화)
  - 반환: dict 형태 `{"total_return": float, "trades": int, "equity_curve": list, "win_rate": float}`
  - 엣지 케이스 처리: 빈 시그널, 데이터 부족 시 0% 수익률 반환

- 📋 **동적 로딩 유틸리티** (복잡도: 낮음, 약 20분)
  - `importlib.reload`를 사용하여 strategy.py를 런타임에 재로드하는 헬퍼 함수
  - 로드 실패 시 SyntaxError/ImportError 캐치 후 이전 모듈 유지
  - `load_strategy() -> module` 함수로 캡슐화

### 완료 기준 (Definition of Done)
- ✅ `python data_loader.py` 실행 시 BTC-USD 5일 데이터가 DataFrame으로 출력됨
- ✅ `python backtest.py` 실행 시 초기 strategy.py 기반 수익률 결과가 출력됨
- ✅ strategy.py 파일을 수동으로 수정한 뒤 reload 시 새 로직이 즉시 반영됨
- ✅ 문법 오류가 있는 strategy.py를 로드할 때 에러 없이 이전 버전이 유지됨

### 기술 고려사항
- yfinance는 비공식 API이므로 rate limit 주의, 캐싱은 MVP에서 불필요
- strategy.py의 함수 시그니처(`calculate_signals(df) -> pd.Series`)를 프로젝트 전체에서 계약(contract)으로 고정
- karpathy-guidelines 준수: 단순 이동평균으로 시작, 불필요한 지표 추가 금지

### Playwright MCP 검증 시나리오
> Phase 1은 CLI 기반이므로 Streamlit 검증 대상 없음. 대신 터미널에서 직접 검증:

```
1. python data_loader.py 실행 -> BTC-USD DataFrame 출력 확인
2. python backtest.py 실행 -> total_return, trades, win_rate 출력 확인
3. strategy.py 내용을 수동 변경 후 reload 테스트 -> 변경 반영 확인
4. strategy.py에 의도적 문법 오류 삽입 -> 롤백 동작 확인
```

---

## Phase 2: LLM 코드 자동 수정 엔진 (Sprint 2)

### 목표
Phase 1의 백테스트 결과를 LLM에 전달하고, LLM이 strategy.py 코드를 분석/수정하여 저장하는 자동 진화 엔진을 구축한다.

### 작업 목록

- 📋 **LLM API 클라이언트 모듈 (llm_client.py)** (복잡도: 중간, 약 45분)
  - `request_strategy_evolution(current_code, backtest_result, available_indicators) -> str` 함수
  - LLM에게 전달할 프롬프트 템플릿 작성:
    - 이전 수익률 (total_return, win_rate, trades)
    - 현재 strategy.py 소스코드 전문
    - 사용 가능한 지표 목록 (SMA, EMA, RSI, MACD, Bollinger Bands 등)
    - "파이썬 문법 준수", "함수 시그니처 유지" 제약 조건
  - API 키는 .env에서 로드 (python-dotenv)
  - API 호출 실패 시 재시도 (최대 2회)
  - 응답에서 파이썬 코드 블록만 추출하는 파서

- 📋 **코드 검증 및 저장 모듈 (code_writer.py)** (복잡도: 중간, 약 45분)
  - `validate_and_save(new_code: str, filepath: str) -> bool` 함수
  - 검증 단계:
    1. `ast.parse(new_code)`로 문법 검증
    2. `calculate_signals` 함수 존재 여부 확인
    3. 검증 통과 시 strategy.py 덮어쓰기
  - 실패 시 원본 유지, 실패 사유를 로그로 반환
  - 세대별 백업: `strategy_backups/gen_{N}.py`로 이전 버전 자동 저장

- 📋 **진화 루프 조립 (main.py 핵심 로직)** (복잡도: 중간, 약 1시간)
  - 메인 루프 구현: Analyze -> Execute -> Reflect -> Evolve
  - 한 세대(generation) 실행 흐름:
    1. `data_loader.fetch_market_data("BTC-USD", 5)` 호출
    2. `load_strategy()` -> `calculate_signals(df)` 실행
    3. `run_backtest(df, signals)` 로 수익률 계산
    4. `request_strategy_evolution(code, result, indicators)` 로 LLM에 진화 요청
    5. `validate_and_save(new_code)` 로 새 코드 저장
    6. 세대 번호 증가, 결과 로깅
  - 각 세대 결과를 JSON으로 로깅: `evolution_log.json`
  - 최대 세대 수 설정 가능 (기본 10세대)
  - 세대 간 대기 시간 설정 가능 (API rate limit 대응)

- 📋 **Safety Net: 롤백 메커니즘** (복잡도: 낮음, 약 30분)
  - LLM 생성 코드가 검증 실패 시 최대 2회 재요청
  - 2회 재요청 후에도 실패 시 이전 세대 코드 유지
  - 백테스트 실행 중 런타임 에러 발생 시 해당 세대 스킵
  - 모든 실패 이벤트를 evolution_log.json에 기록

### 완료 기준 (Definition of Done)
- ✅ LLM API 호출이 성공하여 유효한 파이썬 코드가 반환됨
- ✅ 반환된 코드가 ast.parse를 통과하고 strategy.py에 저장됨
- ✅ main.py 실행 시 최소 3세대 연속 진화가 오류 없이 완료됨
- ✅ 문법 오류 코드 생성 시 롤백이 정상 동작하고 로그에 기록됨
- ✅ strategy_backups/ 폴더에 세대별 코드가 보존됨
- ✅ evolution_log.json에 세대별 수익률, 거래수, 코드 변경 여부가 기록됨

### 기술 고려사항
- LLM 프롬프트 품질이 전체 시스템의 핵심 -- 프롬프트를 별도 텍스트 파일로 관리하면 디버깅 용이
- API 비용 고려: 개발 중에는 세대 수를 3-5로 제한
- karpathy-guidelines 준수: 프롬프트에 불필요한 제약 추가 금지, LLM 응답 파싱은 단순 정규식으로 충분
- `ast.parse`는 문법만 검증하므로 런타임 에러(예: 존재하지 않는 컬럼 참조)는 백테스트 실행 시 try/except로 별도 처리

### Playwright MCP 검증 시나리오
> Phase 2도 CLI 기반. 터미널에서 직접 검증:

```
1. python main.py 실행 -> 3세대 연속 진화 로그 확인
2. strategy_backups/ 폴더에 gen_0.py, gen_1.py, gen_2.py 존재 확인
3. evolution_log.json 내용 확인 -> 세대별 수익률 기록 존재
4. LLM API 키 없이 실행 -> 적절한 에러 메시지 출력 확인
5. strategy.py 코드가 세대마다 실제로 변경되었는지 diff 확인
```

---

## Phase 3: Streamlit 대시보드 (Sprint 3)

### 목표
진화 과정을 실시간으로 시각화하는 Streamlit 대시보드를 구축한다. 코드 Diff 뷰와 Equity Curve 그래프를 핵심 요소로 포함한다.

### 작업 목록

- 📋 **대시보드 레이아웃 (dashboard.py)** (복잡도: 중간, 약 1시간)
  - Streamlit 페이지 구성:
    - 상단: 현재 세대 번호, 최신 수익률, 총 거래 수
    - 중앙 좌측: Equity Curve 그래프 (matplotlib 또는 plotly)
    - 중앙 우측: 세대별 수익률 비교 바 차트
    - 하단: 코드 Diff 뷰 (이전 세대 vs 현재 세대)
  - `st.auto_refresh` 또는 수동 새로고침 버튼으로 최신 상태 반영

- 📋 **Equity Curve 시각화** (복잡도: 낮음, 약 30분)
  - evolution_log.json에서 세대별 equity_curve 데이터 로드
  - plotly line chart로 세대별 누적 수익률 그래프 표시
  - x축: 시간(또는 거래 순서), y축: 누적 수익률
  - 여러 세대를 오버레이하여 진화 추이 비교 가능

- 📋 **코드 Diff 뷰** (복잡도: 중간, 약 45분)
  - `difflib.unified_diff`로 이전/현재 세대 코드 비교
  - Streamlit `st.code` 또는 커스텀 HTML로 diff 하이라이트 표시
  - 세대 선택 드롭다운: 비교할 두 세대를 사용자가 선택 가능
  - 추가/삭제/변경 라인을 색상으로 구분 (초록/빨강)

- 📋 **세대별 성과 요약 테이블** (복잡도: 낮음, 약 20분)
  - evolution_log.json에서 전체 세대 데이터 로드
  - 테이블 컬럼: 세대, 수익률, 거래수, 승률, 사용 지표, 코드 변경 여부
  - 최고 수익률 세대 하이라이트

### 완료 기준 (Definition of Done)
- ✅ `streamlit run dashboard.py` 실행 시 대시보드가 정상 렌더링됨
- ✅ Equity Curve 그래프에 세대별 수익률 곡선이 표시됨
- ✅ 코드 Diff 뷰에서 두 세대 간 코드 차이가 색상으로 구분됨
- ✅ 세대 선택 드롭다운이 동작하여 임의 세대 비교가 가능함
- ✅ evolution_log.json이 비어있을 때 "아직 진화 데이터가 없습니다" 안내 표시
- ✅ 브라우저 콘솔에 에러 없음

### Playwright MCP 검증 시나리오
> `streamlit run dashboard.py` 실행 후 Playwright MCP로 검증

```
1. browser_navigate -> http://localhost:8501 접속
2. browser_snapshot -> 대시보드 레이아웃 렌더링 확인 (세대 번호, 수익률 표시)
3. browser_snapshot -> Equity Curve 그래프 영역 존재 확인
4. browser_click -> 세대 선택 드롭다운 클릭
5. browser_select_option -> 특정 세대 선택
6. browser_snapshot -> 코드 Diff 뷰에 변경 내용 표시 확인
7. browser_snapshot -> 세대별 성과 테이블 렌더링 확인
8. browser_console_messages(level: "error") -> 에러 없음 확인
```

**공통 검증 항목:**
- `browser_navigate`로 http://localhost:8501 접속 후 `browser_snapshot`으로 렌더링 확인
- `browser_console_messages(level: "error")`로 콘솔 에러 없음 확인

### 기술 고려사항
- Streamlit 기본 포트는 8501 (PRD의 3000이 아닌 점 주의)
- plotly는 인터랙티브 차트 제공하여 Streamlit과 궁합이 좋음
- difflib은 표준 라이브러리이므로 추가 설치 불필요
- karpathy-guidelines 준수: 대시보드는 evolution_log.json을 읽기만 함, 데이터 가공 로직을 대시보드에 넣지 않음

---

## Phase 4: 통합 루프 및 안정화 (Sprint 4)

### 목표
Phase 1-3을 하나의 완성된 시스템으로 통합하고, 데모용 시나리오를 최적화하며, 전체 루프가 안정적으로 동작함을 검증한다.

### 작업 목록

- 📋 **전체 루프 통합 테스트** (복잡도: 중간, 약 1시간)
  - main.py 실행과 동시에 dashboard.py가 진화 상황을 실시간 반영하는지 확인
  - 10세대 연속 실행 시나리오 테스트
  - 각 세대에서: 데이터 수집 -> 시그널 생성 -> 백테스트 -> LLM 진화 -> 대시보드 갱신 흐름 검증
  - 네트워크 끊김, API 타임아웃 등 예외 상황 시뮬레이션

- 📋 **데모 시나리오 최적화** (복잡도: 중간, 약 45분)
  - 데모 모드 플래그 추가: `--demo` 옵션으로 사전 준비된 데이터 사용
  - 데모용 mock 데이터 준비 (고정된 BTC-USD 5일 데이터)
  - 데모용 LLM 응답 캐시 (API 호출 없이 사전 정의된 진화 시나리오 재생)
  - 데모 시 진화 속도 조절: 세대 간 간격을 5초로 설정하여 시각적 효과 극대화

- 📋 **에러 핸들링 강화** (복잡도: 낮음, 약 30분)
  - 모든 외부 호출(API, 데이터 수집)에 타임아웃 설정
  - 치명적 에러 시 현재 상태를 evolution_log.json에 저장 후 안전하게 종료
  - 재시작 시 마지막 세대부터 이어서 진행 가능하도록 체크포인트 지원

- 📋 **README.md 업데이트** (복잡도: 낮음, 약 20분)
  - 설치 방법 (pip install -r requirements.txt)
  - 환경 변수 설정 (.env 파일)
  - 실행 방법 (main.py 실행 -> dashboard.py 실행)
  - 데모 모드 사용법
  - 프로젝트 구조 설명

### 완료 기준 (Definition of Done)
- ✅ main.py 10세대 연속 실행이 오류 없이 완료됨
- ✅ dashboard.py에서 10세대 전체 진화 과정이 시각화됨
- ✅ 데모 모드(`--demo`)로 API 호출 없이 전체 시나리오가 재생됨
- ✅ 네트워크 오류 발생 시 프로그램이 크래시 없이 안전하게 처리됨
- ✅ README.md의 안내대로 신규 사용자가 5분 내에 실행 가능함
- ✅ strategy.py가 세대를 거듭하며 실제로 다른 전략(지표 추가, 파라미터 변경)을 시도함

### Playwright MCP 검증 시나리오
> `streamlit run dashboard.py` 실행 상태에서 검증 (main.py 10세대 완료 후)

```
1. browser_navigate -> http://localhost:8501 접속
2. browser_snapshot -> 10세대 데이터가 포함된 대시보드 확인
3. browser_snapshot -> Equity Curve에 10개 세대 곡선 표시 확인
4. browser_click -> 세대 선택 드롭다운에서 gen_0 vs gen_9 비교
5. browser_snapshot -> 초기 전략과 최종 전략의 코드 Diff 확인
6. browser_snapshot -> 세대별 성과 테이블에 10개 행 표시 확인
7. browser_console_messages(level: "error") -> 에러 없음 확인
```

**데모 모드 검증:**
```
1. python main.py --demo 실행 (터미널)
2. browser_navigate -> http://localhost:8501 접속
3. browser_snapshot -> 데모 데이터 기반 대시보드 정상 표시 확인
4. browser_wait_for -> "세대 10" 텍스트 대기 (자동 진화 완료 확인)
5. browser_snapshot -> 최종 상태 확인
```

### 기술 고려사항
- main.py와 dashboard.py는 별도 프로세스로 실행 (evolution_log.json을 공유 파일로 사용)
- 데모 모드는 별도 mock 모듈로 분리하여 프로덕션 코드에 조건문 남기지 않음
- karpathy-guidelines 준수: 통합 단계에서 새 기능 추가 금지, 안정화에만 집중

---

## 리스크 및 완화 전략

| 리스크 | 영향도 | 발생 확률 | 완화 전략 |
|--------|--------|-----------|-----------|
| LLM이 유효하지 않은 코드를 반복 생성 | 높음 | 중간 | ast.parse 검증 + 최대 2회 재시도 + 이전 세대 롤백 |
| LLM API 비용 초과 | 중간 | 낮음 | 세대 수 제한 + 데모 모드에서 캐시 사용 |
| yfinance API 불안정 | 중간 | 중간 | 재시도 로직 + 데모 모드 mock 데이터 |
| strategy.py 런타임 에러 (문법은 정상이나 실행 오류) | 높음 | 높음 | 백테스트 실행을 try/except로 감싸고 실패 시 해당 세대 스킵 |
| LLM이 함수 시그니처를 변경 | 높음 | 중간 | 프롬프트에 시그니처 고정 명시 + ast로 함수명/인자 검증 |
| Streamlit과 main.py 간 데이터 동기화 | 낮음 | 낮음 | JSON 파일 기반 단순 공유, 파일 락 불필요 (읽기 전용) |

---

## 마일스톤

| 마일스톤 | Phase | 산출물 | 검증 기준 |
|----------|-------|--------|-----------|
| M1: 백테스터 동작 | Phase 1 완료 | data_loader.py, strategy.py, backtest.py | BTC-USD 데이터로 백테스트 실행 성공 |
| M2: 자동 진화 동작 | Phase 2 완료 | main.py, llm_client.py, code_writer.py | 3세대 연속 진화 완료 |
| M3: 시각화 완성 | Phase 3 완료 | dashboard.py | Equity Curve + Code Diff 표시 |
| M4: MVP 완성 | Phase 4 완료 | 전체 시스템 + 데모 모드 | 10세대 데모 시나리오 완전 실행 |

---

## 향후 계획 (Backlog) -- MVP 이후

아래 항목은 PRD에 명시되지 않았으나, MVP 이후 확장 가능한 기능들이다.

- ⏸️ **다중 심볼 지원**: BTC-USD 외 ETH-USD, SOL-USD 등 복수 자산 동시 진화
- ⏸️ **실시간 데이터 연동**: 과거 5일이 아닌 실시간 스트리밍 데이터 기반 매매
- ⏸️ **전략 토너먼트**: 여러 진화 경로의 전략을 동시 실행하여 최고 성과 전략 선택
- ⏸️ **거래 수수료/슬리피지 모델링**: 현실적인 백테스트를 위한 비용 모델 추가
- ⏸️ **알림 시스템**: 특정 수익률 달성 또는 전략 변경 시 Slack/이메일 알림
- ⏸️ **전략 히스토리 분석**: 세대별 전략 패턴 분석 및 인사이트 리포트 자동 생성

---

## 기술 부채 관리

| 항목 | 발생 시점 | 해결 시점 | 설명 |
|------|-----------|-----------|------|
| yfinance 의존성 | Phase 1 | Backlog | 비공식 API, 프로덕션에서는 공식 거래소 API로 교체 필요 |
| 단순 수익률 계산 | Phase 1 | Backlog | 수수료, 슬리피지 미반영, 현실과 괴리 있음 |
| JSON 파일 기반 로깅 | Phase 2 | Backlog | 대규모 데이터 시 SQLite 또는 DB 전환 필요 |
| Streamlit 단일 파일 | Phase 3 | Backlog | 기능 확장 시 멀티페이지 구조로 리팩토링 |
