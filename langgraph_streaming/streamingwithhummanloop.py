
# from typing import TypedDict, Literal

# from dotenv import load_dotenv
# from langchain_openai import ChatOpenAI

# from langgraph.graph import StateGraph, START, END
# from langgraph.types import interrupt, Command
# from langgraph.checkpoint.memory import InMemorySaver
# from langgraph.config import get_stream_writer

# load_dotenv()
# # 1. Initialize LLM

# llm = ChatOpenAI(
#     model="gpt-4o-mini",
#     temperature=0.3,
#     streaming=True
# )


# # 2. Define graph state

# class EmailState(TypedDict):
#     request: str
#     email: str
#     status: str


# # 3. Generate email using LLM

# def generate_email(state: EmailState):

#     writer = get_stream_writer()

#     writer({
#         "status": "Generating email..."
#     })

#     response = llm.invoke(
#         f"Write a professional email for this request: "
#         f"{state['request']}"
#     )

#     return {
#         "email": response.text,
#         "status": "pending"
#     }


# # 4. Human approval node

# def human_review(state: EmailState) -> Command[
#     Literal["send_email", "cancel_email"]
# ]:

#     decision = interrupt({
#         "question": "Do you approve this email?",
#         "email": state["email"]
#     })

#     if decision is True:

#         return Command(
#             update={"status": "approved"},
#             goto="send_email"
#         )

#     return Command(
#         update={"status": "rejected"},
#         goto="cancel_email"
#     )


# # 5. Send email node (simulation)

# def send_email(state: EmailState):

#     writer = get_stream_writer()

#     writer({
#         "status": "Email sending simulated successfully!"
#     })

#     return {
#         "status": "simulated_sent"
#     }


# # 6. Cancel email node

# def cancel_email(state: EmailState):

#     writer = get_stream_writer()

#     writer({
#         "status": "Email cancelled by human!"
#     })

#     return {
#         "status": "cancelled"
#     }


# # 7. Build graph

# builder = StateGraph(EmailState)

# builder.add_node("generate_email", generate_email)
# builder.add_node("human_review", human_review)
# builder.add_node("send_email", send_email)
# builder.add_node("cancel_email", cancel_email)

# builder.add_edge(START, "generate_email")

# builder.add_edge("generate_email", "human_review")

# builder.add_edge("send_email", END)
# builder.add_edge("cancel_email", END)


# # 8. Compile with checkpointer

# checkpointer = InMemorySaver()

# graph = builder.compile(
#     checkpointer=checkpointer
# )


# # 9. Thread configuration

# config = {
#     "configurable": {
#         "thread_id": "email-101"
#     }
# }


# # 10. Initial graph input

# stream_input = {
#     "request": input("Enter your email request: "),
#     "email": "",
#     "status": "starting"
# }


# # 11. Streaming + Human-in-the-loop

# while True:

#     pending_interrupts = ()

#     for chunk in graph.stream(
#         stream_input,
#         config=config,
#         stream_mode=[
#             "messages",
#             "values",
#             "updates",
#             "custom"
#         ],
#         version="v2"
#     ):

#         # LLM token streaming

#         if chunk["type"] == "messages":

#             message, metadata = chunk["data"]

#             if metadata.get("langgraph_node") == "generate_email":

#                 if message.text:
#                     print(
#                         message.text,
#                         end="",
#                         flush=True
#                     )


#         # Detect human interruption

#         elif chunk["type"] == "values":

#             if chunk.get("interrupts"):

#                 pending_interrupts = chunk["interrupts"]


#         # Stream state updates

#         elif chunk["type"] == "updates":

#             for node_name, update in chunk["data"].items():

#                 if node_name != "__interrupt__":
#                     print(f"\n[UPDATE] {node_name}: {update}")


#         # Stream custom progress

#         elif chunk["type"] == "custom":

#             print(
#                 f"\n[STATUS] {chunk['data']['status']}"
#             )


#     # If no interrupt, graph execution completed

#     if not pending_interrupts:
#         break


#     # 12. Display human approval request

#     payload = pending_interrupts[0].value

#     print("\n\n===== HUMAN APPROVAL REQUIRED =====")

#     print(payload["question"])

#     print("\nEmail to review:\n")

#     print(payload["email"])


#     # 13. Collect and validate human input

#     while True:

#         answer = input(
#             "\nApprove email? (yes/no): "
#         ).strip().lower()

#         if answer in ["yes", "no"]:
#             break

#         print("Please enter yes or no.")


#     decision = answer == "yes"


#     # 14. Resume graph execution

#     stream_input = Command(
#         resume=decision
#     )

#     print("\nResuming graph...\n")


# # 15. Retrieve final state

# final_state = graph.get_state(config)

# print("\n===== FINAL STATE =====")

# print("Status:", final_state.values["status"])

from typing import TypedDict, Literal

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage

from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt, Command
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.config import get_stream_writer


# Load API key

load_dotenv()


# Initialize LLM

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.3,
    max_retries=2
)


# ============================
# GRAPH STATE
# ============================

class State(TypedDict):

    name: str
    recipient: str
    role: str
    skills: str
    requirements: str
    email: str
    feedback: str
    status: str
    report: str


# ============================
# NODE 1: COLLECT INFORMATION
# ============================

def collect_information(state: State):

    writer = get_stream_writer()

    writer({
        "status": "Node 1: Collecting information..."
    })

    return {
        "status": "information_collected"
    }


# ============================
# NODE 2: GENERATE EMAIL
# ============================

