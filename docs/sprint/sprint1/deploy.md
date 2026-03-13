# Sprint 1 배포 가이드

## 자동 검증 결과

### ✅ 자동 검증 완료

| 항목 | 결과 |
|------|------|
| `pytest tests/ -v` (25개 테스트) | ✅ 25 passed, 3 deselected (network 마커) |
| `strategy_loader.py` 로드/재로드 | ✅ 정상 동작 확인 |
| strategy.py 함수 계약 (시그니처, 반환 타입) | ✅ 통과 |
| backtest.py 시뮬레이션 로직 | ✅ 통과 |
| 모듈 간 통합 테스트 (mock 데이터) | ✅ 통과 |

### ⬜ 수동 검증 필요

| 항목 | 이유 |
|------|------|
| `python data_loader.py` (실제 BTC-USD 데이터 수집) | SSL 인증서 환경 설정 필요 (아래 참조) |
| `python backtest.py` (실제 데이터 기반 백테스팅) | SSL 인증서 환경 설정 필요 |
| `pytest tests/ -m network` (실제 네트워크 테스트) | SSL 인증서 환경 설정 필요 |

---

## SSL 인증서 환경 설정 (필수)

기업 네트워크 또는 프록시 환경에서 yfinance의 Yahoo Finance API 연결 시 SSL 오류가 발생합니다.

### 증상
```
Failed to get ticker 'BTC-USD' reason: Failed to perform,
curl: (60) SSL certificate problem: unable to get local issuer certificate.
```

### 해결 방법

**방법 1: Windows 시스템 인증서 내보내기 (권장)**
1. `Win + R` → `certmgr.msc` 실행
2. 신뢰할 수 있는 루트 인증 기관 → 인증서 → 기업 루트 CA 내보내기 (DER 형식)
3. 환경 변수 설정:
   ```bash
   export REQUESTS_CA_BUNDLE=/path/to/corporate-ca.crt
   export CURL_CA_BUNDLE=/path/to/corporate-ca.crt
   ```

**방법 2: certifi에 기업 CA 추가**
```bash
pip install certifi
# 기업 CA를 certifi CA 번들에 추가
cat /path/to/corporate-ca.crt >> $(python -c "import certifi; print(certifi.where())")
```

**방법 3: VPN 없이 직접 인터넷 연결 환경에서 실행**

---

## Sprint 1 완료 기준

- ✅ `pytest tests/ -v` 실행 시 모든 테스트 PASS (25/25)
- ✅ `strategy_loader.py`로 strategy.py 재로드 시 새 로직이 즉시 반영됨
- ✅ 문법 오류가 있는 strategy.py를 로드할 때 에러 없이 RuntimeError로 처리됨
- ✅ 모든 모듈에 한국어 docstring 작성 완료
- ⬜ `python data_loader.py` 실행 시 BTC-USD 5일 데이터가 DataFrame으로 출력됨 (SSL 설정 후)
- ⬜ `python backtest.py` 실행 시 초기 strategy.py 기반 수익률 결과가 출력됨 (SSL 설정 후)

---

## 다음 단계 (Sprint 2 준비)

Sprint 2 시작 전 다음을 확인하세요:
1. SSL 인증서 환경 설정 완료 후 `python data_loader.py` 실행 확인
2. 실제 데이터 기반 `python backtest.py` 실행 확인
3. `git checkout -b sprint2` 로 새 브랜치 생성
