import boto3
import logging
import sys
import os
from datetime import datetime, timezone, timedelta

# ── Logging setup ─────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

# ── Config ────────────────────────────────────────────────────────────────────
REGION      = 'ap-south-1'
BUCKET_NAME = os.environ.get('S3_BUCKET_NAME', 'your-bucket-name')
SNS_ARN     = os.environ.get('SNS_TOPIC_ARN', 'your-sns-topic-arn')
DAYS_OLD    = 30


def get_old_objects(s3_client):
    """
    Returns a list of S3 object keys older than DAYS_OLD days.
    Handles pagination for buckets with more than 1000 objects.
    """
    cutoff = datetime.now(timezone.utc) - timedelta(days=DAYS_OLD)
    old_objects = []
    paginator = s3_client.get_paginator('list_objects_v2')

    try:
        pages = paginator.paginate(Bucket=BUCKET_NAME)
        for page in pages:
            for obj in page.get('Contents', []):
                if obj['LastModified'] < cutoff:
                    old_objects.append(obj['Key'])

    except s3_client.exceptions.NoSuchBucket:
        logger.error(f'Bucket {BUCKET_NAME} does not exist.')
        sys.exit(1)
    except Exception as e:
        logger.error(f'Failed to list objects: {e}')
        sys.exit(1)

    return old_objects


def delete_objects(s3_client, keys):
    """
    Deletes a list of S3 objects using batch delete.
    AWS allows up to 1000 objects per batch delete request.
    """
    deleted = []

    # batch delete in chunks of 1000
    for i in range(0, len(keys), 1000):
        batch = keys[i:i + 1000]
        objects = [{'Key': key} for key in batch]

        try:
            response = s3_client.delete_objects(
                Bucket=BUCKET_NAME,
                Delete={'Objects': objects}
            )
            deleted.extend([d['Key'] for d in response.get('Deleted', [])])

            errors = response.get('Errors', [])
            if errors:
                for error in errors:
                    logger.warning(f"Failed to delete {error['Key']}: {error['Message']}")

        except Exception as e:
            logger.error(f'Batch delete failed: {e}')
            sys.exit(1)

    return deleted


def send_sns_report(sns_client, deleted_keys):
    """
    Sends a summary report via SNS email notification.
    """
    if not deleted_keys:
        message = (
            f'S3 Cleanup Report — {datetime.now().strftime("%Y-%m-%d")}\n\n'
            f'Bucket: {BUCKET_NAME}\n'
            f'Objects older than {DAYS_OLD} days: 0\n'
            f'No objects deleted.'
        )
    else:
        file_list = '\n'.join(f'  - {key}' for key in deleted_keys)
        message = (
            f'S3 Cleanup Report — {datetime.now().strftime("%Y-%m-%d")}\n\n'
            f'Bucket: {BUCKET_NAME}\n'
            f'Objects older than {DAYS_OLD} days deleted: {len(deleted_keys)}\n\n'
            f'Deleted files:\n{file_list}'
        )

    try:
        sns_client.publish(
            TopicArn=SNS_ARN,
            Subject=f'S3 Cleanup Report — {BUCKET_NAME}',
            Message=message
        )
        logger.info('SNS report sent successfully.')

    except Exception as e:
        logger.error(f'Failed to send SNS notification: {e}')


def main():
    logger.info(f'Starting S3 cleanup | Bucket: {BUCKET_NAME} | Older than: {DAYS_OLD} days')

    s3_client  = boto3.client('s3',  region_name=REGION)
    sns_client = boto3.client('sns', region_name=REGION)

    old_objects = get_old_objects(s3_client)
    logger.info(f'Found {len(old_objects)} object(s) older than {DAYS_OLD} days.')

    if not old_objects:
        logger.info('Nothing to delete.')
        send_sns_report(sns_client, [])
        return

    deleted = delete_objects(s3_client, old_objects)
    logger.info(f'Deleted {len(deleted)} object(s).')

    send_sns_report(sns_client, deleted)
    logger.info('Cleanup complete.')


if __name__ == '__main__':
    main()
