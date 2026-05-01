import boto3
import logging
import sys
from datetime import datetime, timedelta

# ── Logging setup ─────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

# ── Config ────────────────────────────────────────────────────────────────────
REGION  = 'us-east-1'   # Cost Explorer API is only available in us-east-1
DAYS    = 7


def get_cost_data(ce_client, start_date, end_date):
    """
    Queries AWS Cost Explorer for spend by service
    between start_date and end_date.
    """
    try:
        response = ce_client.get_cost_and_usage(
            TimePeriod={
                'Start': start_date,
                'End':   end_date
            },
            Granularity='MONTHLY',
            Metrics=['UnblendedCost'],
            GroupBy=[
                {'Type': 'DIMENSION', 'Key': 'SERVICE'}
            ]
        )
        return response['ResultsByTime']

    except ce_client.exceptions.DataUnavailableException:
        logger.error('Cost Explorer data not available yet. Enable it in AWS Billing console and wait 24 hours.')
        sys.exit(1)
    except Exception as e:
        logger.error(f'Failed to fetch cost data: {e}')
        sys.exit(1)


def parse_costs(results):
    """
    Parses Cost Explorer response into a sorted list
    of (service, cost) tuples, filtering out zero-cost services.
    """
    costs = {}

    for period in results:
        for group in period['Groups']:
            service = group['Keys'][0]
            cost    = float(group['Metrics']['UnblendedCost']['Amount'])
            costs[service] = costs.get(service, 0) + cost

    # filter zero cost, sort by cost descending
    sorted_costs = sorted(
        [(service, cost) for service, cost in costs.items() if cost > 0],
        key=lambda x: x[1],
        reverse=True
    )

    return sorted_costs


def print_report(costs, start_date, end_date):
    """
    Prints a formatted cost report to the terminal.
    """
    total = sum(cost for _, cost in costs)

    print()
    print('=' * 60)
    print(f'  AWS Cost Report')
    print(f'  Period : {start_date} to {end_date}')
    print(f'  Total  : ${total:.4f} USD')
    print('=' * 60)

    if not costs:
        print('  No charges found for this period.')
    else:
        print(f'  {"Service":<45} {"Cost (USD)":>10}')
        print(f'  {"-" * 45} {"-" * 10}')
        for service, cost in costs:
            print(f'  {service:<45} ${cost:>9.4f}')

    print('=' * 60)
    print()


def main():
    end_date   = datetime.today().strftime('%Y-%m-%d')
    start_date = (datetime.today() - timedelta(days=DAYS)).strftime('%Y-%m-%d')

    logger.info(f'Fetching AWS cost data | Period: {start_date} to {end_date}')

    ce_client = boto3.client('ce', region_name=REGION)

    results = get_cost_data(ce_client, start_date, end_date)
    costs   = parse_costs(results)

    print_report(costs, start_date, end_date)
    logger.info('Cost report complete.')


if __name__ == '__main__':
    main()
