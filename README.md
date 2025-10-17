# 서울 공공서비스 예약 보조 AI Agent

멀티 에이전트(요청분석 → 가용조회 → 추천/조정 → 응답/유도)로
서울 열린데이터 공공서비스예약 API와 연동합니다.

## 빠른 시작
1) `python -m venv .venv && source .venv/bin/activate` (Windows: `.venv\Scripts\activate`)
2) `pip install -r requirements.txt`
3) `.env.example`를 `.env`로 복사 후 실제 키/엔드포인트 입력
4) `make web` (또는 `streamlit run apps/web/app.py`)

## 환경변수
- `SEOUL_API_BASE`: `http://openapi.seoul.go.kr:8088`
- `SEOUL_API_KEY`: 열린데이터 인증키
- `AOAI_*`: Azure OpenAI 설정 (Chat: gpt-4o/4o-mini 등)

## 주의
- 데이터셋 스키마는 데이터셋별로 약간 상이할 수 있으므로 UI/파서를 필요 시 보정하세요.
- 예약 상세 링크는 SVCID를 rsvsvcid로 전달합니다(PC/Mobile).
