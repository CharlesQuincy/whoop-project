"""Whoop API client with caching"""

import json
import time
from datetime import datetime, timezone
from pathlib import Path

import requests


class WhoopClient:
    """Client for Whoop API with smart caching"""

    def __init__(self, access_token):
        self.access_token = access_token
        self.base_url = "https://api.prod.whoop.com"
        self.cache_file = Path("cache/cycles.json")
        self.cache_ttl = 3600  # 1 hour in seconds

        # Ensure cache directory exists
        self.cache_file.parent.mkdir(parents=True, exist_ok=True)

    def get_cycles(self, force_refresh=False, start_date=None, end_date=None):
        """
        Get daily cycles with smart caching

        Args:
            force_refresh: Force re-fetch from API
            start_date: Filter cycles after this date (YYYY-MM-DD)
            end_date: Filter cycles before this date (YYYY-MM-DD)

        Returns:
            List of cycle dictionaries
        """
        # Check cache if not forcing refresh
        if not force_refresh and self._is_cache_valid():
            print("Using cached data (updated {} ago)".format(
                self._format_time_ago(self._get_cache_age())
            ))
            return self._load_cache()

        # Fetch from API
        print("Fetching cycle data from Whoop API...")
        cycles = self._fetch_all_cycles(start_date, end_date)

        # Save to cache
        self._save_cache(cycles)
        print(f"Cached {len(cycles)} cycles")

        return cycles

    def _fetch_all_cycles(self, start_date=None, end_date=None):
        """Fetch all cycles using pagination"""
        all_cycles = []
        next_token = None
        page_count = 0

        headers = {
            'Authorization': f'Bearer {self.access_token}'
        }

        while True:
            # Build URL with pagination
            url = f"{self.base_url}/developer/v1/cycle"
            params = {'limit': 25}

            if next_token:
                params['nextToken'] = next_token

            if start_date:
                params['start'] = f"{start_date}T00:00:00.000Z"

            if end_date:
                params['end'] = f"{end_date}T23:59:59.999Z"

            # Make request
            try:
                response = requests.get(url, headers=headers, params=params)
                response.raise_for_status()
                data = response.json()

                # Add cycles from this page
                cycles = data.get('records', [])
                all_cycles.extend(cycles)
                page_count += 1

                # Check for next page
                next_token = data.get('next_token')
                if not next_token:
                    break

                print(f"Fetched page {page_count} ({len(all_cycles)} cycles so far)...")

            except requests.exceptions.RequestException as e:
                print(f"Error fetching cycles: {e}")
                try:
                    print(f"Response status: {response.status_code}")
                    print(f"Response body: {response.text}")
                except:
                    pass
                if hasattr(response, 'status_code') and response.status_code == 401:
                    raise Exception("Authentication failed. Token may be invalid.")
                raise

        print(f"Fetched {len(all_cycles)} cycles ({page_count} pages)")
        return all_cycles

    def _is_cache_valid(self):
        """Check if cache exists and is still valid"""
        if not self.cache_file.exists():
            return False

        try:
            with open(self.cache_file, 'r') as f:
                cache_data = json.load(f)

            last_updated = cache_data.get('last_updated', 0)
            age = time.time() - last_updated

            return age < self.cache_ttl

        except (json.JSONDecodeError, KeyError):
            return False

    def _get_cache_age(self):
        """Get cache age in seconds"""
        if not self.cache_file.exists():
            return None

        try:
            with open(self.cache_file, 'r') as f:
                cache_data = json.load(f)
            return time.time() - cache_data.get('last_updated', 0)
        except:
            return None

    def _load_cache(self):
        """Load cycles from cache"""
        with open(self.cache_file, 'r') as f:
            cache_data = json.load(f)
        return cache_data.get('cycles', [])

    def _save_cache(self, cycles):
        """Save cycles to cache with timestamp"""
        cache_data = {
            'last_updated': time.time(),
            'cycles': cycles
        }

        with open(self.cache_file, 'w') as f:
            json.dump(cache_data, f, indent=2)

    @staticmethod
    def _format_time_ago(seconds):
        """Format seconds as human-readable time ago"""
        if seconds is None:
            return "unknown"

        if seconds < 60:
            return f"{int(seconds)} seconds"
        elif seconds < 3600:
            return f"{int(seconds / 60)} minutes"
        elif seconds < 86400:
            return f"{int(seconds / 3600)} hours"
        else:
            return f"{int(seconds / 86400)} days"
