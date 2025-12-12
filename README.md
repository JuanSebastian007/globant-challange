# Template Public API

AWS CDK infrastructure for a public API Gateway with Lambda backend using FastAPI.

## Architecture

- **API Gateway**: Regional public endpoint using DeltaSpecApi (UNAUTHENTICATED mode)
- **Lambda**: Python 3.13 with FastAPI via Mangum
- **Lambda Layer**: Dependencies from `lib/layers/api/`
- **OpenAPI Spec**: `assets/api-spec.yaml`

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate.bat  # Windows
source .venv/bin/activate   # Linux/macOS
pip install -r requirements.txt
```

Configure account IDs in `configs/config.py`.

## Deployment

```bash
cdk deploy --context stage=dev   # Development
cdk deploy --context stage=si    # System Integration
cdk deploy --context stage=prod  # Production
```

## Endpoints

- `GET /health` → `{"status": "PASS"}`

## Development

**Add endpoints:** Edit `src/app/main.py` and `assets/api-spec.yaml`  
**CDK dependencies:** `requirements.txt`  
**Lambda dependencies:** `lib/layers/api/requirements.txt`

## DeltaSpecApi

Uses Delta's `DeltaSpecApi` construct:
- OpenAPI-based API definition
- UNAUTHENTICATED mode for public access
- Regional endpoint deployment
- Built-in Delta infrastructure standards
