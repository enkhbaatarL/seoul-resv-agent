from typing import List, Dict
from agents.tools.seoul_reservation_api import (
    list_services, filter_services, build_reservation_link_from_svcid, _in_period
)
from agents.tools.normalizers import normalize_category, normalize_region
from datetime import datetime, timezone

def run(state: dict) -> dict:
    s = state.get("slots", {})
    region = normalize_region(s.get("region"))
    category = normalize_category(s.get("category"))
    now = datetime.now(timezone.utc)

    # 1 카테고리별 조회
    items = list_services(category or "체육관")

    # 2 지역/분류 필터
    items = filter_services(items, region=region, category=category)

    # 3 접수기간/이용기간/상태 필터
    results: List[Dict] = []
    for it in items:
        status = (it.get("SVCSTATNM") or "").strip()  # '접수중', '마감' 등
        rcpt_from, rcpt_to = it.get("RCPTBGNDT"), it.get("RCPTENDDT")
        use_from, use_to   = it.get("SVCOPNBGNDT"), it.get("SVCOPNENDDT")

        if not _in_period(now, rcpt_from, rcpt_to):
            continue
        if "마감" in status or "종료" in status:
            continue

        svcid = it.get("SVCID")
        results.append({
            "facility": {
                "name": it.get("SVCNM") or it.get("PLACENM"),
                "region": it.get("AREANM"),
                "category_large": it.get("MINCLASSNM"),
                "category_small": it.get("MAXCLASSNM"),
                "place": it.get("PLACENM"),
                "tel": it.get("TELNO"),
            },
            "schedule": {
                "use_from": use_from,
                "use_to": use_to,
                "rcpt_from": rcpt_from,
                "rcpt_to": rcpt_to,
                "time": it.get("USETIME"),
            },
            "svc": {
                "svcid": svcid,
                "price": it.get("PAYATNM"),
                "img": it.get("IMGURL"),
                "status": status,
                "links": {
                    "pc": build_reservation_link_from_svcid(svcid, mobile=False) if svcid else None,
                    "mobile": build_reservation_link_from_svcid(svcid, mobile=True) if svcid else None,
                }
            },
        })

    state["availability_candidates"] = results
    return state
