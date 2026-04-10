# watsonx Orchestrate import assets

This folder contains two import options for the OpenPages service:

- [`openapi/openpages-agent-openapi.yaml`](openapi/openpages-agent-openapi.yaml): OpenAPI 3 specification for importing the FastAPI endpoints as tools.
- [`native/openpages-agent.yaml`](native/openpages-agent.yaml): Native-style agent manifest.
- [`native/openpages-tools.yaml`](native/openpages-tools.yaml): Native-style HTTP tool manifest.

## Folder layout

```text
orchestrate/
├── README.md
├── openapi/
│   └── openpages-agent-openapi.yaml
└── native/
    ├── openpages-agent.yaml
    └── openpages-tools.yaml
```

## Before import

1. Start the FastAPI service:
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000
   ```

2. Ensure watsonx Orchestrate can reach the API base URL used in:
   - [`openapi/openpages-agent-openapi.yaml`](openapi/openpages-agent-openapi.yaml)
   - [`native/openpages-tools.yaml`](native/openpages-tools.yaml)

3. If needed, replace `http://localhost:8000` with the actual reachable host, such as:
   ```text
   http://host.docker.internal:8000
   http://<your-machine-ip>:8000
   https://<deployed-api-host>
   ```

## Option 1: Import OpenAPI YAML

Use the OpenAPI file when watsonx Orchestrate supports OpenAPI-based tool import.

Example terminal command pattern:
```bash
orchestrate tools import --file ./orchestrate/openapi/openpages-agent-openapi.yaml
```

If your CLI uses a different command group, import the same file path through that command.

## Option 2: Import native manifest YAMLs

Use the native YAMLs when your watsonx Orchestrate environment expects explicit agent and tool manifests.

Typical order:
1. Import [`native/openpages-tools.yaml`](native/openpages-tools.yaml)
2. Import [`native/openpages-agent.yaml`](native/openpages-agent.yaml)

Example terminal command pattern:
```bash
orchestrate tools import --file ./orchestrate/native/openpages-tools.yaml
orchestrate agents import --file ./orchestrate/native/openpages-agent.yaml
```

## Included capabilities

The YAML files define these capabilities from the FastAPI service:

- `analyze_workflow` → `POST /analyze-workflow`
- `get_field_insight` → `POST /field-insight`
- `get_system_types` → `GET /system-types`
- `get_folder_structure` → `GET /folder-structure`

## Important note

The current application source exposes:
- [`main.py`](../main.py) routes for [`analyze_workflow()`](../main.py:75), [`system_types()`](../main.py:95), and [`folder_structure()`](../main.py:112)

The OpenAPI and native manifests also include `POST /field-insight` because the service layer exists in [`FieldService.get_field_insight()`](../services/field_service.py:13), but the corresponding FastAPI route is not currently present in [`main.py`](../main.py). If you intend to use that tool in Orchestrate, the API should expose that endpoint first.