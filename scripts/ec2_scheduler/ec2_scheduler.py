import boto3
import argparse
import logging
import sys

# ── Logging setup ─────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

# ── Config ────────────────────────────────────────────────────────────────────
REGION      = 'ap-south-1'
TAG_KEY     = 'environment'
TAG_VALUE   = 'dev'


def get_instances(ec2_client, state):
    """
    Returns a list of instance IDs tagged environment=dev
    that are currently in the given state (running or stopped).
    """
    try:
        response = ec2_client.describe_instances(
            Filters=[
                {'Name': f'tag:{TAG_KEY}', 'Values': [TAG_VALUE]},
                {'Name': 'instance-state-name', 'Values': [state]}
            ]
        )
        instance_ids = [
            instance['InstanceId']
            for reservation in response['Reservations']
            for instance in reservation['Instances']
        ]
        return instance_ids

    except Exception as e:
        logger.error(f'Failed to describe instances: {e}')
        sys.exit(1)


def stop_instances(ec2_client):
    """Stop all running dev-tagged instances."""
    instance_ids = get_instances(ec2_client, state='running')

    if not instance_ids:
        logger.info('No running dev instances found. Nothing to stop.')
        return

    try:
        ec2_client.stop_instances(InstanceIds=instance_ids)
        logger.info(f'Stopping {len(instance_ids)} instance(s): {instance_ids}')

    except Exception as e:
        logger.error(f'Failed to stop instances: {e}')
        sys.exit(1)


def start_instances(ec2_client):
    """Start all stopped dev-tagged instances."""
    instance_ids = get_instances(ec2_client, state='stopped')

    if not instance_ids:
        logger.info('No stopped dev instances found. Nothing to start.')
        return

    try:
        ec2_client.start_instances(InstanceIds=instance_ids)
        logger.info(f'Starting {len(instance_ids)} instance(s): {instance_ids}')

    except Exception as e:
        logger.error(f'Failed to start instances: {e}')
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description='Start or stop EC2 instances tagged environment=dev'
    )
    parser.add_argument(
        'action',
        choices=['start', 'stop'],
        help='Action to perform: start or stop'
    )
    args = parser.parse_args()

    ec2_client = boto3.client('ec2', region_name=REGION)

    logger.info(f'Action: {args.action.upper()} | Tag: {TAG_KEY}={TAG_VALUE} | Region: {REGION}')

    if args.action == 'stop':
        stop_instances(ec2_client)
    elif args.action == 'start':
        start_instances(ec2_client)

    logger.info('Done.')


if __name__ == '__main__':
    main()
