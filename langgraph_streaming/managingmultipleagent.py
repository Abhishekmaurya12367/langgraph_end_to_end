# multiple managing agent that how to manage the multiple intrupt
from typing import TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt, Command


# 1. Define State
class State(TypedDict, total=False):
    report: str
    email: str
    report_approved: bool
    email_approved: bool
    status: str


# 2. Generate Content
def generate_content(state: State):

    print("Generating report and email...")

    return {
        "report": "Company revenue increased by 20%.",
        "email": "Dear Manager, please review the report."
    }


# 3. Report Approval Node
def report_approval(state: State):

    approved = interrupt({
        "type": "report",
        "content": state["report"],
        "question": "Do you approve the report?"
    })

    return {
        "report_approved": approved
    }


# 4. Email Approval Node
def email_approval(state: State):

    approved = interrupt({
        "type": "email",
        "content":  ],
        "question": "Do you approve the email?"
    })

    return {
        "email_approved": approved
    }


# 5. Final Decision Node
def final_decision(state: State):

    if state["report_approved"] and state["email_approved"]:

        return {
            "status": "Approved and ready to send"
        }

    return {
        "status": "Approval rejected"
    }


# 6. Create Graph
builder = StateGraph(State)


# 7. Add Nodes
builder.add_node("generate_content", generate_content)
builder.add_node("report_approval", report_approval)
builder.add_node("email_approval", email_approval)
builder.add_node("final_decision", final_decision)


# 8. Add Edges
builder.add_edge(START, "generate_content")

builder.add_edge("generate_content", "report_approval")
builder.add_edge("generate_content", "email_approval")

builder.add_edge(
    ["report_approval", "email_approval"],
    "final_decision"
)

builder.add_edge("final_decision", END)


# 9. Checkpointer
memory = InMemorySaver()

graph = builder.compile(checkpointer=memory)


# 10. Thread Configuration
config = {
    "configurable": {
        "thread_id": "101"
    }
}


# 11. Initial Execution
result = graph.invoke(
    {"status": "pending"},
    config=config,
    version="v2"
)


# 12. Handle Multiple Interrupts
while result.interrupts:

    resume_map = {}

    for i in result.interrupts:

        payload = i.value

        print("\nInterrupt ID:", i.id)
        print("Type:", payload["type"])
        print("Content:", payload["content"])
        print("Question:", payload["question"])

        response = input("Enter yes/no: ").strip().lower()

        while response not in ("yes", "no"):
            response = input("Enter yes or no: ").strip().lower()

        resume_map[i.id] = response == "yes"

    print("\nResume Map:", resume_map)

    result = graph.invoke(
        Command(resume=resume_map),
        config=config,
        version="v2"
    )


# 13. Final Result
print("\nFinal State:")
print(result.value)