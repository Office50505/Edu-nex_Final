#!/usr/bin/env bash

set -Eeuo pipefail

if test "$(basename "$0")" = aws; then
  printf '%s\n' "$*" >>"$FAKE_AWS_LOG"
  if test "${1:-}" = --region; then
    shift 2
  fi
  service=${1:-}
  operation=${2:-}
  shift 2 || true

  case "$service:$operation" in
    sts:get-caller-identity)
      echo 443845328552
      ;;
    iam:get-instance-profile)
      while test "$#" -gt 0; do
        if test "$1" = --instance-profile-name; then
          echo "$2"
          exit 0
        fi
        shift
      done
      exit 1
      ;;
    iam:put-user-policy)
      user=""
      policy_document=""
      while test "$#" -gt 0; do
        case "$1" in
          --user-name) user=$2; shift 2 ;;
          --policy-document) policy_document=$2; shift 2 ;;
          *) shift ;;
        esac
      done
      test -n "$user" && test "${policy_document#file://}" != "$policy_document"
      cp "${policy_document#file://}" "$FAKE_POLICY_DIRECTORY/$user.json"
      ;;
    autoscaling:describe-auto-scaling-groups)
      case "$*" in
        *skillomate-backend-asg*) echo i-skillomate ;;
        *lookmefy-backend-asg*) echo i-lookmefy ;;
        *) exit 1 ;;
      esac
      ;;
    ssm:get-connection-status)
      echo connected
      ;;
    iam:attach-role-policy|autoscaling:create-or-update-tags|ec2:create-tags)
      ;;
    *)
      echo "Unexpected fake AWS call: $service $operation $*" >&2
      exit 1
      ;;
  esac
  exit 0
fi

readonly SCRIPT_DIRECTORY=$(cd -- "$(dirname -- "$0")" && pwd)
readonly TEST_DIRECTORY=$(mktemp -d "${TMPDIR:-/tmp}/shared-ssm-access-test.XXXXXX")
export FAKE_AWS_LOG="$TEST_DIRECTORY/aws-calls.log"
export FAKE_POLICY_DIRECTORY="$TEST_DIRECTORY/policies"
mkdir -p "$FAKE_POLICY_DIRECTORY" "$TEST_DIRECTORY/bin"
ln -s "$SCRIPT_DIRECTORY/test-configure-shared-production-ssm-access.sh" "$TEST_DIRECTORY/bin/aws"
trap 'rm -rf -- "$TEST_DIRECTORY"' EXIT INT TERM

PATH="$TEST_DIRECTORY/bin:$PATH" \
  "$SCRIPT_DIRECTORY/configure-shared-production-ssm-access.sh" \
  >"$TEST_DIRECTORY/output.log"

python3 - "$FAKE_AWS_LOG" "$FAKE_POLICY_DIRECTORY" <<'PY'
import json
import pathlib
import sys

log_path = pathlib.Path(sys.argv[1])
policy_directory = pathlib.Path(sys.argv[2])
log = log_path.read_text(encoding="utf-8")

required_calls = [
    "iam attach-role-policy --role-name SkillomateThumbnailStoragePolicy",
    "iam attach-role-policy --role-name lookmefy-prod-ec2-role",
    "Key=DeploymentFleet,Value=skillomate,PropagateAtLaunch=true",
    "Key=DeploymentFleet,Value=lookmefy,PropagateAtLaunch=true",
    "ec2 create-tags --resources i-skillomate --tags Key=DeploymentFleet,Value=skillomate",
    "ec2 create-tags --resources i-lookmefy --tags Key=DeploymentFleet,Value=lookmefy",
]
for required in required_calls:
    if required not in log:
        raise SystemExit(f"Missing expected AWS call: {required}")

expected = {
    "skillomate-deployer": "skillomate",
    "lookmefy-deployer": "lookmefy",
}
for user, fleet in expected.items():
    policy = json.loads((policy_directory / f"{user}.json").read_text(encoding="utf-8"))
    statements = {statement["Sid"]: statement for statement in policy["Statement"]}
    fleet_statement = statements["RunCommandsOnlyOnApplicationFleet"]
    assert fleet_statement["Action"] == ["ssm:SendCommand", "ssm:GetConnectionStatus"]
    assert fleet_statement["Condition"] == {
        "StringEquals": {"ssm:resourceTag/DeploymentFleet": fleet}
    }
    assert "aws:autoscaling:groupName" not in json.dumps(policy)
    assert statements["UseOnlyAWSRunShellScript"]["Resource"].endswith(
        "::document/AWS-RunShellScript"
    )
    assert statements["ReadOwnRunCommandResults"] == {
        "Sid": "ReadOwnRunCommandResults",
        "Effect": "Allow",
        "Action": "ssm:GetCommandInvocation",
        "Resource": "*",
    }
PY

grep -q 'SHARED PRODUCTION SSM ACCESS CONFIGURED' "$TEST_DIRECTORY/output.log"
echo "SHARED PRODUCTION SSM ACCESS SELF-TEST PASSED"
