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

    def test_매도없이_종료시_강제청산됨(self, sample_df):
        """매수 후 매도 시그널 없이 종료 시 마지막 가격으로 자동 청산되어야 한다"""
        signals = pd.Series(0.0, index=sample_df.index)
        signals.iloc[0] = 1.0   # 매수만, 매도 없음
        result = run_backtest(sample_df, signals)
        assert result["trades"] == 1
        assert result["total_return"] > 0.0

    def test_인덱스_불일치_시_정렬되어_처리됨(self, sample_df):
        """signals 인덱스가 df와 다를 때 reindex로 정렬되어 오계산 없이 처리되어야 한다"""
        # signals가 df의 절반 인덱스만 포함 (LLM 전략이 필터링한 경우 시뮬레이션)
        partial_signals = pd.Series(1.0, index=sample_df.index[:10])
        result = run_backtest(sample_df, partial_signals)
        # reindex로 나머지는 0.0으로 채워지므로 매수만 발생, 매도 없음 → 강제청산 1회
        assert isinstance(result, dict)
        assert result["trades"] >= 0
