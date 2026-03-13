# Sprint 1: 데이터 파이프라인 및 백테스터 구현 계획

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 시장 데이터를 수집하고 strategy.py의 시그널을 기반으로 가상 매매 수익률을 계산하는 백테스팅 엔진을 구축한다.

**Architecture:** yfinance로 BTC-USD 과거 데이터를 수집하는 data_loader.py, 이동평균 크로스오버 전략을 담은 strategy.py, 시그널 기반 수익률을 계산하는 backtest.py, 그리고 strategy.py를 런타임에 재로드하는 동적 로딩 유틸리티로 구성된다. 각 모듈은 명확한 함수 시그니처 계약을 통해 Phase 2의 LLM 자동 수정 엔진과 연결된다.

**Tech Stack:** Python 3.11+, yfinance, pandas, numpy, python-dotenv, importlib

---

## 스프린트 개요

| 항목 | 내용 |
|------|------|
| 스프린트 번호 | Sprint 1 |
| 해당 Phase | Phase 1: 데이터 파이프라인 및 백테스터 |
| 기간 | 2-3일 |
| 담당 마일스톤 | M1: 백테스터 동작 |

---

## 구현 범위

### 포함 항목
- 프로젝트 초기 설정 (requirements.txt, .env.example, .gitignore, 디렉토리 구조)
- `data_loader.py`: BTC-USD OHLCV 데이터 수집 모듈
- `strategy.py`: SMA 5/20 크로스오버 초기 전략
- `backtest.py`: 시그널 기반 수익률 계산 엔진
- `strategy_loader.py`: importlib 기반 동적 로딩 유틸리티

### 제외 항목 (다음 스프린트에서 구현)
- LLM API 연동 (Phase 2)
- Streamlit 대시보드 (Phase 3)
- 데모 모드 (Phase 4)
- 거래 수수료/슬리피지 모델링

---

## Task 1: 프로젝트 초기 설정

**Files:**
- Create: `requirements.txt`
- Create: `.env.example`
- Create: `.gitignore`

**Step 1: requirements.txt 작성**

```
yfinance>=0.2.36
pandas>=2.0.0
numpy>=1.24.0
streamlit>=1.30.0
openai>=1.0.0
anthropic>=0.20.0
python-dotenv>=1.0.0
plotly>=5.18.0
```

**Step 2: .env.example 작성**

```
# LLM API 키 설정 (하나 이상 설정 필요)
OPENAI_API_KEY=your_openai_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# LLM 제공자 선택 (openai 또는 anthropic)
LLM_PROVIDER=openai

# 진화 루프 설정
MAX_GENERATIONS=10
GENERATION_INTERVAL_SECONDS=5
```

**Step 3: .gitignore 업데이트**

```
# 환경 변수
.env

# Python
__pycache__/
*.pyc
*.pyo
*.pyd
*.egg-info/
dist/
build/
.eggs/

# 전략 백업 (선택적으로 추적)
strategy_backups/

# 진화 로그
evolution_log.json

# IDE
.vscode/
.idea/
*.swp
*.swo
```

**Step 4: 디렉토리 구조 확인 및 커밋**

예상 프로젝트 구조:
```
EvaluationTrader/
├── main.py              # 진화 루프 진입점 (Phase 2에서 구현)
├── strategy.py          # LLM이 수정하는 전략 파일
├── strategy_loader.py   # 동적 로딩 유틸리티
├── data_loader.py       # 시장 데이터 수집
├── backtest.py          # 백테스팅 엔진
├── dashboard.py         # Streamlit 대시보드 (Phase 3에서 구현)
├── strategy_backups/    # 세대별 전략 백업 (Phase 2에서 생성)
├── requirements.txt
├── .env.example
├── .env                 # gitignore 처리됨
└── .gitignore
```

```bash
git add requirements.txt .env.example .gitignore
git commit -m "초기 설정: requirements.txt, .env.example, .gitignore 추가"
```

---

## Task 2: 데이터 수집 모듈 (data_loader.py)

**Files:**
- Create: `data_loader.py`
- Create: `tests/test_data_loader.py`

**Step 1: 테스트 파일 작성**

