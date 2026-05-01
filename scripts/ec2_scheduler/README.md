# EC2 Scheduler

Automatically starts and stops EC2 instances tagged `environment=dev` to reduce compute costs outside working hours.

## What it does

- **Stop**: Finds all running EC2 instances tagged `environment=dev` and stops them
- **Start**: Finds all stopped EC2 instances tagged `environment=dev` and starts them
- Logs every action with timestamps
- Handles errors gracefully — exits with a clear message if something fails

## Why this matters

Dev instances left running overnight waste money. A t2.micro running 24/7 costs ~$8.50/month. Running only 10 hours/day costs ~$3.50/month. This script automates that saving across any number of instances.

## Prerequisites

- Python 3.x
- boto3: `pip install boto3`
- AWS credentials configured: `aws configure`
- IAM permissions: `ec2:DescribeInstances`, `ec2:StartInstances`, `ec2:StopInstances`

## Usage

```bash
# Stop all dev instances
python ec2_scheduler.py stop

# Start all dev instances
python ec2_scheduler.py start
```

## Example output

```
2025-01-15 22:00:01 | INFO | Action: STOP | Tag: environment=dev | Region: ap-south-1
2025-01-15 22:00:02 | INFO | Stopping 2 instance(s): ['i-0abc123', 'i-0def456']
2025-01-15 22:00:02 | INFO | Done.
```

## Configuration

Edit these values at the top of the script to match your setup:

| Variable | Default | Description |
|---|---|---|
| `REGION` | `ap-south-1` | AWS region |
| `TAG_KEY` | `environment` | EC2 tag key to filter by |
| `TAG_VALUE` | `dev` | EC2 tag value to filter by |

## IAM Policy Required

```json
{
  "Effect": "Allow",
  "Action": [
    "ec2:DescribeInstances",
    "ec2:StartInstances",
    "ec2:StopInstances"
  ],
  "Resource": "*"
}
```
