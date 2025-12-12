from typing import cast
import hashlib

import jsii
from aws_cdk import CfnResource, IAspect, Stack
from aws_cdk import (
    aws_iam as iam,
    Aws
)
from constructs import Construct


@jsii.implements(IAspect)
class IamRoleAspect:
    """Aspect that enforces naming prefix and permissions boundary on IAM resources.

    This aspect applies a fixed prefix to role, instance profile and managed policy
    names and sets a permissions boundary on roles. When names exceed CloudFormation
    limits, the original name is truncated and a short MD5-based suffix is added to
    preserve uniqueness.
    """

    def __init__(self, stack_prefix: str) -> None:
        account = Aws.ACCOUNT_ID
        self.prefix = f"delegate-admin-{stack_prefix}-"
        # Permissions boundary applied to every role visited by this aspect
        self.permissions_boundary_arn = (
            f"arn:aws:iam::{account}:policy/cft-developer-boundary-policy"
        )

    def _resolve_resource_name(self, cfn_resource: CfnResource, name_prop: str) -> str:
        """Resolve a resource name property or fall back to logical id.

        Args:
            cfn_resource (CfnResource): The CloudFormation L1 resource.
            name_prop (str): The attribute name on the CFN L1 class (e.g. 'role_name').

        Returns:
            str: Resolved name or logical id (never None).
        """
        props = cfn_resource._cfn_properties
        if name_prop in props:
            resolved = Stack.of(cfn_resource).resolve(getattr(cfn_resource, name_prop))
        else:
            resolved = Stack.of(cfn_resource).resolve(cfn_resource.logical_id)

        if resolved is None:
            # Fallback to logical id when resolution didn't produce a concrete name
            return Stack.of(cfn_resource).get_logical_id(cfn_resource)  # type: ignore[arg-type]

        return str(resolved)

    def _prefix_and_truncate(self, name: str, max_len: int) -> str:
        """Prefix a name and ensure it fits within max length.

        If the prefixed name is longer than max_len, truncate the original name
        and append a short hash suffix to keep names unique while staying within the limit.

        Args:
            name (str): Original resource name.
            max_len (int): Maximum allowed length for the resulting name.

        Returns:
            str: Prefixed and length-safe name.
        """
        prefixed = f"{self.prefix}{name}"
        if len(prefixed) <= max_len:
            return prefixed

        # Compute a short hash suffix (6 hex chars -> 24 bits) to keep uniqueness
        hash_suffix = hashlib.md5(name.encode("utf-8")).hexdigest()[:6]
        # Reserve space for '-' and hash suffix
        truncate_len = max_len - (len(self.prefix) + 1 + len(hash_suffix))
        truncated_name = name[:truncate_len]
        return f"{self.prefix}{truncated_name}-{hash_suffix}"

    def visit(self, node: Construct) -> None:
        """Apply naming and permissions boundary rules to IAM CFN L1 resources.

        This method is invoked by the CDK Aspects framework for every construct
        in the construct tree. It targets the following CloudFormation
        resource types:
          - AWS::IAM::Role (applies RoleName and PermissionsBoundary)
          - AWS::IAM::InstanceProfile (applies InstanceProfileName)
          - AWS::IAM::ManagedPolicy (applies ManagedPolicyName)

        Args:
            node (Construct): The construct being visited.

        Returns:
            None
        """
        if not isinstance(node, CfnResource):
            return

        # Roles
        if node.cfn_resource_type == iam.CfnRole.CFN_RESOURCE_TYPE_NAME:
            cfn_role = cast(iam.CfnRole, node)
            role_name = self._resolve_resource_name(cfn_role, "role_name")
            final_role_name = self._prefix_and_truncate(role_name, max_len=64)
            cfn_role.add_property_override("RoleName", final_role_name)
            cfn_role.add_property_override("PermissionsBoundary", self.permissions_boundary_arn)
            return

        # Instance profiles
        if node.cfn_resource_type == iam.CfnInstanceProfile.CFN_RESOURCE_TYPE_NAME:
            cfn_profile = cast(iam.CfnInstanceProfile, node)
            profile_name = self._resolve_resource_name(cfn_profile, "instance_profile_name")
            final_profile_name = self._prefix_and_truncate(profile_name, max_len=128)
            cfn_profile.add_property_override("InstanceProfileName", final_profile_name)
            return

        # Managed policies
        if node.cfn_resource_type == iam.CfnManagedPolicy.CFN_RESOURCE_TYPE_NAME:
            cfn_policy = cast(iam.CfnManagedPolicy, node)
            policy_name = self._resolve_resource_name(cfn_policy, "managed_policy_name")
            final_policy_name = self._prefix_and_truncate(policy_name, max_len=128)
            cfn_policy.add_property_override("ManagedPolicyName", final_policy_name)
            return
