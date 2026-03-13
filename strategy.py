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

    # SMA 계산
    # min_periods=1: 데이터가 window보다 적어도 오류 없이 동작하도록 허용.
    # 단, 초기 20봉 미만 구간에서는 SMA(20)이 실제 20봉 평균이 아니므로
    # 이 구간의 크로스오버 신호는 통계적 신뢰성이 낮다. (의도적 설계)
    sma_fast = close.rolling(window=5, min_periods=1).mean()
    sma_slow = close.rolling(window=20, min_periods=1).mean()

    # 시그널 초기화 (0: 관망)
    signals = pd.Series(0, index=df.index, dtype=float)

    # 크로스오버 감지
    # 현재 SMA 관계
    fast_above_slow = sma_fast > sma_slow
    # 이전 SMA 관계 (한 행 전)
    prev_fast_above_slow = fast_above_slow.shift(1, fill_value=False)

    # 골든 크로스 (상향 돌파): 이전에는 fast <= slow, 현재는 fast > slow
    golden_cross = fast_above_slow & ~prev_fast_above_slow
    # 데드 크로스 (하향 돌파): 이전에는 fast >= slow, 현재는 fast < slow
    dead_cross = ~fast_above_slow & prev_fast_above_slow

    signals[golden_cross] = 1.0   # 매수
    signals[dead_cross] = -1.0    # 매도

    return signals
