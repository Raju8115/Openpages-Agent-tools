# OpenPages AI Agent API

Production-ready FastAPI service that integrates with IBM OpenPages APIs and exposes tools for Watsonx Orchestrate Agent.

## 🎯 Features

- **Workflow Intelligence**: Real-time workflow analysis with risk detection
- **Field Metadata Insights**: Detailed field information and recommendations
- **System Exploration**: Object types and folder structure discovery
- **Intelligent Agent**: Natural language query processing with intent detection

## 🔐 OpenPages Configuration

- **Base URL**: `https://9.60.218.151:10111`
- **Authentication**: Basic Auth
- **SSL Verification**: Disabled (for development)

## 📦 Installation

### Prerequisites

- Python 3.8+
- pip

### Setup

1. Clone the repository:
```bash
cd /path/to/project
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment variables:
```bash
cp .env.example .env
```

4. Edit `.env` file with your credentials:
```env
OPENPAGES_BASE_URL=https://9.60.218.151:10111
OPENPAGES_USERNAME=OpenPagesAdministrator
OPENPAGES_PASSWORD=your_password_here
```

## 🧪 Testing Connection First

Before running the service, test your OpenPages connection:

```bash
python test_connection.py
```

This will test various endpoints and help diagnose authentication issues. See [`TROUBLESHOOTING.md`](TROUBLESHOOTING.md) for detailed solutions.

## 🚀 Running the Service

### Development Mode

```bash
python main.py
```

Or using uvicorn directly:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Production Mode

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

The API will be available at: `http://localhost:8000`

API Documentation (Swagger UI): `http://localhost:8000/docs`

## 📚 API Endpoints

### Health Check

```bash
# Basic health check
curl http://localhost:8000/

# Detailed health check
curl http://localhost:8000/health
```

### 1. Workflow Analysis Tool

Analyze a workflow definition and explain how it works, including all stages and transitions.

**Endpoint**: `POST /analyze-workflow`

**Request**:
```bash
curl -X POST http://localhost:8000/analyze-workflow \
  -H "Content-Type: application/json" \
  -d '{
    "workflow_id": "1"
  }'
```

**Response**:
```json
{
  "workflow_id": "1",
  "workflow_name": "Action Item Approval Workflow",
  "type": "create",
  "type_definition": "SOXTask",
  "state": "published",
  "is_enabled": true,
  "is_automated": false,
  "version": "1",
  "total_stages": 4,
  "explanation": "The 'Action Item Approval Workflow' is a manual create workflow designed for SOXTask objects. It consists of 2 main stage(s) with the following flow:\n\n  1. START: Start\n  2. STAGE: In Progress (via 'In Review')\n  3. STAGE: In Review (via 'Submit for Approval')\n  4. END: Workflow completes via 'Approve'\n",
  "workflow_flow": [
    "1. START: Start",
    "2. STAGE: In Progress (via 'In Review')",
    "3. STAGE: In Review (via 'Submit for Approval')",
    "4. END: Workflow completes via 'Approve'"
  ],
  "stages": [
    {
      "id": "2",
      "name": "Start",
      "label": "Start",
      "type": "start",
      "access_type": "strict",
      "transitions": [
        {
          "label": "In Review",
          "target": "Stage 2",
          "notify_assignees": true,
          "notify_subscribers": true
        }
      ],
      "transition_count": 1
    },
    {
      "id": "3",
      "name": "Stage 2",
      "label": "In Progress",
      "type": "node",
      "access_type": "open",
      "transitions": [
        {
          "label": "Submit for Approval",
          "target": "In Review",
          "notify_assignees": true,
          "notify_subscribers": true
        }
      ],
      "transition_count": 1
    }
  ],
  "all_transitions": [
    {
      "from": "Start",
      "action": "In Review",
      "to": "Stage 2"
    },
    {
      "from": "In Progress",
      "action": "Submit for Approval",
      "to": "In Review"
    },
    {
      "from": "In Review",
      "action": "Approve",
      "to": "End"
    },
    {
      "from": "In Review",
      "action": "Reject",
      "to": "Stage 2"
    }
  ],
  "recommendations": [
    "ℹ️ This is a manual workflow - users must explicitly trigger transitions",
    "📋 Workflow includes 1 approval/review stage(s)",
    "🔀 Workflow has 1 decision point(s) with multiple paths",
    "📧 Email notifications are configured for stage transitions"
  ]
}
```

### 2. Field Insight Tool

Get detailed information about a specific field.

**Endpoint**: `POST /field-insight`

**Request**:
```bash
curl -X POST http://localhost:8000/field-insight \
  -H "Content-Type: application/json" \
  -d '{
    "field_name": "Conclusions",
    "profile": "OpenPages ORM Master",
    "object_type": "ScenarioAnalysis"
  }'
```

**Response**:
```json
{
  "field": "Conclusions",
  "found": true,
  "object_type": "ScenarioAnalysis",
  "label": "Conclusions",
  "data_type": "String",
  "required": false,
  "read_only": false,
  "max_length": 4000,
  "description": "Analysis conclusions",
  "insight": "The field 'Conclusions' is an optional, editable field of type 'String'...",
  "recommendation": "Ensure input does not exceed 4000 characters"
}
```

### 3. System Types Tool

Get all object types in the system.

**Endpoint**: `GET /system-types`

**Request**:
```bash
curl http://localhost:8000/system-types
```

**Response**:
```json
{
  "total_types": 25,
  "types": [
    {
      "id": "ScenarioAnalysis",
      "name": "ScenarioAnalysis",
      "display_name": "Scenario Analysis",
      "description": "Risk scenario analysis object"
    }
  ],
  "summary": "Found 25 object types in the system"
}
```

