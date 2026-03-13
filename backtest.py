"""백테스팅 엔진 모듈.

strategy.py의 시그널을 기반으로 가상 매매를 시뮬레이션하고 수익률을 계산한다.
거래 수수료 및 슬리피지는 MVP 단계에서 미적용.
"""
import pandas as pd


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

    # 인덱스 정렬 보장: LLM이 strategy.py를 수정하여 인덱스가 달라질 경우 대응
    signals = signals.reindex(df.index, fill_value=0.0)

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
