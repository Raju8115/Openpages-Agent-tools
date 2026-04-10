import requests
import logging
from typing import Dict, Any, Optional
from config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OpenPagesClient:
    """Client for interacting with IBM OpenPages APIs"""
    
    def __init__(self):
        self.base_url = settings.OPENPAGES_BASE_URL
        self.session = requests.Session()
        self.session.verify = False
        
        # Set browser-like headers
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
            'Accept': 'application/json, text/html, */*',
            'Accept-Language': 'en-US,en;q=0.9'
        })
        
        logger.info(f"OpenPages client initialized with base URL: {self.base_url}")
        
        # Perform browser-based login
        self._login()
    
    def _login(self):
        """Perform browser-based login to establish session"""
        try:
            # Step 1: GET the login page to get any required tokens/cookies
            login_page_url = f"{self.base_url}/openpages/login"
            logger.info(f"Accessing login page: {login_page_url}")
            response = self.session.get(login_page_url, allow_redirects=True)
            logger.info(f"Login page status: {response.status_code}, URL: {response.url}")
            
            # Step 2: POST credentials to j_security_check
            login_url = f"{self.base_url}/openpages/j_security_check"
            login_data = {
                'j_username': settings.OPENPAGES_USERNAME,
                'j_password': settings.OPENPAGES_PASSWORD
            }
            
            logger.info(f"Posting credentials to: {login_url}")
            response = self.session.post(
                login_url,
                data=login_data,
                headers={'Content-Type': 'application/x-www-form-urlencoded'},
                allow_redirects=True
            )
            
            logger.info(f"Login response status: {response.status_code}")
            logger.info(f"Login final URL: {response.url}")
            logger.info(f"Session cookies: {list(self.session.cookies.keys())}")
            
            # Check if login was successful
            if 'OPJSESSIONID' in self.session.cookies:
                logger.info("Login successful - session established")
            else:
                logger.warning("Login may have failed - no OPJSESSIONID cookie")
                
        except Exception as e:
            logger.error(f"Login failed: {str(e)}")
            raise
        
        # Disable SSL warnings
        import urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    
    def _make_request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """Make HTTP request to OpenPages API"""
        url = f"{self.base_url}{endpoint}"
        
        try:
            logger.info(f"Making {method} request to {url}")
            if 'params' in kwargs:
                logger.info(f"Request params: {kwargs['params']}")
            
            # Allow redirects
            if 'allow_redirects' not in kwargs:
                kwargs['allow_redirects'] = True
            
            response = self.session.request(method, url, **kwargs)
            logger.info(f"Response status: {response.status_code}")
            logger.info(f"Response URL after redirects: {response.url}")
            logger.info(f"Response headers: {dict(response.headers)}")
            logger.info(f"Number of redirects: {len(response.history)}")
            
            # Log redirect history
            for i, hist_resp in enumerate(response.history):
                logger.info(f"Redirect {i+1}: {hist_resp.status_code} -> {hist_resp.url}")
            
            response.raise_for_status()
            
            # Check if we got an HTML redirect page instead of actual content
            # Handle nested redirects (may need to follow multiple meta-refresh redirects)
            import re
            max_redirects = 5
            redirect_count = 0
            
            while redirect_count < max_redirects:
                content_type = response.headers.get('content-type', '')
                if 'text/html' in content_type and 'meta http-equiv="refresh"' in response.text:
                    logger.warning(f"Received HTML redirect page (attempt {redirect_count + 1})")
                    
                    # Extract redirect URL from meta refresh
                    match = re.search(r'url=[\'"]([^\'"]+)[\'"]', response.text)
                    if not match:
                        logger.error("Could not extract redirect URL from meta refresh")
                        break
                    
                    redirect_url = match.group(1)
                    logger.info(f"Extracted redirect URL: {redirect_url}")
                    
                    # Replace internal hostname with gateway URL
                    if 'opgp82:10108' in redirect_url:
                        redirect_url = redirect_url.replace('http://opgp82:10108', self.base_url)
                        logger.info(f"Replaced internal hostname with gateway: {redirect_url}")
                    
                    # Make the redirect request
                    if redirect_url.startswith('/'):
                        redirect_url = f"{self.base_url}{redirect_url}"
                    
                    logger.info(f"Following manual redirect to: {redirect_url}")
                    response = self.session.get(redirect_url, allow_redirects=True)
                    logger.info(f"After redirect - Status: {response.status_code}, Content-Type: {response.headers.get('content-type')}")
                    
                    redirect_count += 1
                else:
                    # No more redirects, break the loop
                    break
            
            if redirect_count >= max_redirects:
                logger.error(f"Too many redirects ({max_redirects}), stopping")
            
            # Check if response has content
            if not response.content:
                logger.error("Empty response received")
                raise Exception("Empty response from OpenPages API")
            
            # Log raw response for debugging
            logger.info(f"Raw response (first 500 chars): {response.text[:500]}")
            
            # Try to parse JSON
            try:
                return response.json()
            except ValueError as json_err:
                logger.error(f"Failed to parse JSON response: {json_err}")
                logger.error(f"Response content type: {response.headers.get('content-type')}")
                logger.error(f"Response text: {response.text[:1000]}")
                raise Exception(f"Invalid JSON response from OpenPages API: {json_err}")
                
        except requests.exceptions.RequestException as e:
            logger.error(f"API request failed: {str(e)}")
            if hasattr(e, 'response') and e.response is not None:
                logger.error(f"Response status: {e.response.status_code}")
                logger.error(f"Response text: {e.response.text[:1000]}")
            raise Exception(f"OpenPages API error: {str(e)}")
    
    def get_workflow_definition(self, workflow_id: str, use_draft: bool = True) -> Dict[str, Any]:
        """Get workflow definition details
        
        Args:
            workflow_id: The workflow definition ID
            use_draft: Whether to use draft version (default: True)
            
        Returns:
            Dictionary containing workflow definition data
        """
        endpoint = f"{settings.WORKFLOW_DEFINITION_API}/{workflow_id}"
        params = {"useDraft": str(use_draft).lower()}
        return self._make_request("GET", endpoint, params=params)
    
    def get_field_metadata(self, profile: str = "OpenPages ORM Master", 
                          object_type: str = "ScenarioAnalysis") -> Dict[str, Any]:
        """Get field metadata for a specific profile and type"""
        endpoint = settings.FIELD_METADATA_API
        params = {
            "profile": profile,
            "type": object_type
        }
        return self._make_request("GET", endpoint, params=params)
    
    def get_object_types(self) -> Dict[str, Any]:
        """Get all object types in the system"""
        endpoint = settings.OBJECT_TYPES_API
        return self._make_request("GET", endpoint)
    
    def get_folder_structure(self) -> Dict[str, Any]:
        """Get folder structure"""
        endpoint = settings.FOLDER_STRUCTURE_API
        return self._make_request("GET", endpoint)

# Made with Bob
