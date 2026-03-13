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
