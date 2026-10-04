from fastapi import FastAPI
from typing import Dict, Any
from pydantic import BaseModel
from workflows import build_route

# Run this program using the command from src folder:  uvicorn main:app --reload

app = FastAPI()

graph = build_route()

# --- FastAPI Endpoints ---
class StepRequest(BaseModel):
    threadId: str
    step: str
    data: Dict[str, Any]

@app.post("/workflow/step")
async def process_step(request: StepRequest):
    print(f'Check if data with threadId :{request.threadId} already exist.')
    config = {"configurable": {"thread_id": request.threadId}}
    print(f'Check if data with threadId :{request.threadId} already exist.')
    
    # 1. Fetch existing data from memory (if any)
    existing_state = graph.get_state(config)
    if existing_state :
        print(f'No existing state with threadId: {request.threadId}')
            
        current_data = existing_state.values.get("data", {}) if existing_state.values else {}
        
        # 2. Merge new partial data into the existing data
        current_data.update(request.data)
        
        # 3. Invoke the graph with the merged data
        initial_state = {"step": request.step, "data": current_data, "errors": [], "status": "in_progress"}
        result = graph.invoke(initial_state, config=config)        
        
        return {
            "step": result.get("step"),
            "errors": result.get("errors", []),
            "status": result.get("status")
        }
    else:
        return None;

@app.post("/workflow/approve/{thread_id}")
async def approve_registration(thread_id: str):
    config = {"configurable": {"thread_id": thread_id}}
    # Resume the graph from the interrupted state
    result = graph.invoke(None, config=config)
    return {"status": "approved", "final_state": result}


@app.get("/")
async def root():
    return {"message": "Welcome to the User Registration Workflow API"}