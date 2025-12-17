# Globant Challenge - Public API

AWS CDK infrastructure for a public API Gateway with Lambda backend using FastAPI and PostgreSQL.

## Overview

- **API Gateway**: Regional public endpoint
- **Lambda**: Python 3.13 with FastAPI
- **Database**: RDS PostgreSQL
- **Infrastructure as Code**: AWS CDK

## Prerequisites

- Python 3.13+
- AWS CLI configured
- Docker (optional, for local testing)

## Setup

```bash
# Create virtual environment
python -m venv .venv

# Activate (Linux/macOS)
source .venv/bin/activate
# or Windows
.venv\Scripts\activate.bat

# Install dependencies
pip install -r requirements.txt
```

## Configuration

Update `configs/config.py` with your AWS account IDs and settings.

## Deployment

```bash
# Development
cdk deploy --context stage=dev

# System Integration
cdk deploy --context stage=si

# Production
cdk deploy --context stage=prod
```

## Project Structure

- `src/app/` - FastAPI application
- `src/lambda_function.py` - Lambda handler
- `lib/stacks/` - CDK stack definitions
- `lib/layers/` - Lambda layer dependencies
- `assets/` - OpenAPI spec and database schema
- `data/` - Sample CSV data
- `tests/` - Test suite

## API Endpoints

- `GET /health` - Health check

## Development

**Add endpoints**: Edit `src/app/api/main.py` and update `assets/api-spec.yaml`  
**Add Lambda dependencies**: Update `lib/layers/api/requirements.txt`  
**Add general dependencies**: Update `requirements.txt`

## Testing

```bash
pytest
```

## Database

PostgreSQL schema defined in `assets/database_ddl.sql`

## Additional Scripts

- `bash_procces/get_metrics.sh` - Retrieve metrics
- `bash_procces/upload_data.sh` - Upload data to database
