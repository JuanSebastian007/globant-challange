from dataclasses import dataclass
from enum import Enum
from typing import Dict

class StageType(str, Enum):
    """Enumeration of available deployment stages."""
    PROD = "prod"
    SI = "si"
    DEV = "dev"


@dataclass
class AlarmThresholds:
    """Alarm thresholds configuration."""
    lambda_error_rate: int
    lambda_latency: int
    lambda_concurrent_executions: int
    api_gateway_4xx_errors: int
    api_gateway_5xx_errors: int
    api_gateway_latency: int


@dataclass
class StageConfig:
    """Configuration dataclass for deployment stage settings."""
    stage: StageType
    account_id: str
    unique_id: str
    block_code: str
    region: str
    secondary_region: str
    environment: str
    domain_name: str
    pager_duty_secret_arn: str
    alarm_thresholds: AlarmThresholds
    resource_tags: Dict[str, str]


# Stage configurations mapping by stage
STAGES: Dict[StageType, StageConfig] = {
    StageType.DEV: StageConfig(
        stage=StageType.DEV,
        account_id="426353511666",
        unique_id="stable",
        block_code="CUPPDMMCPC",
        region="us-east-1",
        secondary_region="us-east-1",
        environment="development",
        domain_name="template-api",
        pager_duty_secret_arn="REPLACEME",
        alarm_thresholds=AlarmThresholds(
            lambda_error_rate=5,
            lambda_latency=5000,
            lambda_concurrent_executions=100,
            api_gateway_4xx_errors=10,
            api_gateway_5xx_errors=5,
            api_gateway_latency=10000
        ),
        resource_tags={
            "blockCode": "CUPPDMMCPC",
            "supportGroup": "CustomerDomain_CustomerData",
            "dataClassification": "confidential",
            "pciIndicator": "false",
            "piiIndicator": "true",
            "cuiIndicator": "false",
            "phiIndicator": "false",
            "drTier": "business essential",
            "costCenter": "C8740ATG",
            "uniqueId": "A0021024",
            "soxIndicator": "false",
            "changeGroup": "CustomerDomain_CustomerData"
        },
    ),
    StageType.SI: StageConfig(
        stage=StageType.SI,
        account_id="REPLACEME",
        unique_id="stable",
        block_code="CUPPDMMCPC",
        region="us-east-1",
        secondary_region="us-east-1",
        environment="system-integration",
        domain_name="template-api",
        pager_duty_secret_arn="REPLACEME",
        alarm_thresholds=AlarmThresholds(
            lambda_error_rate=5,
            lambda_latency=5000,
            lambda_concurrent_executions=100,
            api_gateway_4xx_errors=10,
            api_gateway_5xx_errors=5,
            api_gateway_latency=10000
        ),
        resource_tags={
            "supportGroup": "CustomerDomain_CustomerData",
            "dataClassification": "confidential",
            "pciIndicator": "false",
            "piiIndicator": "true",
            "cuiIndicator": "false",
            "phiIndicator": "false",
            "drTier": "business essential",
            "costCenter": "C8740ATG",
            "uniqueId": "A0021024",
            "soxIndicator": "false",
            "changeGroup": "CustomerDomain_CustomerData"
        },
    ),
    StageType.PROD: StageConfig(
        stage=StageType.PROD,
        account_id="REPLACEME",
        unique_id="stable",
        block_code="CUPPDMMCPC",
        region="us-east-1",
        secondary_region="us-east-1",
        environment="production",
        domain_name="template-api",
        pager_duty_secret_arn="REPLACEME",
        alarm_thresholds=AlarmThresholds(
            lambda_error_rate=5,
            lambda_latency=5000,
            lambda_concurrent_executions=100,
            api_gateway_4xx_errors=10,
            api_gateway_5xx_errors=5,
            api_gateway_latency=10000
        ),
        resource_tags={
            "supportGroup": "CustomerDomain_CustomerData",
            "dataClassification": "confidential",
            "pciIndicator": "false",
            "piiIndicator": "true",
            "cuiIndicator": "false",
            "phiIndicator": "false",
            "drTier": "business essential",
            "costCenter": "C8740ATG",
            "uniqueId": "A0021024",
            "soxIndicator": "false",
            "changeGroup": "CustomerDomain_CustomerData"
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
