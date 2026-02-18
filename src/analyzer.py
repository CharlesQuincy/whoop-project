"""Data analysis functions for Whoop cycle data"""

from datetime import datetime, timedelta
from collections import defaultdict


def calculate_strain_trends(cycles):
    """
    Calculate strain trends over time

    Args:
        cycles: List of cycle dictionaries

    Returns:
        Dictionary with weekly and daily trends data
    """
    if not cycles:
        return {'dates': [], 'strains': [], 'weekly_dates': [], 'weekly_avg_strains': []}

    # Sort cycles by date
    sorted_cycles = sorted(cycles, key=lambda c: c.get('start', ''))

    # Daily data
    dates = []
    strains = []

    # Weekly aggregation
    weekly_data = defaultdict(lambda: {'total_strain': 0, 'count': 0})

    for cycle in sorted_cycles:
        try:
            # Parse start time
            start_time = datetime.fromisoformat(cycle['start'].replace('Z', '+00:00'))
            date_str = start_time.strftime('%Y-%m-%d')
            dates.append(date_str)

            # Get strain score
            score = cycle.get('score', {})
            if isinstance(score, dict):
                strain = score.get('strain', 0)
                strains.append(strain if strain else 0)

                # Weekly aggregation
                week_start = start_time - timedelta(days=start_time.weekday())
                week_key = week_start.strftime('%Y-%m-%d')
                weekly_data[week_key]['total_strain'] += strain if strain else 0
                weekly_data[week_key]['count'] += 1
            else:
                strains.append(0)

        except (KeyError, ValueError, TypeError) as e:
            print(f"Warning: Skipping cycle due to parsing error: {e}")
            continue

    # Sort weekly data
    sorted_weeks = sorted(weekly_data.items(), key=lambda x: x[0])
    weekly_dates = []
    weekly_avg_strains = []

    for week_key, data in sorted_weeks:
        weekly_dates.append(week_key)
        avg_strain = data['total_strain'] / data['count'] if data['count'] > 0 else 0
        weekly_avg_strains.append(avg_strain)

    return {
        'dates': dates,
        'strains': strains,
        'weekly_dates': weekly_dates,
        'weekly_avg_strains': weekly_avg_strains
    }


def calculate_heart_rate_patterns(cycles):
    """
    Calculate heart rate patterns over time

    Args:
        cycles: List of cycle dictionaries

    Returns:
        Dictionary with heart rate pattern data
    """
    if not cycles:
        return {'dates': [], 'avg_hr': [], 'max_hr': []}

    # Sort cycles by date
    sorted_cycles = sorted(cycles, key=lambda c: c.get('start', ''))

    dates = []
    avg_hr = []
    max_hr = []

    for cycle in sorted_cycles:
        try:
            # Parse date
            start_time = datetime.fromisoformat(cycle['start'].replace('Z', '+00:00'))
            dates.append(start_time.strftime('%Y-%m-%d'))

            # Get heart rate data
            score = cycle.get('score', {})
            if isinstance(score, dict):
                average_heart_rate = score.get('average_heart_rate', 0)
                max_heart_rate = score.get('max_heart_rate', 0)
                avg_hr.append(average_heart_rate if average_heart_rate else 0)
                max_hr.append(max_heart_rate if max_heart_rate else 0)
            else:
                avg_hr.append(0)
                max_hr.append(0)

        except (KeyError, ValueError, TypeError) as e:
            print(f"Warning: Skipping cycle in HR analysis: {e}")
            continue

    return {
        'dates': dates,
        'avg_hr': avg_hr,
        'max_hr': max_hr
    }


def calculate_energy_expenditure(cycles):
    """
    Calculate energy expenditure (kilojoules) over time

    Args:
        cycles: List of cycle dictionaries

    Returns:
        Dictionary with energy expenditure data
    """
    if not cycles:
        return {'dates': [], 'kilojoules': [], 'weekly_dates': [], 'weekly_avg_kj': []}

    # Sort cycles by date
    sorted_cycles = sorted(cycles, key=lambda c: c.get('start', ''))

    # Daily data
    dates = []
    kilojoules = []

    # Weekly aggregation
    weekly_data = defaultdict(lambda: {'total_kj': 0, 'count': 0})

    for cycle in sorted_cycles:
        try:
            # Parse start time
            start_time = datetime.fromisoformat(cycle['start'].replace('Z', '+00:00'))
            date_str = start_time.strftime('%Y-%m-%d')
            dates.append(date_str)

            # Get kilojoules
            score = cycle.get('score', {})
            if isinstance(score, dict):
                kj = score.get('kilojoule', 0)
                kilojoules.append(kj if kj else 0)

                # Weekly aggregation
                week_start = start_time - timedelta(days=start_time.weekday())
                week_key = week_start.strftime('%Y-%m-%d')
                weekly_data[week_key]['total_kj'] += kj if kj else 0
                weekly_data[week_key]['count'] += 1
            else:
                kilojoules.append(0)

        except (KeyError, ValueError, TypeError) as e:
            print(f"Warning: Skipping cycle in energy analysis: {e}")
            continue

    # Sort weekly data
    sorted_weeks = sorted(weekly_data.items(), key=lambda x: x[0])
    weekly_dates = []
    weekly_avg_kj = []

    for week_key, data in sorted_weeks:
        weekly_dates.append(week_key)
        avg_kj = data['total_kj'] / data['count'] if data['count'] > 0 else 0
        weekly_avg_kj.append(avg_kj)

    return {
        'dates': dates,
        'kilojoules': kilojoules,
        'weekly_dates': weekly_dates,
        'weekly_avg_kj': weekly_avg_kj
    }


def get_summary_stats(cycles):
    """
    Calculate summary statistics

    Args:
        cycles: List of cycle dictionaries

    Returns:
        Dictionary with summary statistics
    """
    if not cycles:
        return {
            'total_cycles': 0,
            'total_kilojoules': 0,
            'avg_strain': 0,
            'avg_hr': 0,
            'date_range': 'N/A'
        }

    total_cycles = len(cycles)
    total_kilojoules = 0
    total_strain = 0
    total_hr = 0
    hr_count = 0
    dates = []

    for cycle in cycles:
        try:
            # Parse date
            start_time = datetime.fromisoformat(cycle['start'].replace('Z', '+00:00'))
            dates.append(start_time)

            # Get metrics
            score = cycle.get('score', {})
            if isinstance(score, dict):
                kj = score.get('kilojoule', 0)
                total_kilojoules += kj if kj else 0

                strain = score.get('strain', 0)
                total_strain += strain if strain else 0

                avg_hr = score.get('average_heart_rate', 0)
                if avg_hr:
                    total_hr += avg_hr
                    hr_count += 1

        except (KeyError, ValueError, TypeError):
            continue

    # Calculate averages
    avg_strain = total_strain / total_cycles if total_cycles > 0 else 0
    avg_hr = total_hr / hr_count if hr_count > 0 else 0

    # Get date range
    if dates:
        min_date = min(dates).strftime('%Y-%m-%d')
        max_date = max(dates).strftime('%Y-%m-%d')
        date_range = f"{min_date} to {max_date}"
    else:
        date_range = 'N/A'

    return {
        'total_cycles': total_cycles,
        'total_kilojoules': round(total_kilojoules, 0),
        'avg_strain': round(avg_strain, 2),
        'avg_hr': round(avg_hr, 0),
        'date_range': date_range
    }
