from datetime import datetime

def _parse(s: str):
    if not s: return None
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try: return datetime.strptime(s, fmt)
        except ValueError: pass
    return None

def _score(item: dict, slots: dict) -> float:
    score = 0.0
    status = (item.get("svc", {}).get("status") or "")
    if any(k in status for k in ("접수", "신청", "예약", "가능")):
        score += 5

    dr = (slots.get("date_range") or "").strip()
    use_from = item.get("schedule", {}).get("use_from")
    use_to   = item.get("schedule", {}).get("use_to")
    if dr and "~" in dr and use_from and use_to:
        a,b = [x.strip() for x in dr.split("~",1)]
        ra, rb = _parse(a), _parse(b)
        ua, ub = _parse(use_from), _parse(use_to)
        if ra and rb and ua and ub:
            latest_start = max(ra, ua)
            earliest_end = min(rb, ub)
            if latest_start <= earliest_end:
                score += 3
    return score

def run(state: dict) -> dict:
    slots = state.get("slots", {})
    cands = state.get("availability_candidates", [])
    ranked = sorted(cands, key=lambda x: _score(x, slots), reverse=True)

    alternatives = []
    if not ranked and slots.get("date_range"):
        alternatives = [{"suggest_date": f"{slots['date_range']} ±1일", "reason": "해당 기간 접수/이용 불가"}]

    state["ranked_options"] = ranked[:10]
    state["alternatives"] = alternatives
    return state