`tests/test_data_loader.py`:
```python
"""data_loader 모듈 테스트"""
import pytest
import pandas as pd
from unittest.mock import patch, MagicMock
from data_loader import fetch_market_data


class TestFetchMarketData:
    """fetch_market_data 함수 테스트"""

    def test_반환값이_dataframe이어야_한다(self):
        """정상 호출 시 DataFrame을 반환해야 한다"""
        result = fetch_market_data("BTC-USD", days=5)
        assert isinstance(result, pd.DataFrame)

    def test_필수_컬럼이_존재해야_한다(self):
        """반환 DataFrame에 OHLCV 컬럼과 Date 컬럼이 있어야 한다"""
        result = fetch_market_data("BTC-USD", days=5)
        required_columns = ["Open", "High", "Low", "Close", "Volume"]
        for col in required_columns:
            assert col in result.columns, f"컬럼 '{col}'이 없습니다"

    def test_데이터가_비어있지_않아야_한다(self):
        """정상 호출 시 데이터가 1행 이상 반환되어야 한다"""
        result = fetch_market_data("BTC-USD", days=5)
        assert len(result) > 0

    def test_네트워크_오류시_재시도_후_예외_발생(self):
        """네트워크 오류가 지속되면 RuntimeError를 발생시켜야 한다"""
        with patch("data_loader.yf.download") as mock_download:
            mock_download.side_effect = Exception("네트워크 오류")
            with pytest.raises(RuntimeError, match="데이터 수집 실패"):
                fetch_market_data("BTC-USD", days=5)

    def test_mock_데이터로_컬럼_형식_검증(self):
        """mock 데이터를 사용하여 컬럼 타입을 검증한다"""
        mock_df = pd.DataFrame({
            "Open": [50000.0, 51000.0],
            "High": [52000.0, 53000.0],
            "Low": [49000.0, 50000.0],
            "Close": [51000.0, 52000.0],
            "Volume": [1000000, 1100000],
        })
        with patch("data_loader.yf.download") as mock_download:
            mock_download.return_value = mock_df
            result = fetch_market_data("BTC-USD", days=5)
        assert result["Close"].dtype in [float, "float64"]
```

**Step 2: 테스트 실패 확인**

```bash
pytest tests/test_data_loader.py -v
```
예상 결과: `ModuleNotFoundError: No module named 'data_loader'`

**Step 3: data_loader.py 구현**

`data_loader.py`:
```python
"""시장 데이터 수집 모듈.

BTC-USD 등의 심볼에 대해 yfinance를 통해 OHLCV 데이터를 가져온다.
네트워크 오류 시 최대 3회 재시도한다.
"""
import time
import yfinance as yf
import pandas as pd


def fetch_market_data(symbol: str, days: int = 5) -> pd.DataFrame:
    """지정한 심볼의 최근 OHLCV 데이터를 가져온다.

    Args:
        symbol: 주식/암호화폐 심볼 (예: "BTC-USD")
        days: 최근 몇 일 데이터를 가져올지 (기본값: 5)

    Returns:
        Open, High, Low, Close, Volume 컬럼을 포함한 DataFrame.
        인덱스는 날짜(DatetimeIndex).

    Raises:
        RuntimeError: 최대 재시도 횟수 초과 시
    """
    max_retries = 3
    retry_delay = 2  # 초

    for attempt in range(max_retries):
        try:
            period = f"{days}d"
            df = yf.download(symbol, period=period, interval="1h", progress=False)

            # yfinance 반환값이 비어있는 경우 처리
            if df is None or df.empty:
                raise ValueError(f"'{symbol}' 심볼에 대한 데이터가 없습니다")

            # MultiIndex 컬럼 처리 (yfinance 버전에 따라 다름)
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)

            # 필요한 컬럼만 선택
            required_columns = ["Open", "High", "Low", "Close", "Volume"]
            df = df[required_columns].copy()

            # 결측값 제거
            df = df.dropna()

            return df

        except Exception as e:
            if attempt < max_retries - 1:
                print(f"데이터 수집 실패 (시도 {attempt + 1}/{max_retries}): {e}")
                time.sleep(retry_delay)
            else:
                raise RuntimeError(
                    f"데이터 수집 실패: {max_retries}회 시도 후 포기. 마지막 오류: {e}"
                ) from e

    # 도달하지 않는 코드이지만 타입 체커를 위해
    raise RuntimeError("데이터 수집 실패: 알 수 없는 오류")


if __name__ == "__main__":
    # 모듈 직접 실행 시 동작 확인
    print("BTC-USD 최근 5일 데이터 수집 중...")
    df = fetch_market_data("BTC-USD", days=5)
    print(f"수집 완료: {len(df)}행")
    print(df.tail())
```

**Step 4: 테스트 통과 확인**

```bash
pip install -r requirements.txt
pytest tests/test_data_loader.py -v
```
예상 결과: 모든 테스트 PASS (단, `test_반환값이_dataframe이어야_한다` 등 실제 네트워크 호출 테스트는 인터넷 연결 필요)

**Step 5: 직접 실행 확인**

