def run(state: dict) -> dict:
    ranked = state.get("ranked_options", []) or state.get("availability_candidates", [])
    top3 = []
    for item in ranked[:3]:
        fac = item["facility"]; sch = item["schedule"]; svc = item["svc"]
        top3.append({
            "name": fac.get("name"),
            "region": fac.get("region"),
            "category": f'{fac.get("category_large","")}/{fac.get("category_small","")}',
            "place": fac.get("place"),
            "tel": fac.get("tel"),
            "time": sch.get("time"),
            "use_period": f"{sch.get('use_from')} ~ {sch.get('use_to')}",
            "apply_period": f"{sch.get('rcpt_from')} ~ {sch.get('rcpt_to')}",
            "status": svc.get("status"),
            "price": svc.get("price"),
            "pc_link": svc["links"]["pc"],
            "mobile_link": svc["links"]["mobile"],
        })

    cautions = [
        "최종 예약 가능 여부는 결제/접수 단계에서 변동될 수 있습니다.",
        "열린데이터-예약포털 간 동기화 지연으로 일부 정보가 상이할 수 있습니다.",
        "SVCID를 rsvsvcid로 전달하는 공식 상세 페이지 링크(PC/Mobile)를 제공합니다."
    ]

    state["final_response"] = {
        "summary": f"{len(ranked)}건 중 상위 3건을 추천합니다.",
        "top": top3,
        "alternatives": state.get("alternatives", []),
        "cautions": cautions
    }
    return state
