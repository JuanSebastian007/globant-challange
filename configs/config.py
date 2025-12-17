from dataclasses import dataclass
from enum import Enum
from typing import Dict

class StageType(str, Enum):
    """Enumeration of available deployment stages."""
    PROD = "prod"
    SI = "si"
    DEV = "dev"


@dataclass
class StageConfig:
    """Configuration dataclass for deployment stage settings."""
    stage: StageType
    account_id: str
    unique_id: str
    region: str
    environment: str
    username_db: str
    password_db: str
    secret_db_name: str
    domain_name: str
    resource_tags: Dict[str, str]


# Stage configurations mapping by stage
STAGES: Dict[StageType, StageConfig] = {
    StageType.DEV: StageConfig(
        stage=StageType.DEV,
        account_id="585008058394",
        unique_id="globant",
        region="us-east-2",
        environment="development",
        username_db="dbadmin",
        password_db="dbpassword",
        secret_db_name="template-api-dev-db-credentials",
        domain_name="template-api",
        resource_tags={
            "developer": "SebastianQuino",
        },
    ),
    StageType.SI: StageConfig(
        stage=StageType.SI,
        account_id="REPLACEME",
        unique_id="globant",
        region="us-east-2",
        environment="development",
        username_db="dbadmin",
        password_db="dbpassword",
        secret_db_name="template-api-dev-db-credentials",
        domain_name="template-api",
        resource_tags={
            "developer": "SebastianQuino",
        },
    ),
    StageType.PROD: StageConfig(
        stage=StageType.PROD,
        account_id="REPLACEME",
        unique_id="globant",
        region="us-east-2",
        environment="development",
        username_db="dbadmin",
        password_db="dbpassword",
        secret_db_name="template-api-dev-db-credentials",
        domain_name="template-api",
        resource_tags={
            "developer": "SebastianQuino",
        },
    )
}


def get_stage_config(stage: StageType) -> StageConfig:
    """Retrieve configuration based on stage.

    Args:
        stage: The stage type to get configuration for

    Returns:
        StageConfig object for the specified stage

    Raises:
        KeyError: If the stage is not found in STAGES dictionary
    """
    try:
        return STAGES[stage]
    except KeyError as exc:
        raise KeyError(
            f"Configuration for stage {stage} not found"
        ) from exc
