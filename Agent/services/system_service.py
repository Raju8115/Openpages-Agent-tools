import logging
from typing import Dict, Any, List
from services.openpages_client import OpenPagesClient

logger = logging.getLogger(__name__)

class SystemService:
    """Service for exploring system types and folder structure"""
    
    def __init__(self):
        self.client = OpenPagesClient()
    
    def get_system_types(self) -> Dict[str, Any]:
        """
        Get all object types in the system
        
        Returns:
            Dictionary containing simplified list of object types
        """
        try:
            # Fetch object types
            types_data = self.client.get_object_types()
            
            # Extract and simplify type information
            types_list = []
            
            if isinstance(types_data, dict):
                # Handle different response structures
                types_array = types_data.get("types", types_data.get("data", []))
            elif isinstance(types_data, list):
                types_array = types_data
            else:
                types_array = []
            
            for type_info in types_array:
                if isinstance(type_info, dict):
                    types_list.append({
                        "id": type_info.get("id", ""),
                        "name": type_info.get("name", ""),
                        "display_name": type_info.get("displayName", type_info.get("name", "")),
                        "description": type_info.get("description", "")
                    })
                elif isinstance(type_info, str):
                    types_list.append({
                        "id": type_info,
                        "name": type_info,
                        "display_name": type_info,
                        "description": ""
                    })
            
            return {
                "total_types": len(types_list),
                "types": types_list,
                "summary": f"Found {len(types_list)} object types in the system"
            }
            
        except Exception as e:
            logger.error(f"Error getting system types: {str(e)}")
            raise
    
    def get_folder_structure(self) -> Dict[str, Any]:
        """
        Get folder structure hierarchy
        
        Returns:
            Dictionary containing folder hierarchy summary
        """
        try:
            # Fetch folder structure
            folder_data = self.client.get_folder_structure()
            
            # Parse and summarize folder structure
            folders = self._parse_folders(folder_data)
            
            return {
                "total_folders": len(folders),
                "folders": folders,
                "summary": f"Found {len(folders)} folders in the system hierarchy"
            }
            
        except Exception as e:
            logger.error(f"Error getting folder structure: {str(e)}")
            raise
    
    def _parse_folders(self, folder_data: Any) -> List[Dict[str, Any]]:
        """Parse folder data into a simplified structure"""
        folders = []
        
        if isinstance(folder_data, dict):
            # Handle different response structures
            folder_array = folder_data.get("folders", folder_data.get("data", []))
        elif isinstance(folder_data, list):
            folder_array = folder_data
        else:
            return folders
        
        for folder in folder_array:
            if isinstance(folder, dict):
                folder_info = {
                    "id": folder.get("id", ""),
                    "name": folder.get("name", ""),
                    "path": folder.get("path", ""),
                    "parent_id": folder.get("parentId", ""),
                    "type": folder.get("type", "")
                }
                
                # Add child folders if present
                children = folder.get("children", [])
                if children:
                    folder_info["children_count"] = len(children)
                    folder_info["children"] = self._parse_folders(children)
                
                folders.append(folder_info)
        
        return folders

# Made with Bob
