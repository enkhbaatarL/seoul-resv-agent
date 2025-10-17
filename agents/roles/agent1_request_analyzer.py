from services.llm import classify_and_extract_slots

def run(state: dict) -> dict:
    user_query = state.get("user_query","")
    slots = classify_and_extract_slots(user_query)
    state["slots"] = slots
    return state