```bash
python data_loader.py
```
예상 출력:
```
BTC-USD 최근 5일 데이터 수집 중...
수집 완료: N행
                          Open          High  ...
```

**Step 6: 커밋**

```bash
git add data_loader.py tests/test_data_loader.py
git commit -m "feat: BTC-USD OHLCV 데이터 수집 모듈 구현 (data_loader.py)"
```

---

## Task 3: 초기 전략 파일 (strategy.py)

**Files:**
- Create: `strategy.py`
- Create: `tests/test_strategy.py`

**Step 1: 테스트 파일 작성**

`tests/test_strategy.py`:
```python
"""strategy.py 테스트.

LLM이 strategy.py를 수정하더라도 이 테스트가 통과해야 한다.
함수 시그니처와 반환 타입 계약을 검증한다.
"""
import pytest
import pandas as pd
import numpy as np
from strategy import calculate_signals


class TestCalculateSignals:
    """calculate_signals 함수의 계약(contract) 테스트"""

    @pytest.fixture
    def sample_df(self):
        """테스트용 OHLCV DataFrame (30일 데이터)"""
        np.random.seed(42)
        n = 100
        close_prices = 50000 + np.cumsum(np.random.randn(n) * 500)
        return pd.DataFrame({
            "Open": close_prices * 0.999,
            "High": close_prices * 1.002,
            "Low": close_prices * 0.998,
            "Close": close_prices,
            "Volume": np.random.randint(1000000, 5000000, n),
        })

    def test_반환값이_series이어야_한다(self, sample_df):
        """반환값은 pandas Series이어야 한다"""
        result = calculate_signals(sample_df)
        assert isinstance(result, pd.Series), "반환값이 pd.Series가 아닙니다"

    def test_반환값_길이가_입력과_동일해야_한다(self, sample_df):
        """반환 Series의 길이는 입력 DataFrame과 동일해야 한다"""
        result = calculate_signals(sample_df)
        assert len(result) == len(sample_df), "반환 Series 길이가 입력과 다릅니다"

    def test_시그널_값이_1_0_마이너스1만_포함해야_한다(self, sample_df):
        """시그널은 1(매수), -1(매도), 0(관망) 값만 포함해야 한다"""
        result = calculate_signals(sample_df)
        # NaN이 아닌 값만 검증
        non_nan = result.dropna()
        valid_values = {1, -1, 0, 1.0, -1.0, 0.0}
        invalid = set(non_nan.unique()) - valid_values
        assert not invalid, f"허용되지 않는 시그널 값: {invalid}"

    def test_빈_dataframe_처리(self):
        """빈 DataFrame 입력 시 빈 Series를 반환해야 한다"""
        empty_df = pd.DataFrame(columns=["Open", "High", "Low", "Close", "Volume"])
        result = calculate_signals(empty_df)
        assert isinstance(result, pd.Series)
        assert len(result) == 0

    def test_데이터가_부족할때_오류없이_처리(self):
        """SMA 계산에 필요한 데이터보다 적을 때 오류 없이 처리해야 한다"""
        small_df = pd.DataFrame({
            "Open": [50000.0],
            "High": [51000.0],
            "Low": [49000.0],
            "Close": [50500.0],
            "Volume": [100000],
        })
        # 예외 없이 실행되어야 한다
        result = calculate_signals(small_df)
        assert isinstance(result, pd.Series)
```

**Step 2: 테스트 실패 확인**

```bash
pytest tests/test_strategy.py -v
```
예상 결과: `ModuleNotFoundError: No module named 'strategy'`

**Step 3: strategy.py 구현**

