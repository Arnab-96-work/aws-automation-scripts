# AWS Cost Reporter

Queries the AWS Cost Explorer API and generates a formatted 7-day spend breakdown by service, printed directly to the terminal.

## What it does

- Fetches last 7 days of AWS spend using Cost Explorer API
- Groups costs by AWS service
- Filters out zero-cost services
- Sorts by highest cost first
- Prints a clean formatted report to terminal

## Prerequisites

- Python 3.x
- boto3: `pip install boto3`
- AWS credentials configured: `aws configure`
- Cost Explorer enabled in AWS Billing console (takes 24 hours to activate)

## Usage

```bash
python cost_reporter.py
```

## Example output

```
============================================================
  AWS Cost Report
  Period : 2025-01-08 to 2025-01-15
  Total  : $1.2340 USD
============================================================
  Service                                        Cost (USD)
  --------------------------------------------- ----------
  Amazon Elastic Compute Cloud                    $   0.8200
  Amazon Simple Storage Service                   $   0.2100
  Amazon DynamoDB                                 $   0.1200
  Amazon CloudFront                               $   0.0840
============================================================
```

## Important note

Cost Explorer API is only available in `us-east-1` regardless of where your resources are deployed. The script handles this automatically.

## Configuration

| Variable | Default | Description |
|---|---|---|
| `REGION` | `us-east-1` | Must be us-east-1 for Cost Explorer |
| `DAYS` | `7` | Number of days to report on |

## IAM Policy Required

```json
{
  "Effect": "Allow",
  "Action": [
    "ce:GetCostAndUsage"
  ],
  "Resource": "*"
}
```
