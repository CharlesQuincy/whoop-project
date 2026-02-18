"""Main entry point for Whoop Daily Strain Analysis Tool"""

import argparse
import sys
from datetime import datetime

from .auth import AuthManager
from .api import WhoopClient
from .analyzer import (
    calculate_strain_trends,
    calculate_heart_rate_patterns,
    calculate_energy_expenditure,
    get_summary_stats
)
from .visualizer import generate_and_open_report


def parse_arguments():
    """Parse command-line arguments"""
    parser = argparse.ArgumentParser(
        description='Analyze and visualize Whoop daily strain and activity data'
    )

    parser.add_argument(
        '--force-refresh',
        action='store_true',
        help='Force refresh data from API (ignore cache)'
    )

    parser.add_argument(
        '--start-date',
        type=str,
        help='Start date for filtering cycles (YYYY-MM-DD)'
    )

    parser.add_argument(
        '--end-date',
        type=str,
        help='End date for filtering cycles (YYYY-MM-DD)'
    )

    return parser.parse_args()


def validate_date(date_str):
    """Validate date string format"""
    try:
        datetime.strptime(date_str, '%Y-%m-%d')
        return True
    except ValueError:
        return False


def main():
    """Main execution flow"""
    print("=" * 60)
    print("Whoop Daily Strain Analysis Tool")
    print("=" * 60)
    print()

    # Parse arguments
    args = parse_arguments()

    # Validate dates if provided
    if args.start_date and not validate_date(args.start_date):
        print(f"Error: Invalid start date format. Use YYYY-MM-DD")
        sys.exit(1)

    if args.end_date and not validate_date(args.end_date):
        print(f"Error: Invalid end date format. Use YYYY-MM-DD")
        sys.exit(1)

    try:
        # Step 1: Authentication
        print("Step 1: Authenticating with Whoop...")
        print("-" * 60)
        auth_manager = AuthManager()
        access_token = auth_manager.get_access_token()
        print()

        # Step 2: Fetch cycle data
        print("Step 2: Fetching daily cycle data...")
        print("-" * 60)
        client = WhoopClient(access_token)
        cycles = client.get_cycles(
            force_refresh=args.force_refresh,
            start_date=args.start_date,
            end_date=args.end_date
        )
        print()

        if not cycles:
            print("No cycle data found. Please check your Whoop account.")
            sys.exit(0)

        # Step 3: Analyze data
        print("Step 3: Analyzing strain and activity patterns...")
        print("-" * 60)
        strain_data = calculate_strain_trends(cycles)
        hr_data = calculate_heart_rate_patterns(cycles)
        energy_data = calculate_energy_expenditure(cycles)
        summary_stats = get_summary_stats(cycles)

        print(f"✓ Analyzed {len(cycles)} daily cycles")
        print(f"✓ Strain trends: {len(strain_data['dates'])} days")
        print(f"✓ Heart rate patterns: {len(hr_data['dates'])} days")
        print(f"✓ Energy expenditure: {len(energy_data['dates'])} days")
        print()

        # Step 4: Generate visualization
        print("Step 4: Generating HTML report...")
        print("-" * 60)
        report_path = generate_and_open_report(
            strain_data,
            hr_data,
            energy_data,
            summary_stats
        )
        print()

        # Success!
        print("=" * 60)
        print("✓ Success!")
        print("=" * 60)
        print(f"\nReport saved to: {report_path}")
        print("\nSummary:")
        print(f"  • Total days analyzed: {summary_stats['total_cycles']}")
        print(f"  • Average strain: {summary_stats['avg_strain']}")
        print(f"  • Average heart rate: {summary_stats['avg_hr']} bpm")
        print(f"  • Total energy: {summary_stats['total_kilojoules']:,.0f} kJ")
        print(f"  • Date range: {summary_stats['date_range']}")
        print()

    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        sys.exit(0)

    except Exception as e:
        print("\n" + "=" * 60)
        print("ERROR")
        print("=" * 60)
        print(f"\n{str(e)}\n")

        # Provide helpful error messages
        if "WHOOP_CLIENT_ID" in str(e) or "WHOOP_CLIENT_SECRET" in str(e):
            print("Make sure you have created a .env file with your Whoop API credentials.")
            print("See README.md for setup instructions.")
        elif "Authentication failed" in str(e):
            print("Your access token may be invalid. Try deleting cache/tokens.json")
            print("and running the tool again to re-authenticate.")
        elif "Connection" in str(e) or "Network" in str(e):
            print("Network error. Please check your internet connection.")

        sys.exit(1)


if __name__ == '__main__':
    main()
