# Skillomate production deployment

Production is deployed manually from GitHub `main`. Application source is not
copied from a developer machine.

- EC2 repository: `/home/ubuntu/skillomate_repo`
- Backend directory: `/home/ubuntu/skillomate_repo/edunex-b`
- Stable PM2 path: `/home/ubuntu/skillomate_backend`
- EC2 deployment command: `/home/ubuntu/bin/deploy-skillomate.sh`
- Local command, from any checkout: `bash deployment/deploy-skillomate-production.sh`.
- AWS profile: the local orchestrator defaults to `skillomate-prod`; override it
  with `SKILLOMATE_AWS_PROFILE=profile-name` when needed.
- For a backend fix that must reuse the existing web/mobile builds:
  `bash deployment/deploy-skillomate-production.sh --backend-only`.
  This mode skips frontend and marketing dependency installation and builds,
  including during automatic rollback. It retains the same pinned Git commit,
  SSM validation, locks, backend dependency installation, rolling health checks,
  and rollback checks. It does not publish any frontend or mobile artifact.
  The per-instance deployer also accepts `--backend-only [full-git-sha]`.
- Repository orchestrator: `deployment/deploy-skillomate-production.sh`.
  It discovers the current healthy `InService` instances in
  `skillomate-backend-asg` in `ap-south-1`, sorts their instance IDs, and
  deploys them sequentially. The instance count follows the ASG desired
  capacity; no fixed instance IDs or addresses are used.
- The target group is `skillomate-backend-tg`. The script verifies that it is
  attached to the ASG and that every candidate target is healthy.
- The default transport is AWS Systems Manager Run Command. It does not depend
  on a laptop IP address, inbound TCP/22, or a private key. Emergency SSH can
  be selected explicitly with `SKILLOMATE_DEPLOY_TRANSPORT=ssh`; its default
  key is `$HOME/Downloads/Skillomate_Key.pem` and can be overridden with
  `SKILLOMATE_SSH_KEY=/absolute/path/to/key.pem`.

The orchestrator uses a local atomic lock to prevent overlapping rolling
deployments, requires the local SSM bootstrap and SSM-aware remote deployer,
and pins one full `origin/main` SHA for the complete run. It uses read-only
AWS CLI `describe` calls to get ASG membership, EC2 public addresses, and
target health. In the default mode it requires every instance to be connected
to Systems Manager and executes a harmless identity command on every target
before resolving or deploying a commit. It refuses a mixed or unstable ASG or
an unavailable SSM target before any deployment starts. SSM commands execute
one instance at a time and the existing ASG membership, target-health,
rollback, and pinned-commit gates remain in force. Public IP addresses are not
required in SSM mode.

The EC2 instance profile used by the ASG launch template must include
`AmazonSSMManagedInstanceCore`, and the `skillomate-deployer` user must have
tag-restricted Run Command access. Those role and user permissions persist for
future ASG replacement instances. The ASG propagates a dedicated
`DeploymentFleet=skillomate` tag to every replacement instance; IAM uses that
tag instead of fixed instance IDs or the reserved Auto Scaling system tag.
The explicit emergency SSH mode refuses
missing public IPs, unreachable SSH, and untrusted host keys; when SSH
preflight fails it prints the underlying diagnostic. Never expose SSH to
`0.0.0.0/0`.
Before each instance it rechecks ASG membership, EC2 identity and address, and
target health; after each instance it waits for the target to become healthy.
It stops on any failure. The local machine needs AWS CLI credentials with
read-only Auto Scaling, EC2, and ELBv2 describe permissions, the scoped SSM
permissions described above, and Python 3. Emergency SSH mode additionally
needs the private key and a trusted SSH host key for each current instance. Each EC2
script also uses `flock` to prevent per-host overlap. It requires the current
commit to contain the tracked SSM bootstrap so rollback can remain in SSM mode.
The EC2 script refuses
dirty worktrees and Git commits that track local configuration files. It
fetches GitHub without requiring a local `.env` file,
deploys the pinned commit even if `origin/main` advances during rollout, installs and
builds the web frontend, installs the independent `marketing-web` Next.js app
from its own lockfile before the delegated marketing build, and runs backend
`npm ci --omit=dev`. It checks out the pinned target commit, then runs that
target commit's `node ssm-bootstrap.js --check` before dependency installation,
frontend build, or PM2 changes, and checks SSM again before changing PM2. The
check validates the required named `String` and `SecureString` parameters under
`/skillomate/prod/` in `ap-south-1`. A failed target SSM check restores the
previous commit and dependencies without restarting that backend; the rolling
deployment stops and later EC2 instances are untouched.
Frontend installation and build steps apply to the default full deployment;
`--backend-only` records `scope=backend-only` in the deployment logs and skips
those steps.

