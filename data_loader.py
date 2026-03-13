"""시장 데이터 수집 모듈.

BTC-USD 등의 심볼에 대해 yfinance를 통해 OHLCV 데이터를 가져온다.
네트워크 오류 시 최대 3회 재시도한다.
"""
import time
import yfinance as yf
import pandas as pd


def fetch_market_data(symbol: str, days: int = 5, retry_delay: float = 2.0) -> pd.DataFrame:
    """지정한 심볼의 최근 OHLCV 데이터를 가져온다.

    Args:
        symbol: 주식/암호화폐 심볼 (예: "BTC-USD")
        days: 최근 몇 일 데이터를 가져올지 (기본값: 5)
        retry_delay: 재시도 간 대기 시간(초). 테스트에서 0으로 전달 가능 (기본값: 2.0)

    Returns:
        Open, High, Low, Close, Volume 컬럼을 포함한 DataFrame.
        인덱스는 날짜(DatetimeIndex).

    Raises:
        RuntimeError: 최대 재시도 횟수 초과 시
    """
    max_retries = 3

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
