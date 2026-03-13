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
    except Exception as e:
        # 로드 실패 시 sys.modules에서 제거 (불완전한 모듈 캐시 방지)
        # SyntaxError, ImportError, NameError 등 모든 예외를 RuntimeError로 래핑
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
