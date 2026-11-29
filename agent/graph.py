"""Single LangGraph workflow: user question -> bounded tool agent -> answer."""
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_core.messages import HumanMessage, SystemMessage
from agent.prompts import SYSTEM_PROMPT
from agent.tools import make_tools

class AgentState(TypedDict):
    question: str
    messages: Annotated[list, add_messages]
    evidence: list
    answer: str

def build_graph(store, model):
    workflow = StateGraph(AgentState)
    tools = make_tools(store)

    def answer_node(state):
        if model is None:
            return {"answer": ("LLM is not configured. Use the Inventory Expiry Queue, "
                               "Exact Claim Lookup and Dataset Status sections. Add "
                               "OPENROUTER_API_KEY to Streamlit secrets to enable Q&A."),
                    "evidence": []}
        from langgraph.prebuilt import create_react_agent
        agent = create_react_agent(model, tools, prompt=SYSTEM_PROMPT)
        result = agent.invoke({"messages": [HumanMessage(content=state["question"])]})
        last = result["messages"][-1]
        return {"answer": str(last.content), "evidence": []}

    workflow.add_node("respond", answer_node)
    workflow.add_edge(START, "respond")
    workflow.add_edge("respond", END)
    return workflow.compile()