`strategy.py`:
```python
"""매매 전략 모듈.

이 파일은 LLM이 자동으로 수정하는 핵심 파일이다.
calculate_signals 함수의 시그니처와 반환 타입은 절대 변경하지 않는다.

계약(Contract):
    - 함수명: calculate_signals
    - 인자: df (pd.DataFrame) - Open, High, Low, Close, Volume 컬럼 포함
    - 반환: pd.Series - 1(매수), -1(매도), 0(관망) 값, 입력 df와 동일한 길이
"""
import pandas as pd
import numpy as np


def calculate_signals(df: pd.DataFrame) -> pd.Series:
    """OHLCV 데이터를 분석하여 매매 시그널을 생성한다.

    전략: 단순 이동평균 크로스오버 (SMA 5 vs SMA 20)
    - SMA(5)가 SMA(20)을 상향 돌파하면 매수(1)
    - SMA(5)가 SMA(20)을 하향 돌파하면 매도(-1)
    - 그 외에는 관망(0)

    Args:
        df: OHLCV DataFrame. 최소 컬럼: Close.
            데이터가 부족하거나 비어있으면 0으로 채운 Series 반환.

    Returns:
        시그널 Series: 1(매수), -1(매도), 0(관망).
        인덱스는 입력 df와 동일.
    """
    # 빈 DataFrame 처리
    if df is None or len(df) == 0:
        return pd.Series(dtype=float)

    # Close 컬럼이 없으면 0 시그널 반환
    if "Close" not in df.columns:
        return pd.Series(0, index=df.index)

    close = df["Close"]

    # SMA 계산 (데이터 부족 시 NaN 발생, 이후 fillna로 처리)
    sma_fast = close.rolling(window=5, min_periods=1).mean()
    sma_slow = close.rolling(window=20, min_periods=1).mean()

    # 시그널 초기화 (0: 관망)
    signals = pd.Series(0, index=df.index, dtype=float)

    # 크로스오버 감지
    # 현재 SMA 관계
    fast_above_slow = sma_fast > sma_slow
    # 이전 SMA 관계 (한 행 전)
    prev_fast_above_slow = fast_above_slow.shift(1).fillna(False)

    # 골든 크로스 (상향 돌파): 이전에는 fast <= slow, 현재는 fast > slow
    golden_cross = fast_above_slow & ~prev_fast_above_slow
    # 데드 크로스 (하향 돌파): 이전에는 fast >= slow, 현재는 fast < slow
    dead_cross = ~fast_above_slow & prev_fast_above_slow

    signals[golden_cross] = 1.0   # 매수
    signals[dead_cross] = -1.0    # 매도

    return signals
```

**Step 4: 테스트 통과 확인**

```bash
pytest tests/test_strategy.py -v
```
예상 결과: 모든 테스트 PASS

**Step 5: 커밋**

```bash
git add strategy.py tests/test_strategy.py
git commit -m "feat: SMA 5/20 크로스오버 초기 전략 구현 (strategy.py)"
```

---

## Task 4: 백테스팅 엔진 (backtest.py)

**Files:**
- Create: `backtest.py`
- Create: `tests/test_backtest.py`

**Step 1: 테스트 파일 작성**

`tests/test_backtest.py`:
```python
"""backtest.py 테스트"""
import pytest
import pandas as pd
import numpy as np
from backtest import run_backtest


class TestRunBacktest:
    """run_backtest 함수 테스트"""

    @pytest.fixture
    def sample_df(self):
        """테스트용 가격 데이터 (상승 추세)"""
        n = 50
        close = 50000 + np.arange(n) * 100  # 단순 상승 추세
        return pd.DataFrame({
            "Open": close * 0.999,
            "High": close * 1.002,
            "Low": close * 0.998,
            "Close": close.astype(float),
            "Volume": np.ones(n) * 1000000,
        })

    @pytest.fixture
    def buy_signals(self, sample_df):
        """첫 번째 행에서 매수, 마지막 행에서 매도"""
        signals = pd.Series(0.0, index=sample_df.index)
        signals.iloc[0] = 1.0   # 매수
        signals.iloc[-1] = -1.0  # 매도
        return signals

    @pytest.fixture
    def no_signals(self, sample_df):
        """모든 관망 시그널"""
        return pd.Series(0.0, index=sample_df.index)

    def test_반환값이_dict이어야_한다(self, sample_df, buy_signals):
        """반환값은 dict이어야 한다"""
        result = run_backtest(sample_df, buy_signals)
        assert isinstance(result, dict)

    def test_필수_키가_존재해야_한다(self, sample_df, buy_signals):
        """반환 dict에 필수 키가 있어야 한다"""
        result = run_backtest(sample_df, buy_signals)
        required_keys = ["total_return", "trades", "equity_curve", "win_rate"]
        for key in required_keys:
            assert key in result, f"키 '{key}'가 없습니다"

    def test_total_return이_float이어야_한다(self, sample_df, buy_signals):
        """total_return은 float이어야 한다"""
        result = run_backtest(sample_df, buy_signals)
        assert isinstance(result["total_return"], float)

    def test_trades가_정수이어야_한다(self, sample_df, buy_signals):
        """trades는 0 이상의 정수이어야 한다"""
        result = run_backtest(sample_df, buy_signals)
        assert isinstance(result["trades"], int)
        assert result["trades"] >= 0

    def test_equity_curve가_리스트이어야_한다(self, sample_df, buy_signals):
        """equity_curve는 float 리스트이어야 한다"""
        result = run_backtest(sample_df, buy_signals)
        assert isinstance(result["equity_curve"], list)
        assert all(isinstance(v, float) for v in result["equity_curve"])

    def test_win_rate가_0과_1_사이이어야_한다(self, sample_df, buy_signals):
        """win_rate는 0.0~1.0 범위이어야 한다"""
        result = run_backtest(sample_df, buy_signals)
        assert 0.0 <= result["win_rate"] <= 1.0

    def test_시그널_없을때_0퍼센트_수익률(self, sample_df, no_signals):
        """관망 시그널만 있을 때 수익률은 0%이어야 한다"""
        result = run_backtest(sample_df, no_signals)
        assert result["total_return"] == 0.0
        assert result["trades"] == 0

    def test_빈_데이터_처리(self):
        """빈 데이터 입력 시 기본값 반환"""
        empty_df = pd.DataFrame(columns=["Open", "High", "Low", "Close", "Volume"])
        empty_signals = pd.Series(dtype=float)
        result = run_backtest(empty_df, empty_signals)
        assert result["total_return"] == 0.0
        assert result["trades"] == 0

    def test_상승장에서_매수_시그널은_양수_수익률(self, sample_df, buy_signals):
        """상승 추세에서 초기 매수 시그널은 양수 수익률을 내야 한다"""
        result = run_backtest(sample_df, buy_signals)
        assert result["total_return"] > 0.0
```

