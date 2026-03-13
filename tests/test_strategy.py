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
