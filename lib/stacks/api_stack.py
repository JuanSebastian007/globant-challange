"""API Stack for private API Gateway infrastructure."""

import os
import yaml
import pystache
from pathlib import Path
from dataclasses import dataclass
from aws_cdk import (
    Stack,
    Environment,
    Duration,
    aws_apigateway as apigateway,
    aws_iam as iam,
    aws_lambda as lambda_,
)
from constructs import Construct
from configs.config import StageConfig


@dataclass
class ApiStackProps:
    """Properties for API Stack.
    
    Attributes:
        stage_config: Configuration for deployment stage
        stack_prefix: Prefix for resource naming
        stack_suffix: Suffix for resource naming
    """
    stage_config: StageConfig
    stack_prefix: str
    stack_suffix: str


class ApiStack(Stack):
    """Stack for private API Gateway infrastructure."""

    def __init__(
        self,
        scope: Construct,
        stack_id: str,
        env: Environment,
        props: ApiStackProps,
        **kwargs
    ) -> None:
        super().__init__(scope, stack_id, env=env, **kwargs)
        
        self.config = props.stage_config
        self.prefix = props.stack_prefix
        self.suffix = props.stack_suffix
        
        # Create Lambda function
        self.api_lambda = self._create_lambda()
        
        # Create API Gateway
        self.api_gateway = self._create_api_gateway()

    def _create_lambda(self) -> lambda_.Function:
        """Create Lambda function for API."""
        
        # Create execution role
        execution_role = iam.Role(
            self,
            f"{self.prefix}-lambda-role-{self.suffix}",
            assumed_by=iam.ServicePrincipal("lambda.amazonaws.com"),
            managed_policies=[
                iam.ManagedPolicy.from_aws_managed_policy_name(
                    "service-role/AWSLambdaBasicExecutionRole"
                )
            ]
        )

        # Add inline policy for RDS PostgreSQL access
        execution_role.add_to_policy(
            iam.PolicyStatement(
                actions=[
                    "rds-db:connect"
                ],
                resources=[
                    f"arn:aws:rds-db:{self.config.region}:{self.account}:db-user/*/*"
                ]
            )
        )

        # Add inline policy for Secrets Manager access
        execution_role.add_to_policy(
            iam.PolicyStatement(
                actions=[
                    "secretsmanager:GetSecretValue",
                    "secretsmanager:DescribeSecret"
                ],
                resources=[
                    f"arn:aws:secretsmanager:{self.config.region}:{self.account}:secret:*"
                ]
            )
        )
        
        # Create Lambda layer
        api_layer = lambda_.LayerVersion(
            self,
            f"{self.prefix}-api-layer-{self.suffix}",
            code=lambda_.Code.from_asset("lib/layers/api/python.zip"),
            compatible_runtimes=[lambda_.Runtime.PYTHON_3_13]
        )
        
        # Create Lambda function
        api_lambda = lambda_.Function(
            self,
            f"{self.prefix}-lambda-{self.suffix}",
            runtime=lambda_.Runtime.PYTHON_3_13,
            handler="lambda_function.lambda_handler",
            code=lambda_.Code.from_asset("src"),
            function_name=f"{self.prefix}-api-{self.suffix}",
            timeout=Duration.seconds(900),
            memory_size=3008,
            role=execution_role,
            layers=[api_layer],
            environment={
                "LOG_LEVEL": "INFO"
            }
        )
        
        return api_lambda

    def _create_api_gateway(self) -> apigateway.RestApi:
        """Create API Gateway using aws_apigateway.RestApi."""

        # Load and render OpenAPI spec
        integration_definition = {
            "ApiLambdaARN": self.api_lambda.function_arn
        }

        current_dir = Path(__file__).parent.parent.parent.resolve()
        spec_file_path = os.path.join(current_dir, "assets", "api-spec.yaml")

        rest_open_api_spec = self._load_and_render_spec(
            integration_definition, spec_file_path
        )

        # Create API Gateway from OpenAPI spec
        api = apigateway.SpecRestApi(
            self,
            f"{self.prefix}-api-gw-{self.suffix}",
            api_definition=apigateway.ApiDefinition.from_inline(rest_open_api_spec),
            rest_api_name=f"{self.prefix}-api-{self.suffix}",
            description=f"API Gateway for {self.prefix}",
            deploy=True,
            endpoint_configuration={
                "types": [apigateway.EndpointType.REGIONAL]
            },
        )

        # Grant API Gateway permission to invoke Lambda
        self.api_lambda.add_permission(
            f"{self.prefix}-apigw-invoke-{self.suffix}",
            principal=iam.ServicePrincipal("apigateway.amazonaws.com"),
            action="lambda:InvokeFunction",
            source_arn=f"arn:aws:execute-api:{self.config.region}:{self.account}:{api.rest_api_id}/*/*"
        )

        return api

    @staticmethod
    def _load_and_render_spec(variables: dict, spec_file_path: str) -> dict:
        """Load and render OpenAPI spec with variables."""
        with open(spec_file_path, "r", encoding="utf-8") as file:
            spec_template = file.read()
        rendered_spec = pystache.render(spec_template, variables)
        return yaml.safe_load(rendered_spec)
