# from typing_extensions import TypedDict
# from langgraph.graph import StateGraph, START, END
# import time


# class State(TypedDict, total=False):
#     question: str
#     research: str
#     analysis: str
#     answer: str


# def research_node(state: State):
#     time.sleep(2)

#     return {
#         "research": "LangGraph is used to build AI agents."
#     }


# def analysis_node(state: State):
#     time.sleep(2)

#     return {
#         "analysis": "LangGraph supports stateful workflows."
#     }


# def answer_node(state: State):
#     time.sleep(2)

#     return {
#         "answer": "LangGraph helps build stateful AI agents."
#     }


# builder = StateGraph(State)

# builder.add_node("research", research_node)
# builder.add_node("analysis", analysis_node)
# builder.add_node("answer", answer_node)

# builder.add_edge(START, "research")
# builder.add_edge("research", "analysis")
# builder.add_edge("analysis", "answer")
# builder.add_edge("answer", END)

# graph = builder.compile()


# for chunk in graph.stream(
#     {"question": "What is LangGraph?"},
#     stream_mode="updates"

# ):
#     print(chunk, flush=True)
