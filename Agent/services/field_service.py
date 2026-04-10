import logging
from typing import Dict, Any, Optional
from services.openpages_client import OpenPagesClient

logger = logging.getLogger(__name__)

class FieldService:
    """Service for analyzing field metadata"""
    
    def __init__(self):
        self.client = OpenPagesClient()
    
    def get_field_insight(self, field_name: str, profile: str = "OpenPages ORM Master",
                         object_type: str = "ScenarioAnalysis") -> Dict[str, Any]:
        """
        Get insights about a specific field
        
        Args:
            field_name: Name of the field to analyze
            profile: Profile name (default: OpenPages ORM Master)
            object_type: Object type (default: ScenarioAnalysis)
            
        Returns:
            Dictionary containing field insights and recommendations
        """
        try:
            # Fetch field metadata
            metadata = self.client.get_field_metadata(profile=profile, object_type=object_type)
            
            # Find the specific field
            field_info = self._find_field(metadata, field_name)
            
            if not field_info:
                return {
                    "field": field_name,
                    "found": False,
                    "message": f"Field '{field_name}' not found in {object_type}",
                    "suggestion": "Check field name spelling or try a different object type"
                }
            
            # Extract field details
            field_label = field_info.get("label", field_name)
            data_type = field_info.get("dataType", "Unknown")
            is_required = field_info.get("required", False)
            is_readonly = field_info.get("readOnly", False)
            max_length = field_info.get("maxLength")
            description = field_info.get("description", "")
            
            # Generate insight
            insight = self._generate_insight(
                field_name=field_name,
                field_label=field_label,
                data_type=data_type,
                is_required=is_required,
                is_readonly=is_readonly,
                object_type=object_type
            )
            
            # Generate recommendation
            recommendation = self._generate_recommendation(
                data_type=data_type,
                is_required=is_required,
                is_readonly=is_readonly,
                max_length=max_length
            )
            
            return {
                "field": field_name,
                "found": True,
                "object_type": object_type,
                "label": field_label,
                "data_type": data_type,
                "required": is_required,
                "read_only": is_readonly,
                "max_length": max_length,
                "description": description,
                "insight": insight,
                "recommendation": recommendation
            }
            
        except Exception as e:
            logger.error(f"Error getting field insight for {field_name}: {str(e)}")
            raise
    
    def _find_field(self, metadata: Dict[str, Any], field_name: str) -> Optional[Dict[str, Any]]:
        """Find a specific field in the metadata response"""
        fields = metadata.get("fields", [])
        
        # Try exact match first
        for field in fields:
            if field.get("name") == field_name:
                return field
        
        # Try case-insensitive match
        field_name_lower = field_name.lower()
        for field in fields:
            if field.get("name", "").lower() == field_name_lower:
                return field
        
        return None
    
    def _generate_insight(self, field_name: str, field_label: str, data_type: str,
                         is_required: bool, is_readonly: bool, object_type: str) -> str:
        """Generate human-readable insight about the field"""
        required_text = "required" if is_required else "optional"
        readonly_text = "read-only" if is_readonly else "editable"
        
        insight = (
            f"The field '{field_label}' (internal name: {field_name}) is a {required_text}, "
            f"{readonly_text} field of type '{data_type}' in the {object_type} object. "
        )
        
        # Add context based on data type
        if data_type.lower() in ["string", "text"]:
            insight += "It accepts text input. "
        elif data_type.lower() in ["integer", "number", "decimal"]:
            insight += "It accepts numeric values. "
        elif data_type.lower() in ["date", "datetime"]:
            insight += "It stores date/time information. "
        elif data_type.lower() == "boolean":
            insight += "It stores true/false values. "
        
        return insight
    
    def _generate_recommendation(self, data_type: str, is_required: bool,
                                is_readonly: bool, max_length: Optional[int]) -> str:
        """Generate recommendations for using the field"""
        recommendations = []
        
        if is_required:
            recommendations.append("This field must be populated before saving")
        
        if is_readonly:
            recommendations.append("This field cannot be modified directly by users")
        
        if max_length:
            recommendations.append(f"Ensure input does not exceed {max_length} characters")
        
        if data_type.lower() in ["integer", "number", "decimal"]:
            recommendations.append("Validate that only numeric values are entered")
        
        if data_type.lower() in ["date", "datetime"]:
            recommendations.append("Use proper date format when populating this field")
        
        if not recommendations:
            recommendations.append("No special constraints on this field")
        
        return " | ".join(recommendations)

# Made with Bob
