KOR_CATEGORY_MAP = {
    "수영": "수영장", "수영장": "수영장",
    "헬스": "체육관", "체육": "체육관", "체육관": "체육관",
    "풋살": "축구장", "축구": "축구장",
    "배드민턴": "배드민턴장",
    "테니스": "테니스장",
    "교육": "교육",
    "문화": "문화행사", "공연": "문화행사", "전시": "문화행사",
}

SEOUL_GU = [
    "강남구","강동구","강북구","강서구","관악구","광진구","구로구","금천구",
    "노원구","도봉구","동대문구","동작구","마포구","서대문구","서초구","성동구",
    "성북구","송파구","양천구","영등포구","용산구","은평구","종로구","중구","중랑구"
]

def normalize_category(text: str) -> str:
    if not text: return None
    for k, v in KOR_CATEGORY_MAP.items():
        if k in text:
            return v
    return text

def normalize_region(text: str) -> str:
    if not text: return None
    text = text.strip()
    for gu in SEOUL_GU:
        if gu in text:
            return gu
    if text.endswith("구"):
        return text
    return None