The `skillomate_backend` PM2 process runs `ssm-bootstrap.js` with explicit
`NODE_ENV=production` and `SKILLOMATE_CONFIG_SOURCE=ssm`. If PM2 still points to
`server.js`, the deploy script replaces that process with the SSM entrypoint; if
it already points to the SSM entrypoint, it restarts with `--update-env`. It
then verifies PM2 online status, script path and both environment flags,
`/api/health`, `/api/ready` with MongoDB and Redis both connected,
`/api/courses` as a JSON list, port 3000, and the pinned Git commit. `pm2 save`
runs only after those checks pass. An already-current commit receives the same
SSM and runtime checks and repairs a mismatched PM2 entrypoint.

A post-restart failure resets only that EC2 to its previous commit, reinstalls
dependencies, runs the SSM check again, restarts through `ssm-bootstrap.js`,
and repeats the health, readiness, courses, runtime, and commit checks before
saving PM2. The orchestrator never continues to later instances after a
failure. In production SSM mode the server skips dotenv loading; neither
deployment nor rollback creates, copies, restores, or reads an `.env` file.
If target-group health alone fails after the remote deployer reports success,
the wrapper stops before the next instance; the operator must investigate that
instance and decide whether to run a separate rollback. The remote automatic
rollback is triggered by failures inside the per-instance deployer.

This rolling workflow changes in-service targets without draining them. For a
future immutable deployment, use a versioned
application artifact baked into a new launch template version, then an ASG
Instance Refresh with target-group health checks, a conservative minimum
healthy percentage, and automatic rollback. A reviewed SSM Run Command
workflow now runs the existing per-instance deploy script one instance at a
time, verifying each target before continuing. An in-place Git deployment
alone does not make replacement ASG instances boot into the deployed commit.

Old fixed-IP servers should only be retired after confirming they are absent
from the ASG and target group, DNS and load-balancer traffic no longer reaches
them, replacement instances reproduce the intended commit and SSM PM2 setup,
and rollback has been tested. Their old addresses are not evidence of any of
those conditions.

Per-instance logs are retained both locally under
`$HOME/skillomate-deployment-logs` and remotely under
`/home/ubuntu/skillomate_deployments`. Application secrets are read from SSM
at startup and are never copied from the Mac.

The old rsync production directories remain available for manual emergency
recovery from the first migration. They must not be deleted as part of normal
deployments.

Local checks that do not contact production:

```bash
bash -n deployment/deploy-skillomate-production.sh deployment/deploy-skillomate.sh
bash deployment/test-ssm-deploy.sh
bash deployment/test-ssm-only-production-deploy.sh
bash deployment/test-rolling-deploy.sh
bash deployment/test-deploy-skillomate-rollback.sh
bash deployment/test-frontend-s3-deploy.sh
```

## S3 and CloudFront frontend

`skillomate.in` is served from S3 through CloudFront, so frontend cache headers
must be applied as S3 object metadata. The Express static cache policy does not
affect this delivery path. Deploy the built frontend with:

```bash
SKILLOMATE_FRONTEND_BUCKET=your-bucket \
SKILLOMATE_FRONTEND_DISTRIBUTION_ID=your-distribution-id \
bash deployment/deploy-frontend-s3.sh
```

The script gives HTML a revalidation policy, ordinary static files a 30-day
cache, and Vite-hashed or explicitly versioned assets a one-year immutable
cache. It then invalidates the CloudFront distribution so updated route shells
are available immediately. Use `--skip-build` only when `edunex-f/dist` already
contains the exact production build to upload.

## Payment readiness after the October 2026 checkout update

Marketing checkout uses the server's monthly PhonePe AutoPay contract. It requires
an explicit recurring-payment consent and blocks OTP/payment submission while
checkout configuration is unavailable. It no longer sends `paymentType: one_time`.

For an isolated sandbox environment, provision the dedicated
`PHONEPE_AUTOPAY_MERCHANT_ID`, `PHONEPE_AUTOPAY_CLIENT_ID`,
`PHONEPE_AUTOPAY_CLIENT_SECRET`, client version, public HTTPS callback/redirect
URLs, and webhook authentication through the deployment's secret configuration.
Do not assume legacy PhonePe credentials are approved for AutoPay. Use
`PHONEPE_AUTOPAY_MODE=sandbox` and the official pre-production API origin. Keep
`PHONEPE_AUTOPAY_LIVE_RECURRING_ENABLED=false` and
`PHONEPE_AUTOPAY_LIVE_TEST_ENABLED=false` while testing. Sandbox switches alone do
not establish provider readiness or authorize any customer mandate.

Set `NEXT_PUBLIC_API_BASE_URL` to the deployed API origin before building marketing
for a nonstandard hostname. Local development on localhost/127.0.0.1 uses API port
3000; backend CORS permits marketing port 3001 only in development. Production
origins must remain explicitly configured. Provision a reachable `REDIS_URL` and
verify `/api/ready` returns HTTP 200 with MongoDB and Redis connected. The local
loopback Redis URL is not a production configuration.

Before enabling live checkout, verify a real sandbox mandate approval, signed
webhook processing, server-verified access activation, renewal, cancellation,
pending/failure states, and duplicate-event handling. Browser API fixtures and
unit tests do not replace provider testing. Google Play billing separately needs
the registered Android package and a license tester signed into Play Store.
