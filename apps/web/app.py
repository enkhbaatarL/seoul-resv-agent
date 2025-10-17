import os, sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))
import streamlit as st
from agents.flows.seoul_multi_agent_flow import build_graph

st.set_page_config(page_title="서울 공공서비스 예약 보조", layout="wide")
st.title("서울 공공서비스 예약 보조 AI Agent")

# ===== Sidebar: 검색 입력 =====
with st.sidebar:
    st.header("🔍 검색")
    EX = "예) 이번 주 토요일 오전, 강서구 수영장 2명 / 다음 주말 송파구 테니스장 오전"
    user_query = st.text_input(
        "시설/지역/날짜/시간 입력", 
        placeholder=EX,
        help="원하는 시설, 지역, 날짜, 시간을 자연어로 입력하세요"
    )
    search_button = st.button("조회", type="primary", use_container_width=True)

# ===== Main: 검색 결과 표시 =====
if search_button and user_query.strip():
    with st.spinner("검색 중..."):
        graph = build_graph()
        state = graph.invoke({"user_query": user_query.strip()})
        resp = state.get("final_response", {})
    
    st.subheader(resp.get("summary", "결과 요약"))
    
    for i, item in enumerate(resp.get("top", []), start=1):
        st.markdown(f"### {i}. {item['name']}")
        cols = st.columns([2, 2, 2, 2])
        
        with cols[0]:
            st.write(f"**지역**: {item['region']}")
            st.write(f"**카테고리**: {item['category']}")
            st.write(f"**장소**: {item['place']}")
        
        with cols[1]:
            st.write(f"**이용기간**: {item['use_period']}")
            st.write(f"**접수기간**: {item['apply_period']}")
            st.write(f"**시간**: {item['time']}")
        
        with cols[2]:
            st.write(f"**상태**: {item['status']}")
            st.write(f"**요금**: {item['price']}")
            if item.get("tel"): 
                st.write(f"**문의**: {item['tel']}")
        
        with cols[3]:
            if item.get("pc_link"): 
                st.link_button("예약(PC)", item["pc_link"])
            if item.get("mobile_link"): 
                st.link_button("예약(모바일)", item["mobile_link"])
        
        st.divider()
    
    if resp.get("alternatives"):
        st.subheader("💡 대체 제안")
        for alt in resp["alternatives"]:
            st.write(f"- {alt.get('suggest_date')} ({alt.get('reason')})")
    
    if resp.get("cautions"):
        st.subheader("⚠️ 유의사항")
        for c in resp["cautions"]:
            st.write(f"- {c}")

elif search_button:
    st.warning("검색어를 입력해주세요.")
else:
    st.info("👈 좌측 사이드바에서 검색 조건을 입력하세요.")