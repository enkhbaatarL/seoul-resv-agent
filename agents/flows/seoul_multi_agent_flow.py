from langgraph.graph import StateGraph, END
from agents.roles import (
    agent1_request_analyzer as A1,
    agent2_availability_check as A2,
    agent3_recommend_adjust as A3,
    agent4_respond_and_prompt as A4,
)

def build_graph():
    g = StateGraph(dict)
    g.add_node("agent1", A1.run)
    g.add_node("agent2", A2.run)
    g.add_node("agent3", A3.run)
    g.add_node("agent4", A4.run)
    g.set_entry_point("agent1")
    g.add_edge("agent1", "agent2")
    g.add_edge("agent2", "agent3")
    g.add_edge("agent3", "agent4")
    g.add_edge("agent4", END)
    return g.compile()
