#!/usr/bin/env bash

set -Eeuo pipefail

REGION=${AWS_REGION:-ap-south-1}
EXPECTED_ACCOUNT_ID=${EXPECTED_AWS_ACCOUNT_ID:-443845328552}
SSM_CORE_POLICY=arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore
FLEET_TAG_KEY=DeploymentFleet
SSM_CONNECT_ATTEMPTS=${SSM_CONNECT_ATTEMPTS:-180}
SSM_CONNECT_POLL_SECONDS=${SSM_CONNECT_POLL_SECONDS:-2}

readonly APPLICATION_CONFIGS=$'skillomate|SkillomateThumbnailStoragePolicy|skillomate-deployer|skillomate-backend-asg|SkillomateProductionRunCommand\nlookmefy|lookmefy-prod-ec2-role|lookmefy-deployer|lookmefy-backend-asg|LookmefyProductionRunCommand'

temporary_directory=""
cleanup() {
  if test -n "$temporary_directory" && test -d "$temporary_directory"; then
    rm -rf -- "$temporary_directory"
  fi
}
trap cleanup EXIT INT TERM

for command in aws python3; do
  command -v "$command" >/dev/null 2>&1 || {
    echo "Required command is unavailable: $command" >&2
    exit 1
  }
done

account_id=$(aws sts get-caller-identity --query Account --output text)
if test "$account_id" != "$EXPECTED_ACCOUNT_ID"; then
  echo "Refusing to modify unexpected AWS account $account_id; expected $EXPECTED_ACCOUNT_ID." >&2
  exit 1
fi

temporary_directory=$(mktemp -d "${TMPDIR:-/tmp}/production-ssm-access.XXXXXX")

while IFS='|' read -r application instance_profile deployer_user asg_name user_policy_name; do

  role_name=$(aws iam get-instance-profile \
    --instance-profile-name "$instance_profile" \
    --query 'InstanceProfile.Roles[0].RoleName' \
    --output text)
  if test -z "$role_name" || test "$role_name" = None; then
    echo "No IAM role is attached to instance profile $instance_profile." >&2
    exit 1
  fi

  echo "Attaching Systems Manager core permissions to $application instance role $role_name."
  aws iam attach-role-policy \
    --role-name "$role_name" \
    --policy-arn "$SSM_CORE_POLICY"

  echo "Tagging the current and future $application ASG instances for least-privilege Run Command access."
  aws --region "$REGION" autoscaling create-or-update-tags \
    --tags "ResourceId=$asg_name,ResourceType=auto-scaling-group,Key=$FLEET_TAG_KEY,Value=$application,PropagateAtLaunch=true"

  instance_ids=$(aws --region "$REGION" autoscaling describe-auto-scaling-groups \
    --auto-scaling-group-names "$asg_name" \
    --query 'AutoScalingGroups[0].Instances[].InstanceId' \
    --output text)
  if test -z "$instance_ids" || test "$instance_ids" = None; then
    echo "No instances were returned for Auto Scaling group $asg_name." >&2
    exit 1
  fi
  # Existing instances predate the propagated ASG tag, so apply it once now.
  # Replacement instances inherit the same tag automatically at launch.
  aws --region "$REGION" ec2 create-tags \
    --resources $instance_ids \
    --tags "Key=$FLEET_TAG_KEY,Value=$application"

  policy_file="$temporary_directory/$application-deployer-policy.json"
  python3 - "$REGION" "$account_id" "$FLEET_TAG_KEY" "$application" >"$policy_file" <<'PY'
import json
import sys

region, account_id, fleet_tag_key, fleet_tag_value = sys.argv[1:]
policy = {
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "UseOnlyAWSRunShellScript",
            "Effect": "Allow",
            "Action": "ssm:SendCommand",
            "Resource": f"arn:aws:ssm:{region}::document/AWS-RunShellScript",
        },
        {
            "Sid": "RunCommandsOnlyOnApplicationFleet",
            "Effect": "Allow",
            "Action": ["ssm:SendCommand", "ssm:GetConnectionStatus"],
            "Resource": f"arn:aws:ec2:{region}:{account_id}:instance/*",
            "Condition": {
                "StringEquals": {
                    f"ssm:resourceTag/{fleet_tag_key}": fleet_tag_value,
                }
            },
        },
        {
            "Sid": "ReadOwnRunCommandResults",
            "Effect": "Allow",
            "Action": "ssm:GetCommandInvocation",
            "Resource": "*",
        },
    ],
}
json.dump(policy, sys.stdout, indent=2)
PY

  echo "Granting tag-restricted Run Command access to IAM user $deployer_user."
  aws iam put-user-policy \
    --user-name "$deployer_user" \
    --policy-name "$user_policy_name" \
    --policy-document "file://$policy_file"
done <<<"$APPLICATION_CONFIGS"

echo "Waiting for the current ASG instances to register with Systems Manager."
while IFS='|' read -r application _ _ asg_name _; do
  instance_ids=$(aws --region "$REGION" autoscaling describe-auto-scaling-groups \
    --auto-scaling-group-names "$asg_name" \
    --query 'AutoScalingGroups[0].Instances[].InstanceId' \
    --output text)
  for instance_id in $instance_ids; do
    connected=0
    for attempt in $(seq 1 "$SSM_CONNECT_ATTEMPTS"); do
      status=$(aws --region "$REGION" ssm get-connection-status \
        --target "$instance_id" --query Status --output text 2>/dev/null || true)
      if test "$status" = connected; then
        connected=1
        break
      fi
      sleep "$SSM_CONNECT_POLL_SECONDS"
    done
    if test "$connected" -ne 1; then
      echo "$application instance $instance_id did not connect to Systems Manager." >&2
      echo "Verify that SSM Agent is installed, enabled, and running in the launch-template AMI." >&2
      exit 1
    fi
    echo "$application instance $instance_id: SSM connected"
  done
done <<<"$APPLICATION_CONFIGS"

echo "SHARED PRODUCTION SSM ACCESS CONFIGURED"
