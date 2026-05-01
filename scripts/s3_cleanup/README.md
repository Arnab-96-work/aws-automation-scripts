# S3 Cleanup Script

Identifies and deletes S3 objects older than 30 days, then sends a detailed deletion report via SNS email notification.

## What it does

- Lists all objects in a specified S3 bucket
- Identifies objects older than 30 days
- Deletes them in batches of 1000 (AWS batch delete limit)
- Sends an SNS email report with the list of deleted files
- Handles pagination for large buckets
- Sends a report even when nothing is deleted

## Prerequisites

- Python 3.x
- boto3: `pip install boto3`
- AWS credentials configured: `aws configure`
- An SNS topic with an email subscription confirmed

## Setup

Set environment variables before running:

```bash
# Windows Git Bash
export S3_BUCKET_NAME=your-bucket-name
export SNS_TOPIC_ARN=arn:aws:sns:ap-south-1:YOUR-ACCOUNT-ID:crc-cleanup-alerts

# Then run
python s3_cleanup.py
```

Or edit the defaults directly at the top of the script.

## Example SNS report

```
S3 Cleanup Report — 2025-01-15

Bucket: my-test-bucket
Objects older than 30 days deleted: 3

Deleted files:
  - old-logs/2024-11-01.log
  - old-logs/2024-11-02.log
  - archive/backup-2024-10-31.zip
```

## Configuration

| Variable | Default | Description |
|---|---|---|
| `REGION` | `ap-south-1` | AWS region |
| `BUCKET_NAME` | env var `S3_BUCKET_NAME` | Bucket to clean |
| `SNS_ARN` | env var `SNS_TOPIC_ARN` | SNS topic ARN for reports |
| `DAYS_OLD` | `30` | Delete objects older than this many days |

## IAM Policy Required

```json
{
  "Effect": "Allow",
  "Action": [
    "s3:ListBucket",
    "s3:DeleteObject",
    "sns:Publish"
  ],
  "Resource": [
    "arn:aws:s3:::your-bucket-name",
    "arn:aws:s3:::your-bucket-name/*",
    "arn:aws:sns:ap-south-1:YOUR-ACCOUNT-ID:crc-cleanup-alerts"
  ]
}
```