**Step 2: 테스트 실패 확인**

```bash
pytest tests/test_backtest.py -v
```
예상 결과: `ModuleNotFoundError: No module named 'backtest'`

**Step 3: backtest.py 구현**

`backtest.py`:
```python
"""백테스팅 엔진 모듈.

strategy.py의 시그널을 기반으로 가상 매매를 시뮬레이션하고 수익률을 계산한다.
거래 수수료 및 슬리피지는 MVP 단계에서 미적용.
"""
import pandas as pd
import numpy as np
from typing import Union


def run_backtest(
    df: pd.DataFrame,
    signals: pd.Series,
) -> dict:
    """시그널 기반 백테스팅을 실행한다.

    Args:
        df: OHLCV DataFrame. 최소 컬럼: Close.
        signals: 매매 시그널 Series. 1(매수), -1(매도), 0(관망).
                 df와 동일한 인덱스를 가져야 한다.

    Returns:
        dict:
            - total_return (float): 전체 수익률 (예: 0.05 = 5%)
            - trades (int): 완성된 거래(매수->매도) 횟수
            - equity_curve (list[float]): 시간별 누적 자산 비율 리스트
            - win_rate (float): 승률 (0.0~1.0)
    """
    # 빈 데이터 처리
    if df is None or len(df) == 0 or signals is None or len(signals) == 0:
        return {
            "total_return": 0.0,
            "trades": 0,
            "equity_curve": [],
            "win_rate": 0.0,
        }

    # 시그널이 모두 0인 경우 (관망)
    non_zero_signals = signals[signals != 0]
    if len(non_zero_signals) == 0:
        equity_curve = [1.0] * len(df)
        return {
            "total_return": 0.0,
            "trades": 0,
            "equity_curve": equity_curve,
            "win_rate": 0.0,
        }

    close = df["Close"].values
    signal_values = signals.values

    # 포지션 추적
    position = 0       # 현재 포지션: 0(없음), 1(롱)
    entry_price = 0.0  # 매수 진입 가격
    equity = 1.0       # 현재 자산 (초기값 1.0 = 100%)
    equity_curve = []
    completed_trades = []  # 완료된 거래의 수익률 목록

    for i in range(len(df)):
        sig = signal_values[i]
        price = float(close[i])

        if sig == 1.0 and position == 0:
            # 매수 진입
            position = 1
            entry_price = price

        elif sig == -1.0 and position == 1:
            # 매도 청산
            trade_return = (price - entry_price) / entry_price
            equity *= (1 + trade_return)
            completed_trades.append(trade_return)
            position = 0
            entry_price = 0.0

        equity_curve.append(float(equity))

    # 포지션이 열린 채로 종료된 경우 마지막 가격으로 청산
    if position == 1 and len(close) > 0:
        final_price = float(close[-1])
        trade_return = (final_price - entry_price) / entry_price
        equity *= (1 + trade_return)
        completed_trades.append(trade_return)
        equity_curve[-1] = float(equity)

    # 통계 계산
    total_return = float(equity - 1.0)
    trades = len(completed_trades)
    win_rate = 0.0
    if trades > 0:
        winning_trades = sum(1 for r in completed_trades if r > 0)
        win_rate = float(winning_trades / trades)

    return {
        "total_return": total_return,
        "trades": trades,
        "equity_curve": equity_curve,
        "win_rate": win_rate,
    }


if __name__ == "__main__":
    # 모듈 직접 실행 시 동작 확인
    from data_loader import fetch_market_data
    from strategy import calculate_signals

    print("BTC-USD 데이터 수집 중...")
    df = fetch_market_data("BTC-USD", days=5)

    print("시그널 계산 중...")
    signals = calculate_signals(df)

    print("백테스팅 실행 중...")
    result = run_backtest(df, signals)

    print("\n=== 백테스트 결과 ===")
    print(f"총 수익률: {result['total_return']:.2%}")
    print(f"거래 횟수: {result['trades']}회")
    print(f"승률: {result['win_rate']:.2%}")
    print(f"Equity Curve 길이: {len(result['equity_curve'])}포인트")
```

