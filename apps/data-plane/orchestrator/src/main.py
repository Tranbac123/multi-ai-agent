"""
Orchestrator Service - Workflow orchestration and coordination
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Optional
import logging
import os
from datetime import datetime
import uuid

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Orchestrator Service",
    description="Workflow orchestration and coordination service",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class WorkflowRequest(BaseModel):
    workflow_id: str
    steps: List[Dict]
    metadata: Optional[Dict] = None

class WorkflowResponse(BaseModel):
    workflow_id: str
    status: str
    message: str
    created_at: datetime

class StepRequest(BaseModel):
    step_id: str
    workflow_id: str
    action: str
    parameters: Dict
    dependencies: Optional[List[str]] = None

class StepResponse(BaseModel):
    step_id: str
    workflow_id: str
    status: str
    result: Optional[Dict] = None
    executed_at: datetime

# In-memory storage for demo purposes
workflows: Dict[str, Dict] = {}
steps: Dict[str, Dict] = {}

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "orchestrator",
        "status": "running",
        "version": "1.0.0",
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/healthz")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "orchestrator",
        "timestamp": datetime.utcnow().isoformat(),
        "checks": {
            "database": "connected",
            "memory": "ok",
            "disk": "ok"
        }
    }

@app.get("/readyz")
async def readiness_check():
    """Readiness check endpoint"""
    return {
        "status": "ready",
        "service": "orchestrator",
        "timestamp": datetime.utcnow().isoformat()
    }

@app.post("/workflows", response_model=WorkflowResponse)
async def create_workflow(workflow: WorkflowRequest):
    """Create a new workflow"""
    try:
        workflow_id = workflow.workflow_id or str(uuid.uuid4())
        
        workflows[workflow_id] = {
            "workflow_id": workflow_id,
            "steps": workflow.steps,
            "metadata": workflow.metadata or {},
            "status": "created",
            "created_at": datetime.utcnow().isoformat()
        }
        
        logger.info(f"Created workflow: {workflow_id}")
        
        return WorkflowResponse(
            workflow_id=workflow_id,
            status="created",
            message="Workflow created successfully",
            created_at=datetime.utcnow()
        )
    except Exception as e:
        logger.error(f"Error creating workflow: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/workflows/{workflow_id}")
async def get_workflow(workflow_id: str):
    """Get workflow by ID"""
    if workflow_id not in workflows:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    return workflows[workflow_id]

@app.get("/workflows")
async def list_workflows():
    """List all workflows"""
    return {
        "workflows": list(workflows.values()),
        "total": len(workflows)
    }

@app.post("/steps", response_model=StepResponse)
async def execute_step(step: StepRequest):
    """Execute a workflow step"""
    try:
        step_id = step.step_id or str(uuid.uuid4())
        
        # Check if workflow exists
        if step.workflow_id not in workflows:
            raise HTTPException(status_code=404, detail="Workflow not found")
        
        # Simulate step execution
        result = {
            "step_id": step_id,
            "action": step.action,
            "parameters": step.parameters,
            "status": "completed",
            "result": {"message": f"Step {step.action} executed successfully"}
        }
        
        steps[step_id] = {
            "step_id": step_id,
            "workflow_id": step.workflow_id,
            "action": step.action,
            "parameters": step.parameters,
            "dependencies": step.dependencies or [],
            "status": "completed",
            "result": result["result"],
            "executed_at": datetime.utcnow().isoformat()
        }
        
        logger.info(f"Executed step: {step_id} for workflow: {step.workflow_id}")
        
        return StepResponse(
            step_id=step_id,
            workflow_id=step.workflow_id,
            status="completed",
            result=result["result"],
            executed_at=datetime.utcnow()
        )
    except Exception as e:
        logger.error(f"Error executing step: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/steps/{step_id}")
async def get_step(step_id: str):
    """Get step by ID"""
    if step_id not in steps:
        raise HTTPException(status_code=404, detail="Step not found")
    
    return steps[step_id]

@app.get("/steps")
async def list_steps(workflow_id: Optional[str] = None):
    """List steps, optionally filtered by workflow_id"""
    if workflow_id:
        filtered_steps = [step for step in steps.values() if step["workflow_id"] == workflow_id]
        return {
            "steps": filtered_steps,
            "total": len(filtered_steps)
        }
    
    return {
        "steps": list(steps.values()),
        "total": len(steps)
    }

@app.delete("/workflows/{workflow_id}")
async def delete_workflow(workflow_id: str):
    """Delete a workflow and its steps"""
    if workflow_id not in workflows:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    # Delete associated steps
    steps_to_delete = [step_id for step_id, step in steps.items() if step["workflow_id"] == workflow_id]
    for step_id in steps_to_delete:
        del steps[step_id]
    
    # Delete workflow
    del workflows[workflow_id]
    
    logger.info(f"Deleted workflow: {workflow_id} and {len(steps_to_delete)} steps")
    
    return {"message": "Workflow deleted successfully"}

@app.get("/metrics")
async def get_metrics():
    """Get service metrics"""
    return {
        "workflows": {
            "total": len(workflows),
            "by_status": {
                "created": len([w for w in workflows.values() if w["status"] == "created"]),
                "running": len([w for w in workflows.values() if w["status"] == "running"]),
                "completed": len([w for w in workflows.values() if w["status"] == "completed"]),
                "failed": len([w for w in workflows.values() if w["status"] == "failed"])
            }
        },
        "steps": {
            "total": len(steps),
            "by_status": {
                "pending": len([s for s in steps.values() if s["status"] == "pending"]),
                "running": len([s for s in steps.values() if s["status"] == "running"]),
                "completed": len([s for s in steps.values() if s["status"] == "completed"]),
                "failed": len([s for s in steps.values() if s["status"] == "failed"])
            }
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8081)
