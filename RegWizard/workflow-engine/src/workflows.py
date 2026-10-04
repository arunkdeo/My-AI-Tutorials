from fastapi import FastAPI
from typing import TypedDict, Dict, Any, List
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver


# --- LangGraph State & Nodes ---
class RegState(TypedDict):
    step: str
    data: Dict[str, Any]
    errors: List[str]
    status: str

def validate_account(state: RegState):
    errors = []
    email = state["data"].get("emailId", "")
    if not email or "@" not in email:
        errors.append("Valid Email is required.")
    if not state["data"].get("password"):
        errors.append("Password is required.")
    
    return {"errors": errors, "step": "personal" if not errors else "account"}

def validate_personal(state: RegState):
    errors = []
    req_fields = ["prefix", "firstName", "lastName", "dob", "gender"]
    for field in req_fields:
        if not state["data"].get(field):
            errors.append(f"{field} is required.")
            
    return {"errors": errors, "step": "contact" if not errors else "personal"}

def validate_contact(state: RegState):
    errors = []
    req_fields = ["address1", "city", "state", "zip", "phone"]
    for field in req_fields:
        if not state["data"].get(field):
            errors.append(f"{field} is required.")
            
    return {"errors": errors, "step": "review" if not errors else "contact"}

def review_step(state: RegState):
    # Transition to pending approval
    return {"status": "pending_admin_approval"}

def admin_approval(state: RegState):
    # This node only runs when explicitly resumed by an admin
    return {"status": "completed"}

 # Routing based on requested step
def route_step(state: RegState):
    requested_step = state["step"]
    email = state["data"].get("emailId", "")
    print(f"Routing to step: {requested_step} for email: {email}")
    return requested_step
    
# --- Graph Builder ---
def build_route():
    builder = StateGraph(RegState)
    builder.add_node("account", validate_account)
    builder.add_node("personal", validate_personal)
    builder.add_node("contact", validate_contact)
    builder.add_node("review", review_step)
    builder.add_node("admin_approval", admin_approval)

    builder.add_conditional_edges(START, route_step)
    builder.add_edge("account", END)
    builder.add_edge("personal", END)
    builder.add_edge("contact", END)
    builder.add_edge("review", "admin_approval")
    builder.add_edge("admin_approval", END)

    memory = MemorySaver()
    # interrupt_before pauses the graph before entering admin_approval
    return builder.compile(checkpointer=memory, interrupt_before=["admin_approval"])