**Step 4: 테스트 통과 확인**

```bash
pytest tests/test_backtest.py -v
```
예상 결과: 모든 테스트 PASS

**Step 5: 직접 실행 확인**

```bash
python backtest.py
```
예상 출력:
```
BTC-USD 데이터 수집 중...
시그널 계산 중...
백테스팅 실행 중...

=== 백테스트 결과 ===
총 수익률: X.XX%
거래 횟수: N회
승률: X.XX%
Equity Curve 길이: N포인트
```

**Step 6: 커밋**

```bash
git add backtest.py tests/test_backtest.py
git commit -m "feat: 시그널 기반 백테스팅 엔진 구현 (backtest.py)"
```

---

## Task 5: 동적 로딩 유틸리티 (strategy_loader.py)

**Files:**
- Create: `strategy_loader.py`
- Create: `tests/test_strategy_loader.py`

**Step 1: 테스트 파일 작성**

`tests/test_strategy_loader.py`:
```python
"""strategy_loader.py 테스트"""
import os
import sys
import pytest
import tempfile
import importlib
from strategy_loader import load_strategy


class TestLoadStrategy:
    """load_strategy 함수 테스트"""

    def test_기본_strategy_로드_성공(self):
        """strategy.py를 정상적으로 로드해야 한다"""
        module = load_strategy()
        assert module is not None

    def test_calculate_signals_함수가_존재해야_한다(self):
        """로드된 모듈에 calculate_signals 함수가 있어야 한다"""
        module = load_strategy()
        assert hasattr(module, "calculate_signals"), \
            "strategy 모듈에 calculate_signals 함수가 없습니다"

    def test_calculate_signals가_callable이어야_한다(self):
        """calculate_signals는 호출 가능해야 한다"""
        module = load_strategy()
        assert callable(module.calculate_signals)

    def test_잘못된_경로_처리(self):
        """존재하지 않는 경로 입력 시 RuntimeError를 발생시켜야 한다"""
        with pytest.raises(RuntimeError, match="전략 파일을 찾을 수 없습니다"):
            load_strategy(filepath="/nonexistent/path/strategy.py")

    def test_문법_오류_파일_처리(self, tmp_path):
        """문법 오류가 있는 파일 로드 시 RuntimeError를 발생시켜야 한다"""
        # 문법 오류 파일 생성
        bad_strategy = tmp_path / "bad_strategy.py"
        bad_strategy.write_text("def calculate_signals(df):\n    return !!!invalid!!!\n")

        with pytest.raises(RuntimeError, match="전략 파일 로드 실패"):
            load_strategy(filepath=str(bad_strategy))

    def test_calculate_signals_없는_파일_처리(self, tmp_path):
        """calculate_signals 함수가 없는 파일 로드 시 RuntimeError 발생"""
        incomplete_strategy = tmp_path / "incomplete_strategy.py"
        incomplete_strategy.write_text("def wrong_function(df):\n    pass\n")

        with pytest.raises(RuntimeError, match="calculate_signals 함수가 없습니다"):
            load_strategy(filepath=str(incomplete_strategy))
```

**Step 2: 테스트 실패 확인**

```bash
pytest tests/test_strategy_loader.py -v
```
예상 결과: `ModuleNotFoundError: No module named 'strategy_loader'`

**Step 3: strategy_loader.py 구현**

