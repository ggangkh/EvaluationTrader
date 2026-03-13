"""data_loader 모듈 테스트"""
import pytest
import pandas as pd
from unittest.mock import patch, MagicMock
from data_loader import fetch_market_data


class TestFetchMarketData:
    """fetch_market_data 함수 테스트"""

    @pytest.mark.network
    def test_반환값이_dataframe이어야_한다(self):
        """정상 호출 시 DataFrame을 반환해야 한다 (실제 네트워크 필요)"""
        result = fetch_market_data("BTC-USD", days=5)
        assert isinstance(result, pd.DataFrame)

    @pytest.mark.network
    def test_필수_컬럼이_존재해야_한다(self):
        """반환 DataFrame에 OHLCV 컬럼이 있어야 한다 (실제 네트워크 필요)"""
        result = fetch_market_data("BTC-USD", days=5)
        required_columns = ["Open", "High", "Low", "Close", "Volume"]
        for col in required_columns:
            assert col in result.columns, f"컬럼 '{col}'이 없습니다"

    @pytest.mark.network
    def test_데이터가_비어있지_않아야_한다(self):
        """정상 호출 시 데이터가 1행 이상 반환되어야 한다 (실제 네트워크 필요)"""
        result = fetch_market_data("BTC-USD", days=5)
        assert len(result) > 0

    def test_네트워크_오류시_재시도_후_예외_발생(self):
        """네트워크 오류가 지속되면 RuntimeError를 발생시켜야 한다"""
        with patch("data_loader.yf.download") as mock_download:
            mock_download.side_effect = Exception("네트워크 오류")
            with pytest.raises(RuntimeError, match="데이터 수집 실패"):
                fetch_market_data("BTC-USD", days=5, retry_delay=0)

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
