from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import logging

from services.workflow_service import WorkflowService
from services.field_service import FieldService
from services.system_service import SystemService

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="OpenPages AI Agent API",
    description="Production-ready FastAPI service for IBM OpenPages integration with Watsonx Orchestrate",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
workflow_service = WorkflowService()
field_service = FieldService()
system_service = SystemService()

# Request/Response Models
class WorkflowAnalysisRequest(BaseModel):
    workflow_id: str

class FieldInsightRequest(BaseModel):
    field_name: str
    profile: Optional[str] = "OpenPages ORM Master"
    object_type: Optional[str] = "ScenarioAnalysis"

class AgentRequest(BaseModel):
    query: str

# Health check endpoint
@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "OpenPages AI Agent API",
        "version": "1.0.0"
    }

@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "services": {
            "workflow": "operational",
            "field": "operational",
            "system": "operational"
        }
    }

# Workflow Analysis Tool
@app.post("/analyze-workflow")
async def analyze_workflow(request: WorkflowAnalysisRequest):
    """
    Analyze a workflow instance and provide insights
    
    Args:
        request: WorkflowAnalysisRequest containing workflow_id
        
    Returns:
        Workflow analysis with summary, risks, and recommendations
    """
    try:
        logger.info(f"Analyzing workflow: {request.workflow_id}")
        result = workflow_service.analyze_workflow(request.workflow_id)
        return result
    except Exception as e:
        logger.error(f"Error analyzing workflow: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# System Types Tool
@app.get("/system-types")
async def system_types():
    """
    Get all object types in the system
    
    Returns:
        List of object types with metadata
    """
    try:
        logger.info("Fetching system types")
        result = system_service.get_system_types()
        return result
    except Exception as e:
        logger.error(f"Error getting system types: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Folder Structure Tool
@app.get("/folder-structure")
async def folder_structure():
    """
    Get folder structure hierarchy
    
    Returns:
        Folder hierarchy with metadata
    """
    try:
        logger.info("Fetching folder structure")
        result = system_service.get_folder_structure()
        return result
    except Exception as e:
        logger.error(f"Error getting folder structure: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

# Made with Bob