`strategy_loader.py`:
```python
"""동적 전략 로딩 유틸리티.

importlib을 사용하여 strategy.py를 런타임에 재로드한다.
LLM이 strategy.py를 수정한 후 프로세스 재시작 없이 새 전략을 반영할 수 있다.
"""
import importlib
import importlib.util
import sys
import os
from types import ModuleType


def load_strategy(filepath: str = "strategy.py") -> ModuleType:
    """strategy.py를 로드 또는 재로드한다.

    파일이 이미 로드된 경우 importlib.reload로 최신 버전을 가져온다.
    새 파일인 경우 importlib.util.spec_from_file_location으로 직접 로드한다.

    Args:
        filepath: 로드할 전략 파일 경로 (기본값: "strategy.py")

    Returns:
        calculate_signals 함수를 포함한 모듈 객체

    Raises:
        RuntimeError: 파일이 없거나, 문법 오류가 있거나,
                      calculate_signals 함수가 없을 경우
    """
    abs_path = os.path.abspath(filepath)

    # 파일 존재 확인
    if not os.path.exists(abs_path):
        raise RuntimeError(f"전략 파일을 찾을 수 없습니다: {abs_path}")

    # 모듈 이름 결정 (파일명에서 확장자 제거)
    module_name = os.path.splitext(os.path.basename(abs_path))[0]

    try:
        if module_name in sys.modules:
            # 이미 로드된 모듈이면 reload
            module = sys.modules[module_name]
            module = importlib.reload(module)
        else:
            # 새 파일이면 spec에서 직접 로드
            spec = importlib.util.spec_from_file_location(module_name, abs_path)
            if spec is None or spec.loader is None:
                raise RuntimeError(f"전략 파일 로드 실패: spec 생성 불가 ({abs_path})")
            module = importlib.util.module_from_spec(spec)
            sys.modules[module_name] = module
            spec.loader.exec_module(module)

    except RuntimeError:
        raise
    except (SyntaxError, ImportError) as e:
        # 로드 실패 시 sys.modules에서 제거 (불완전한 모듈 캐시 방지)
        sys.modules.pop(module_name, None)
        raise RuntimeError(f"전략 파일 로드 실패: {e}") from e

    # calculate_signals 함수 존재 확인
    if not hasattr(module, "calculate_signals"):
        sys.modules.pop(module_name, None)
        raise RuntimeError(
            f"calculate_signals 함수가 없습니다: {abs_path}\n"
            "strategy.py는 반드시 calculate_signals(df) 함수를 포함해야 합니다."
        )

    if not callable(module.calculate_signals):
        sys.modules.pop(module_name, None)
        raise RuntimeError(f"calculate_signals가 호출 가능한 함수가 아닙니다: {abs_path}")

    return module


if __name__ == "__main__":
    # 동작 확인
    print("strategy.py 로딩 테스트...")

    # 1. 정상 로드
    module = load_strategy()
    print(f"로드 성공: {module.__name__}")
    print(f"calculate_signals 함수 존재: {hasattr(module, 'calculate_signals')}")

    # 2. 재로드 테스트
    module2 = load_strategy()
    print(f"재로드 성공: {module2.__name__}")

    print("\n모든 테스트 통과!")
```

**Step 4: 테스트 통과 확인**

```bash
pytest tests/test_strategy_loader.py -v
```
예상 결과: 모든 테스트 PASS

**Step 5: 직접 실행 확인**

```bash
python strategy_loader.py
```
예상 출력:
```
strategy.py 로딩 테스트...
로드 성공: strategy
calculate_signals 함수 존재: True
재로드 성공: strategy
모든 테스트 통과!
```

**Step 6: 커밋**

```bash
git add strategy_loader.py tests/test_strategy_loader.py
git commit -m "feat: importlib 기반 strategy.py 동적 로딩 유틸리티 구현"
```

---

## Task 6: 전체 통합 검증

**Files:**
- Create: `tests/__init__.py` (빈 파일, pytest 패키지 인식용)
- Create: `tests/test_integration.py`

**Step 1: 통합 테스트 작성**

`tests/test_integration.py`:
```python
"""통합 테스트: data_loader + strategy + backtest + strategy_loader 연동 검증"""
import pytest
import pandas as pd
from unittest.mock import patch
import numpy as np

from data_loader import fetch_market_data
from strategy import calculate_signals
from backtest import run_backtest
from strategy_loader import load_strategy


class TestIntegration:
    """모듈 간 연동 통합 테스트"""

    @pytest.fixture
    def mock_btc_data(self):
        """테스트용 mock BTC-USD 데이터"""
        n = 100
        np.random.seed(0)
        close = 50000 + np.cumsum(np.random.randn(n) * 200)
        return pd.DataFrame({
            "Open": close * 0.999,
            "High": close * 1.002,
            "Low": close * 0.998,
            "Close": close.astype(float),
            "Volume": np.ones(n) * 2000000,
        })

    def test_전체_파이프라인_mock_데이터로_실행(self, mock_btc_data):
        """data -> signals -> backtest 전체 파이프라인이 오류 없이 실행되어야 한다"""
        with patch("data_loader.yf.download") as mock_download:
            mock_download.return_value = mock_btc_data

            # 1. 데이터 수집
            df = fetch_market_data("BTC-USD", days=5)
            assert len(df) > 0

            # 2. 시그널 생성
            signals = calculate_signals(df)
            assert len(signals) == len(df)

            # 3. 백테스팅
            result = run_backtest(df, signals)
            assert "total_return" in result
            assert "trades" in result
            assert "equity_curve" in result
            assert "win_rate" in result

    def test_strategy_loader_로드_후_calculate_signals_호출(self, mock_btc_data):
        """strategy_loader로 로드한 모듈의 calculate_signals가 정상 동작해야 한다"""
        module = load_strategy()
        signals = module.calculate_signals(mock_btc_data)
        assert isinstance(signals, pd.Series)
        assert len(signals) == len(mock_btc_data)

    def test_equity_curve_길이가_입력_데이터와_동일(self, mock_btc_data):
        """equity_curve 길이는 입력 데이터 행 수와 동일해야 한다"""
        signals = calculate_signals(mock_btc_data)
        result = run_backtest(mock_btc_data, signals)
        assert len(result["equity_curve"]) == len(mock_btc_data)
```

