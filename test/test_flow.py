from agents.flows.seoul_multi_agent_flow import build_graph

def test_graph_runs_minimally():
    g = build_graph()
    out = g.invoke({"user_query": "이번 주말 강남구 수영장"})
    assert isinstance(out, dict)
    assert "final_response" in out or "availability_candidates" in out
