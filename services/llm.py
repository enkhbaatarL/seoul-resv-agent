import json
from typing import Dict, Any
from services.aoai import get_chat_client, chat_model

SYSTEM_PROMPT = (
    "너는 서울 공공서비스 예약 보조 에이전트의 슬롯 추출기다. "
    "사용자 입력으로부터 다음 JSON만 반환해: "
    "{region, date_range, time_range, category, people, must_have, nice_to_have}. "
    "규칙: "
    "1) region은 서울시 구 단위(예: 강남구). "
    "2) category는 {수영장, 체육관, 축구장, 배드민턴장, 테니스장, 교육, 문화행사} 중 최근접. "
    "3) date_range는 'YYYY-MM-DD' 또는 'YYYY-MM-DD~YYYY-MM-DD'. "
    "4) time_range는 '오전/오후/저녁' 등 자연어 가능. "
    "5) people은 정수(없으면 null). "
    "6) must_have/nice_to_have는 배열. "
    "오직 JSON만, 설명 금지."
)

def classify_and_extract_slots(user_query: str) -> Dict[str, Any]:
    client = get_chat_client()
    try:
        res = client.chat.completions.create(
            model=chat_model(True),
            temperature=0.1,
            messages=[
                {"role":"system","content": SYSTEM_PROMPT},
                {"role":"user","content": user_query}
            ],
        )
        content = res.choices[0].message.content
        return json.loads(content)
    except Exception:
        # fallback 최소 구조
        return {
            "region": None,
            "date_range": None,
            "time_range": None,
            "category": None,
            "people": None,
            "must_have": [],
            "nice_to_have": []
        }
