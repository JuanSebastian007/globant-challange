from dataclasses import dataclass
from aws_cdk import (
    Stack,
    Environment,
    RemovalPolicy,
    aws_rds as rds,
    aws_ec2 as ec2,
    aws_secretsmanager as secretsmanager
)
from constructs import Construct
from configs.config import StageConfig


@dataclass
class RdsPostgresStackProps:
    """Properties for RDS Postgres Stack.

    Attributes:
        stack_prefix: Prefix for resource naming
        stack_suffix: Suffix for resource naming
    """
    stage_config: StageConfig
    stack_prefix: str
    stack_suffix: str

class RdsPostgresStack(Stack):
    """Stack for RDS Postgres database."""

    def __init__(
        self,
        scope: Construct,
        stack_id: str,
        env: Environment,
        props: RdsPostgresStackProps,
        **kwargs
    ) -> None:
        super().__init__(scope, stack_id, env=env, **kwargs)

        self.prefix = props.stack_prefix
        self.suffix = props.stack_suffix
        self.config = props.stage_config  # Assign props to self.config for access in methods

        # Create VPC
        self.vpc = self._create_vpc()

        # Create RDS instance
        self.rds_instance = self._create_rds_instance()

    def _create_vpc(self) -> ec2.Vpc:
        """Create a VPC for the RDS instance."""
        return ec2.Vpc(
            self, f"{self.prefix}-vpc-{self.suffix}",
            max_azs=2  # Limit to 2 availability zones for simplicity
        )

    def _create_security_group(self) -> ec2.SecurityGroup:
        """Create a security group that allows all inbound traffic."""
        security_group = ec2.SecurityGroup(
            self, f"{self.prefix}-sg-{self.suffix}",
            vpc=self.vpc,
            allow_all_outbound=True  # Allow all outbound traffic
        )

        # Allow all inbound traffic
        security_group.add_ingress_rule(
            peer=ec2.Peer.any_ipv4(),
            connection=ec2.Port.all_traffic()
        )

        return security_group

    def _create_rds_instance(self) -> rds.DatabaseInstance:
        """Create an RDS Postgres instance."""

        # Create a Secrets Manager secret for the database credentials
        db_secret = secretsmanager.Secret(
            self, f"{self.prefix}-db-secret-{self.suffix}",
            secret_name=self.config.secret_db_name,  # Use secret name from configuration
            generate_secret_string=secretsmanager.SecretStringGenerator(
                secret_string_template="{\"username\":\"dbadmin\"}",
                generate_string_key="password",
                exclude_characters="'@\"/ "  # Avoid problematic characters per RDS requirements
            )
        )

        # Create the security group
        security_group = self._create_security_group()

        return rds.DatabaseInstance(
            self, f"{self.prefix}-rds-{self.suffix}",
            engine=rds.DatabaseInstanceEngine.postgres(version=rds.PostgresEngineVersion.VER_17_6),
            instance_type=ec2.InstanceType.of(
                ec2.InstanceClass.T4G, ec2.InstanceSize.MICRO
            ),
            vpc=self.vpc,
            security_groups=[security_group],  # Attach the security group
            multi_az=False,
            allocated_storage=20,  # Minimum storage for free tier
            storage_type=rds.StorageType.GP2,
            credentials=rds.Credentials.from_secret(db_secret),
            database_name="mydatabase",
            publicly_accessible=True,  # Allow public access for simplicity (not recommended for production)
            vpc_subnets={
                "subnet_type": ec2.SubnetType.PUBLIC
            },
            removal_policy=RemovalPolicy.DESTROY,  # Cleanup on stack deletion
        )