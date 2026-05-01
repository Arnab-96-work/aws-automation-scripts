# AWS Operational Automation Scripts

Three Python boto3 scripts automating real AWS operational tasks — compute cost saving, storage hygiene, and spend visibility.

## Scripts

| Script | What it does | AWS Services |
|---|---|---|
| `ec2_scheduler` | Stops dev EC2 instances at night, starts them in the morning | EC2 |
| `s3_cleanup` | Deletes S3 objects older than 30 days, sends email report | S3, SNS |
| `cost_reporter` | Generates 7-day AWS spend breakdown by service | Cost Explorer |

## Setup

```bash
# Install dependencies
pip install boto3

# Configure AWS credentials
aws configure
```

## Usage

```bash
# EC2 Scheduler
python scripts/ec2_scheduler/ec2_scheduler.py stop
python scripts/ec2_scheduler/ec2_scheduler.py start

# S3 Cleanup
export S3_BUCKET_NAME=your-bucket-name
export SNS_TOPIC_ARN=arn:aws:sns:ap-south-1:YOUR-ACCOUNT-ID:crc-cleanup-alerts
python scripts/s3_cleanup/s3_cleanup.py

# Cost Reporter
python scripts/cost_reporter/cost_reporter.py
```

## Structure

```
aws-automation-scripts/
├── scripts/
│   ├── ec2_scheduler/
│   │   ├── ec2_scheduler.py
│   │   └── README.md
│   ├── s3_cleanup/
│   │   ├── s3_cleanup.py
│   │   └── README.md
│   └── cost_reporter/
│       ├── cost_reporter.py
│       └── README.md
├── .gitignore
└── README.md
```

## IAM Permissions Required

Each script requires specific IAM permissions. See individual README files for the exact policy needed per script.

For local development, ensure your IAM user has the relevant permissions attached.
