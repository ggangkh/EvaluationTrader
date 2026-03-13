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

    def test_런타임_오류_파일_처리(self, tmp_path):
        """실행 시 NameError가 발생하는 파일 로드 시 RuntimeError로 래핑되어야 한다"""
        bad_runtime = tmp_path / "bad_runtime.py"
        bad_runtime.write_text("x = undefined_variable\ndef calculate_signals(df): pass\n")

        with pytest.raises(RuntimeError, match="전략 파일 로드 실패"):
            load_strategy(filepath=str(bad_runtime))