**Step 2: 전체 테스트 실행**

```bash
pytest tests/ -v
```
예상 결과: 모든 테스트 PASS

**Step 3: 직접 실행으로 최종 검증**

Sprint 1 완료 기준 검증:
```bash
# 1. BTC-USD 데이터 수집 확인
python data_loader.py

# 2. 백테스트 실행 확인
python backtest.py

# 3. 동적 로딩 확인
python strategy_loader.py
```

**Step 4: 최종 커밋**

```bash
git add tests/__init__.py tests/test_integration.py
git commit -m "test: 모듈 간 연동 통합 테스트 추가"
```

---

## 완료 기준 (Definition of Done)

- ⬜ `python data_loader.py` 실행 시 BTC-USD 5일 데이터가 DataFrame으로 출력됨
- ⬜ `python backtest.py` 실행 시 초기 strategy.py 기반 수익률 결과가 출력됨
- ⬜ `strategy_loader.py`로 strategy.py 재로드 시 새 로직이 즉시 반영됨
- ⬜ 문법 오류가 있는 strategy.py를 로드할 때 에러 없이 RuntimeError로 처리됨
- ⬜ `pytest tests/ -v` 실행 시 모든 테스트 PASS
- ⬜ 모든 모듈에 한국어 docstring 작성 완료

---

## 예상 산출물

| 파일 | 설명 |
|------|------|
| `requirements.txt` | Python 패키지 의존성 목록 |
| `.env.example` | 환경 변수 템플릿 |
| `.gitignore` | Git 추적 제외 파일 목록 |
| `data_loader.py` | BTC-USD OHLCV 데이터 수집 모듈 |
| `strategy.py` | SMA 5/20 크로스오버 초기 전략 |
| `backtest.py` | 시그널 기반 백테스팅 엔진 |
| `strategy_loader.py` | importlib 기반 동적 로딩 유틸리티 |
| `tests/test_data_loader.py` | 데이터 수집 모듈 테스트 |
| `tests/test_strategy.py` | 전략 모듈 계약 테스트 |
| `tests/test_backtest.py` | 백테스팅 엔진 테스트 |
| `tests/test_strategy_loader.py` | 동적 로딩 유틸리티 테스트 |
| `tests/test_integration.py` | 모듈 간 연동 통합 테스트 |

---

## 의존성 및 리스크

| 리스크 | 영향도 | 완화 방안 |
|--------|--------|-----------|
| yfinance API 불안정 | 중간 | 재시도 로직 3회 + mock 데이터로 테스트 |
| yfinance MultiIndex 컬럼 (버전별 차이) | 낮음 | `get_level_values(0)` 처리 포함 |
| importlib.reload 캐시 문제 | 낮음 | sys.modules 직접 관리로 해결 |
| 데이터 부족 시 SMA 계산 오류 | 낮음 | `min_periods=1` 옵션으로 처리 |

---

## 다음 스프린트 연결

Sprint 1 완료 후 Sprint 2에서 다음 인터페이스를 사용합니다:

```python
# Sprint 2에서 사용하는 Sprint 1 인터페이스
from data_loader import fetch_market_data   # fetch_market_data(symbol, days) -> DataFrame
from strategy_loader import load_strategy   # load_strategy(filepath) -> Module
from backtest import run_backtest           # run_backtest(df, signals) -> dict

# 핵심 계약: strategy.py의 함수 시그니처
# calculate_signals(df: pd.DataFrame) -> pd.Series
# 반환값: 1(매수), -1(매도), 0(관망)
```
