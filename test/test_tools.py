from agents.tools.normalizers import normalize_category, normalize_region

def test_normalize_category():
    assert normalize_category("수영 좋아요") == "수영장"
    assert normalize_category("헬스장") == "체육관"

def test_normalize_region():
    assert normalize_region("서울 강남구") == "강남구"
    assert normalize_region("송파구") == "송파구"
