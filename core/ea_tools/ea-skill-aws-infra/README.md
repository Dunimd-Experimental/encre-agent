# AWS Infra

Inspects and audits AWS infrastructure using the AWS CLI — read-only by default.

## What it does

An AWS infrastructure inspection and audit skill. It runs read-only inventory and health checks across core services:

- **Inventory** — EC2, S3, IAM, Lambda, ECS/EKS, RDS (resources, config, tags).
- **Health triage** — CloudWatch metric statistics, log filtering, and alarm state.
- **Cost & security** — Cost Explorer (`get-cost-and-usage`, monthly granularity) and security posture checks.

The skill is **read-only by default**; any write action requires explicit user confirmation. It prefers the narrowest read command with `--query`/`--output json`, and suggests `--dry-run` where the CLI supports it.

## How to use

Trigger it when the user asks to inspect or audit AWS resources. Start with `sts get-caller-identity` and `configure list` to establish identity, then run the narrowest read command for the target service and triage health/cost.

## Configuration

Requires the AWS CLI configured with credentials (the standard `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` / region env vars or `aws configure`).

## Requirements

Bundled with Encre Agent; requires the `aws` CLI installed and authenticated.
