import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

import requests
from typing import Dict, List, Optional
from urllib.parse import urlencode
from datetime import datetime, timezone
from config.settings import settings

# 카테고리 → 데이터셋
SERVICE_MAP = {
    "수영장": "ListPublicReservationSport",
    "체육관": "ListPublicReservationSport",
    "축구장": "ListPublicReservationSport",
    "배드민턴장": "ListPublicReservationSport",
    "테니스장": "ListPublicReservationSport",
    "교육": "ListPublicReservationEducation",
    "문화행사": "ListPublicReservationCulture",
}

def _paged_get(service_name: str, start: int = 1, limit: Optional[int] = None) -> List[Dict]:
    """
    Seoul OpenAPI 페이징 조회
    
    Args:
        service_name: API 서비스명
        start: 시작 인덱스
        limit: 최대 조회 개수
    
    Returns:
        조회된 데이터 리스트
    """
    # ✅ 수정: AnyHttpUrl을 문자열로 변환
    base = str(settings.seoul_api_base).rstrip("/")
    key = settings.seoul_api_key
    page_size = min(int(settings.seoul_page_size), 1000)
    
    rows: List[Dict] = []
    fetched = 0
    
    while True:
        #end = start + page_size - 1
        end = start + 10
        service_name = "tvYeyakCOllect"
        
        # API URL 생성
        url = f"{base}/{key}/json/{service_name}/{start}/{end}/"
        
        try:
            r = requests.get(url, timeout=settings.seoul_timeout_sec)
            r.raise_for_status()
            data = r.json()
            
            # 서비스명에 해당하는 데이터 블록 가져오기
            block = data.get(service_name) or {}
            row = block.get("row") or []
            
            # 데이터가 없으면 종료
            if not row:
                break
            
            rows.extend(row)
            fetched += len(row)
            
            # 제한 개수에 도달했거나 마지막 페이지면 종료
            if (limit and fetched >= limit) or len(row) < page_size:
                break
            
            # 다음 페이지로
            start = end + 1
            
        except requests.exceptions.RequestException as e:
            print(f"❌ API 호출 실패: {url}")
            print(f"   오류: {str(e)}")
            break
        except Exception as e:
            print(f"❌ 데이터 처리 오류: {str(e)}")
            break
    
    return rows


def list_services(category: str) -> List[Dict]:
    """
    카테고리별 서비스 목록 조회
    
    Args:
        category: 카테고리명 (수영장, 체육관 등)
    
    Returns:
        서비스 목록
    """
    svc = SERVICE_MAP.get(category, "ListPublicReservationSport")
    return _paged_get(svc, start=1, limit=1000)


def filter_services(
    items: List[Dict], 
    region: Optional[str], 
    category: Optional[str]
) -> List[Dict]:
    """
    지역 및 카테고리로 서비스 필터링
    
    Args:
        items: 전체 서비스 목록
        region: 지역명 (예: 강남구)
        category: 카테고리명
    
    Returns:
        필터링된 서비스 목록
    """
    region = (region or "").replace(" ", "")
    cat = (category or "").replace(" ", "")
    
    out = []
    for it in items:
        areanm = (it.get("AREANM") or "").replace(" ", "")
        minc = (it.get("MINCLASSNM") or "").replace(" ", "")
        maxc = (it.get("MAXCLASSNM") or "").replace(" ", "")
        
        # 지역 필터
        if region and region not in areanm:
            continue
        
        # 카테고리 필터
        if cat and (cat not in minc and cat not in maxc):
            continue
        
        out.append(it)
    
    return out


def _parse_utc(s: Optional[str]):
    """
    날짜 문자열을 UTC datetime으로 파싱
    
    Args:
        s: 날짜 문자열
    
    Returns:
        datetime 객체 또는 None
    """
    if not s:
        return None
    
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            # 서울 로컬이지만 비교 일관성 위해 utc로 취급
            return datetime.strptime(s, fmt).replace(tzinfo=timezone.utc)
        except ValueError:
            pass
    
    return None


def _in_period(now: datetime, begin: Optional[str], end: Optional[str]) -> bool:
    """
    현재 시간이 기간 내에 있는지 확인
    
    Args:
        now: 현재 시간
        begin: 시작 시간 문자열
        end: 종료 시간 문자열
    
    Returns:
        기간 내 여부
    """
    b = _parse_utc(begin)
    e = _parse_utc(end)
    
    if b and now < b:
        return False
    if e and now > e:
        return False
    
    return True


def build_reservation_link_from_svcid(svcid: str, mobile: bool = False) -> str:
    """
    서비스 ID로 예약 링크 생성
    
    Args:
        svcid: 서비스 ID
        mobile: 모바일 링크 여부
    
    Returns:
        예약 링크 URL
    """
    base = "https://yeyak.seoul.go.kr/mobile/detailView.web" if mobile \
           else "https://yeyak.seoul.go.kr/reservation/view.web"
    
    return f"{base}?{urlencode({'rsvsvcid': svcid})}"


# ===== 추가 유틸리티 함수 =====

def get_facility_info(item: Dict) -> Dict:
    """
    API 응답에서 시설 정보 추출
    
    Args:
        item: API 응답 아이템
    
    Returns:
        정제된 시설 정보
    """
    return {
        "id": item.get("SVCID", ""),
        "name": item.get("SVCNM", "N/A"),
        "place": item.get("PLACENM", "N/A"),
        "area": item.get("AREANM", "N/A"),
        "category": item.get("MINCLASSNM", "N/A"),
        "status": item.get("SVCSTATNM", "N/A"),
        "use_start": item.get("V_MIN", "N/A"),
        "use_end": item.get("V_MAX", "N/A"),
        "payment": item.get("PAYATNM", "무료"),
        "url": build_reservation_link_from_svcid(item.get("SVCID", "")),
        "tel": item.get("TELNO", "N/A"),
        "img_url": item.get("IMGURL", ""),
        "x_coord": item.get("X", ""),
        "y_coord": item.get("Y", ""),
    }


def search_facilities(
    category: str,
    region: Optional[str] = None,
    limit: int = 100
) -> List[Dict]:
    """
    시설 통합 검색
    
    Args:
        category: 카테고리 (수영장, 체육관 등)
        region: 지역명 (강남구 등)
        limit: 최대 결과 수
    
    Returns:
        검색된 시설 목록
    """
    # 1. API에서 데이터 조회
    items = list_services(category)
    
    # 2. 필터링
    filtered = filter_services(items, region, category)
    
    # 3. 정보 추출
    results = []
    for item in filtered[:limit]:
        info = get_facility_info(item)
        results.append(info)
    
    return results


# ===== 테스트 코드 =====
if __name__ == "__main__":
    print("🔍 Seoul OpenAPI 테스트\n")
    
    # 1. 수영장 검색
    print("1. 강남구 수영장 검색...")
    results = search_facilities("수영장", "강남구", limit=3)
    
    print(f"   검색 결과: {len(results)}건\n")
    
    for i, item in enumerate(results, 1):
        print(f"   [{i}] {item['name']}")
        print(f"       위치: {item['area']} {item['place']}")
        print(f"       상태: {item['status']}")
        print(f"       예약: {item['url']}")
        print()
    
    # 2. 체육관 검색
    print("2. 마포구 체육관 검색...")
    results = search_facilities("체육관", "마포구", limit=3)
    print(f"   검색 결과: {len(results)}건\n")