import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    OPENPAGES_BASE_URL: str = os.getenv("OPENPAGES_BASE_URL", "http://useast.services.cloud.techzone.ibm.com:34089")
    OPENPAGES_USERNAME: str = os.getenv("OPENPAGES_USERNAME", "OpenPagesAdministrator")
    OPENPAGES_PASSWORD: str = os.getenv("OPENPAGES_PASSWORD", "")
    
    # API endpoints
    WORKFLOW_DEFINITION_API = "/openpages/app/api/workflow/get"
    FIELD_METADATA_API = "/opgrc/api/v2/configuration/profiles/fields"
    OBJECT_TYPES_API = "/grc/api/types"
    FOLDER_STRUCTURE_API = "/grc/api/folders"

settings = Settings()

# Made with Bob
