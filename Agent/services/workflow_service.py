import logging
from typing import Dict, Any
from services.openpages_client import OpenPagesClient

logger = logging.getLogger(__name__)

class WorkflowService:
    """Service for retrieving workflow definitions"""
    
    def __init__(self):
        self.client = OpenPagesClient()
    
    def analyze_workflow(self, workflow_id: str) -> Dict[str, Any]:
        """
        Retrieve workflow definition information
        
        Args:
            workflow_id: The workflow definition ID
            
        Returns:
            Dictionary containing workflow definition data from OpenPages
        """
        try:
            # Fetch workflow definition from OpenPages and return as-is
            workflow_data = self.client.get_workflow_definition(workflow_id)
            return workflow_data
            
        except Exception as e:
            logger.error(f"Error retrieving workflow {workflow_id}: {str(e)}")
            raise

# Made with Bob
