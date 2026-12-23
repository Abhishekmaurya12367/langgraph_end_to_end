
from typing import TypedDict, Literal

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt, Command
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.config import get_stream_writer

load_dotenv()


# 1. Initialize LLM

llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.3,
    streaming=True
)


# 2. Define graph state

class EmailState(TypedDict):
    request: str
    email: str
    status: str


# 3. Generate email using LLM

def generate_email(state: EmailState):

    writer = get_stream_writer()

    writer({
        "status": "Generating email..."
    })

    response = llm.invoke(
        f"Write a professional email for this request: "
        f"{state['request']}"
    )

    return {
        "email": response.text,
        "status": "pending"
    }


# 4. Human approval node

def human_review(state: EmailState) -> Command[
    Literal["send_email", "cancel_email"]
]:

    decision = interrupt({
        "question": "Do you approve this email?",
        "email": state["email"]
    })

    if decision is True:

        return Command(
            update={"status": "approved"},
            goto="send_email"
        )

    return Command(
        update={"status": "rejected"},
        goto="cancel_email"
    )


# 5. Send email node (simulation)

def send_email(state: EmailState):

    writer = get_stream_writer()

    writer({
        "status": "Email sending simulated successfully!"
    })

    return {
        "status": "simulated_sent"
    }


# 6. Cancel email node

def cancel_email(state: EmailState):

    writer = get_stream_writer()

    writer({
        "status": "Email cancelled by human!"
    })

    return {
        "status": "cancelled"
    }


# 7. Build graph

builder = StateGraph(EmailState)

builder.add_node("generate_email", generate_email)
builder.add_node("human_review", human_review)
builder.add_node("send_email", send_email)
builder.add_node("cancel_email", cancel_email)

builder.add_edge(START, "generate_email")

builder.add_edge("generate_email", "human_review")

builder.add_edge("send_email", END)
builder.add_edge("cancel_email", END)


# 8. Compile with checkpointer

checkpointer = InMemorySaver()

graph = builder.compile(
    checkpointer=checkpointer
)


# 9. Thread configuration

config = {
    "configurable": {
        "thread_id": "email-101"
    }
}


# 10. Initial graph input

stream_input = {
    "request": input("Enter your email request: "),
    "email": "",
    "status": "starting"
}


# 11. Streaming + Human-in-the-loop

while True:

    pending_interrupts = ()

    for chunk in graph.stream(
        stream_input,
        config=config,
        stream_mode=[
            "messages",
            "values",
            "updates",
            "custom"
        ],
        version="v2"
    ):

        # LLM token streaming

        if chunk["type"] == "messages":

            message, metadata = chunk["data"]

            if metadata.get("langgraph_node") == "generate_email":

                if message.text:
                    print(
                        message.text,
                        end="",
                        flush=True
                    )


        # Detect human interruption

        elif chunk["type"] == "values":

            if chunk.get("interrupts"):

                pending_interrupts = chunk["interrupts"]


        # Stream state updates

        elif chunk["type"] == "updates":

            for node_name, update in chunk["data"].items():

                if node_name != "__interrupt__":
                    print(f"\n[UPDATE] {node_name}: {update}")


        # Stream custom progress

        elif chunk["type"] == "custom":

            print(
                f"\n[STATUS] {chunk['data']['status']}"
            )


    # If no interrupt, graph execution completed

    if not pending_interrupts:
        break


    # 12. Display human approval request

    payload = pending_interrupts[0].value

    print("\n\n===== HUMAN APPROVAL REQUIRED =====")

    print(payload["question"])

    print("\nEmail to review:\n")

    print(payload["email"])


    # 13. Collect and validate human input

    while True:

        answer = input(
            "\nApprove email? (yes/no): "
        ).strip().lower()

        if answer in ["yes", "no"]:
            break

        print("Please enter yes or no.")


    decision = answer == "yes"


    # 14. Resume graph execution

    stream_input = Command(
        resume=decision
    )

    print("\nResuming graph...\n")


# 15. Retrieve final state

final_state = graph.get_state(config)

print("\n===== FINAL STATE =====")

print("Status:", final_state.values["status"])