def generate_email(state: State):

    writer = get_stream_writer()

    writer({
        "status": "Node 2: Generating email using LLM..."
    })

    system_prompt = """
You are a professional email writing assistant.

Write clear and concise professional job application emails.
Do not invent qualifications or experience.
Include an appropriate subject line.
Return only the requested email.
"""

    human_prompt = f"""
Candidate name: {state['name']}

Recipient: {state['recipient']}

Target role: {state['role']}

Candidate skills: {state['skills']}

Requirements: {state['requirements']}

Previous email draft:
{state['email'] or 'No previous draft'}

Human feedback:
{state['feedback'] or 'No feedback'}

Generate a professional email using the provided information.

If human feedback is available, revise the previous
email according to that feedback.
"""

    messages = [

        SystemMessage(content=system_prompt),

        HumanMessage(content=human_prompt)

    ]

    response = llm.invoke(messages)

    return {

        "email": response.text,

        "status": "email_generated",

        "feedback": ""

    }


# ============================
# NODE 3: REVIEW EMAIL
# ============================

def review_email(state: State):

    writer = get_stream_writer()

    writer({
        "status": "Node 3: Reviewing email..."
    })

    return {
        "status": "review_completed"
    }


# ============================
# NODE 4: HUMAN APPROVAL
# ============================

def human_approval(state: State) -> Command[
    Literal[
        "generate_email",
        "send_email",
        "cancel_email"
    ]
]:

    print("\nNode 4: Human approval started")

    decision = interrupt({

        "question": "Review the generated email",

        "email": state["email"],

        "options": [
            "approve",
            "reject",
            "edit"
        ]

    })

    print("Human decision:", decision)

    if decision["action"] == "approve":

        return Command(
            update={"status": "approved"},
            goto="send_email"
        )

    elif decision["action"] == "edit":

        return Command(

            update={
                "feedback": decision["feedback"],
                "status": "revision_requested"
            },

            goto="generate_email"
        )

    else:

        return Command(
            update={"status": "rejected"},
            goto="cancel_email"
        )


# ============================
# NODE 5: SEND EMAIL
# ============================

def send_email(state: State):

    writer = get_stream_writer()

    writer({
        "status": "Node 5: Simulating email delivery"
    })

    print("\nRecipient:", state["recipient"])
    print("\nEmail:", state["email"])

    return {
        "status": "send_simulated"
    }


# ============================
# NODE 6: CANCEL EMAIL
# ============================

def cancel_email(state: State):

    writer = get_stream_writer()

    writer({
        "status": "Node 6: Email cancelled"
    })

    return {
        "status": "cancelled"
    }


# ============================
# NODE 7: GENERATE REPORT
# ============================

def generate_report(state: State):

    writer = get_stream_writer()

    writer({
        "status": "Node 7: Generating report"
    })

    report = f"""
Recipient: {state['recipient']}
Role: {state['role']}
Final Status: {state['status']}
"""

    return {
        "report": report
    }


# ============================
# BUILD GRAPH
# ============================

builder = StateGraph(State)

builder.add_node("collect_information", collect_information)
builder.add_node("generate_email", generate_email)
builder.add_node("review_email", review_email)
builder.add_node("human_approval", human_approval)
builder.add_node("send_email", send_email)
builder.add_node("cancel_email", cancel_email)
builder.add_node("generate_report", generate_report)


# ============================
# DEFINE EDGES
# ============================

builder.add_edge(START, "collect_information")

builder.add_edge(
    "collect_information",
    "generate_email"
)

builder.add_edge(
    "generate_email",
    "review_email"
)

builder.add_edge(
    "review_email",
    "human_approval"
)

builder.add_edge(
    "send_email",
    "generate_report"
)

builder.add_edge(
    "cancel_email",
    "generate_report"
)

builder.add_edge("generate_report", END)


# ============================
# COMPILE GRAPH
# ============================

graph = builder.compile(
    checkpointer=InMemorySaver()
)

config = {
    "configurable": {
        "thread_id": "email-1"
    }
}


# ============================
# INITIAL STATE
# ============================

stream_input = {

    "name": "Abhishek Maurya",

    "recipient": "hr@example.com",

    "role": "Backend Engineer Intern",

    "skills": "Python, Node.js, React, LangGraph, RAG",

    "requirements": "Write a professional internship application",

    "email": "",

    "feedback": "",

    "status": "pending",

    "report": ""

}


# ============================
# STREAMING WITH HITL
# ============================

while True:

    interrupts = ()

    for chunk in graph.stream(

        stream_input,

        config=config,

        stream_mode=[
            "messages",
            "values",
            "custom"
        ],

        version="v2"

    ):

        # Stream LLM-generated text

        if chunk["type"] == "messages":

            message, metadata = chunk["data"]

            if metadata.get("langgraph_node") == "generate_email":

                if message.text:

                    print(
                        message.text,
                        end="",
                        flush=True
                    )


        # Custom progress updates

        elif chunk["type"] == "custom":

            print("\n", chunk["data"]["status"])


        # Detect interrupts

        elif chunk["type"] == "values":

            if chunk["interrupts"]:

                interrupts = chunk["interrupts"]


    # Exit if no pending interrupt

    if not interrupts:

        break


    payload = interrupts[0].value

    print("\n\nHuman approval required")

    print(payload["question"])

    print("Email:", payload["email"])

    print("Options:", payload["options"])


    while True:

        action = input(
            "Enter approve/reject/edit: "
        ).strip().lower()

        if action in ["approve", "reject", "edit"]:

            break

        print("Invalid option. Try again.")


    response = {
        "action": action
    }


    if action == "edit":

        feedback = input(
            "What changes do you want? "
        )

        response["feedback"] = feedback


    stream_input = Command(
        resume=response
    )


# ============================
# FINAL OUTPUT
# ============================

final_state = graph.get_state(config)

print("\nWorkflow completed")

print(final_state.values["report"])