### 4. Folder Structure Tool

Get folder hierarchy in the system.

**Endpoint**: `GET /folder-structure`

**Request**:
```bash
curl http://localhost:8000/folder-structure
```

**Response**:
```json
{
  "total_folders": 10,
  "folders": [
    {
      "id": "folder1",
      "name": "Risk Management",
      "path": "/Risk Management",
      "parent_id": "",
      "type": "folder",
      "children_count": 3
    }
  ],
  "summary": "Found 10 folders in the system hierarchy"
}
```

### 5. Intelligent Agent Endpoint

Natural language query processing with automatic intent detection.

**Endpoint**: `POST /agent`

**Examples**:

#### Workflow Analysis Query
```bash
curl -X POST http://localhost:8000/agent \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Analyze workflow 144"
  }'
```

#### Field Insight Query
```bash
curl -X POST http://localhost:8000/agent \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Tell me about field Conclusions"
  }'
```

#### System Types Query
```bash
curl -X POST http://localhost:8000/agent \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Show me all object types"
  }'
```

#### Folder Structure Query
```bash
curl -X POST http://localhost:8000/agent \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is the folder structure?"
  }'
```

**Response Format**:
```json
{
  "intent": "workflow_analysis",
  "query": "Analyze workflow 144",
  "result": {
    // Full result from the appropriate service
  }
}
```

## 🧪 Testing

### Quick Test Script

Create a file `test_api.sh`:

```bash
#!/bin/bash

BASE_URL="http://localhost:8000"

echo "Testing Health Check..."
curl $BASE_URL/health
echo -e "\n"

echo "Testing Workflow Analysis..."
curl -X POST $BASE_URL/analyze-workflow \
  -H "Content-Type: application/json" \
  -d '{"workflow_id": "144"}'
echo -e "\n"

echo "Testing Field Insight..."
curl -X POST $BASE_URL/field-insight \
  -H "Content-Type: application/json" \
  -d '{"field_name": "Conclusions"}'
echo -e "\n"

echo "Testing System Types..."
curl $BASE_URL/system-types
echo -e "\n"

echo "Testing Folder Structure..."
curl $BASE_URL/folder-structure
echo -e "\n"

echo "Testing Agent Endpoint..."
curl -X POST $BASE_URL/agent \
  -H "Content-Type: application/json" \
  -d '{"query": "Analyze workflow 144"}'
echo -e "\n"
```

Make it executable and run:
```bash
chmod +x test_api.sh
./test_api.sh
```

## 📁 Project Structure

```
.
├── main.py                      # FastAPI application
├── config.py                    # Configuration settings
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment variables template
├── .env                         # Environment variables (create this)
├── README.md                    # This file
└── services/
    ├── __init__.py
    ├── openpages_client.py      # OpenPages API client
    ├── workflow_service.py      # Workflow analysis logic
    ├── field_service.py         # Field metadata logic
    └── system_service.py        # System exploration logic
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENPAGES_BASE_URL` | OpenPages base URL | `https://9.60.218.151:10111` |
| `OPENPAGES_USERNAME` | OpenPages username | `OpenPagesAdministrator` |
| `OPENPAGES_PASSWORD` | OpenPages password | (required) |

### API Endpoints Used

| Endpoint | Purpose |
|----------|---------|
| `/opgrc/api/v2/workflows/definitions/{id}` | Get workflow definition and structure |
| `/opgrc/api/v2/configuration/profiles/fields` | Get field metadata |
| `/grc/api/types` | Get object types |
| `/grc/api/folders` | Get folder structure |

## 🛡️ Security Notes

- SSL verification is disabled for development (`verify=False`)
- For production, enable SSL verification and use proper certificates
- Store credentials securely using environment variables
- Consider implementing API key authentication for the FastAPI endpoints

## 🐛 Troubleshooting

### 401 Unauthorized Error

If you're getting authentication errors:

1. **Test your connection first:**
   ```bash
   python test_connection.py
   ```

2. **Verify credentials:**
   ```bash
   # Check your .env file
   cat .env
   
   # Ensure no extra spaces or quotes
   OPENPAGES_PASSWORD=your_password  # ✅ Correct
   OPENPAGES_PASSWORD="your_password"  # ❌ Wrong
   ```

3. **Test with curl:**
   ```bash
   curl -k -u "OpenPagesAdministrator:YOUR_PASSWORD" \
     https://9.60.218.151:10111/opgrc/api/v2/workflows/instances/144
   ```

4. **See detailed solutions:**
   Check [`TROUBLESHOOTING.md`](TROUBLESHOOTING.md) for comprehensive troubleshooting steps

### Connection Issues

If you get connection errors:
1. Verify OpenPages URL is accessible
2. Check credentials in `.env` file
3. Ensure SSL verification settings match your environment
4. Run `python test_connection.py` to diagnose issues

### Import Errors

If you get import errors:
```bash
pip install -r requirements.txt --upgrade
```

### Port Already in Use

If port 8000 is in use:
```bash
uvicorn main:app --port 8001
```

## 📝 Logging

Logs are output to console with the following format:
```
2026-04-08 12:00:00 - service_name - INFO - Log message
```

To adjust log level, modify `logging.basicConfig(level=logging.INFO)` in `main.py`.

## 🚀 Deployment

### Docker (Optional)

Create a `Dockerfile`:
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:
```bash
docker build -t openpages-agent .
docker run -p 8000:8000 --env-file .env openpages-agent
```

## 📄 License

Internal use only - IBM OpenPages Integration

## 👥 Support

For issues or questions, contact the development team.


