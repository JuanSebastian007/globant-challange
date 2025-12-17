"""CDK application for API Template."""
import logging
from typing import cast
from aws_cdk import (
    App,
    Aspects,
    Environment,
    IAspect,
    Tags,
)
from lib.aspects.iam_aspect import IamRoleAspect
from configs.config import (
    StageConfig,
    StageType,
    get_stage_config,
)
from lib.stacks.api_stack import (
    ApiStackProps,
    ApiStack,
)
from lib.stacks.rds_db_postgres import RdsPostgresStack, RdsPostgresStackProps

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# -------------- Environment and Stage configuration --------------------
app = App()
context_stage = app.node.try_get_context("stage") or "dev"
stage_type = StageType.__members__.get(context_stage.upper())
if stage_type is None:
    ERROR_MSG = f"Invalid StageType: {context_stage}"
    raise ValueError(ERROR_MSG)

stage_config: StageConfig = get_stage_config(stage_type)

env = Environment(
    account=stage_config.account_id,
    region=stage_config.region
)

STACK_PREFIX = f"{stage_config.domain_name}-api-{context_stage}"
logger.info("StagePrefix: %s", STACK_PREFIX)

# -------------- Stacks --------------------
api_stack = ApiStack(
    app,
    (
        f"{stage_config.environment}-{stage_config.region}-"
        f"TemplateAPIStack-{context_stage}"
    ),
    stack_name=(
        f"{stage_config.environment}-template-api-{context_stage}"
    ),
    env=env,
    props=ApiStackProps(
        stack_prefix=STACK_PREFIX,
        stack_suffix=context_stage,
        stage_config=stage_config,
    ),
    description="Template API Gateway Infrastructure",
    tags=stage_config.resource_tags,
)

# Add RDS Postgres Stack
RdsPostgresStack(
    app,
     (
        f"{stage_config.environment}-{stage_config.region}-"
        f"DatabaseAPIStack-{context_stage}"
    ),
    stack_name=(
        f"{stage_config.environment}-database-template-api-{context_stage}"
    ),
    env=env,
    props=RdsPostgresStackProps(
        stack_prefix=STACK_PREFIX,
        stack_suffix=context_stage,
        stage_config=stage_config,
    ),
    description="Database Stack for Template API",
    tags=stage_config.resource_tags,
)

# -------------- Tags and Aspects --------------------
for tag_name, tag_value in stage_config.resource_tags.items():
    Tags.of(app).add(tag_name, tag_value)

Aspects.of(app).add(cast(IAspect, IamRoleAspect(STACK_PREFIX)))
app.synth()
