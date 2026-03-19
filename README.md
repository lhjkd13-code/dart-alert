# DART 공시 알리미

관심 종목의 신규 공시를 주기적으로 확인하고 알려주는 프로그램입니다.
[OpenDART API](https://opendart.fss.or.kr/)를 사용합니다.

## 설치

```bash
pip install -r requirements.txt
```

## 설정

### 1. API 키 설정

`.env` 파일을 생성하고 OpenDART API 키를 입력하세요:

```bash
cp .env.example .env
# .env 파일을 열어 API 키를 입력
```

### 2. 관심 종목 설정

`config.yaml` 파일에서 관심 종목을 추가/수정하세요:

```yaml
watchlist:
  - code: "005930"    # 삼성전자
    name: "삼성전자"
  - code: "000660"    # SK하이닉스
    name: "SK하이닉스"
```

### 3. 체크 주기 설정 (선택)

```yaml
check_interval: 300  # 초 단위 (기본: 5분)
days_back: 1         # 최근 며칠간의 공시를 확인할지
```

## 실행

```bash
python main.py
```

## 주요 종목코드 참고

| 종목코드 | 회사명 |
|----------|--------|
| 005930 | 삼성전자 |
| 000660 | SK하이닉스 |
| 035420 | NAVER |
| 035720 | 카카오 |
| 005380 | 현대차 |
| 068270 | 셀트리온 |
| 207940 | 삼성바이오로직스 |
| 006400 | 삼성SDI |
| 051910 | LG화학 |
| 373220 | LG에너지솔루션 |
