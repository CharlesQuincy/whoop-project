# Whoop Strength Training Visualization Tool

A Python tool to analyze and visualize your Whoop strength training data with interactive charts.

## Features

- **OAuth2 Authentication**: Secure authentication with Whoop API using OAuth2 with PKCE
- **Smart Caching**: Local data caching to minimize API calls
- **Interactive Charts**:
  - Duration trends over time
  - Strain and intensity patterns
  - Heart rate zone distribution
  - Summary statistics
- **HTML Reports**: Self-contained, interactive reports that open in your browser

## Setup

1. **Clone or download this project**

2. **Create a virtual environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Get Whoop API credentials**:
   - Go to https://developer.whoop.com/
   - Create a new application
   - Set the redirect URI to: `http://localhost:3000/callback`
   - Copy your Client ID and Client Secret

5. **Configure environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env and add your credentials
   ```

## Usage

### Basic usage (uses cached data if available):
```bash
python -m src.main
```

### Force refresh data from API:
```bash
python -m src.main --force-refresh
```

### Filter by date range:
```bash
python -m src.main --start-date 2025-01-01 --end-date 2025-12-31
```

## First Run

On your first run, the tool will:
1. Open your browser for Whoop authorization
2. Fetch all your workout data (may take a minute)
3. Cache the data locally
4. Generate an HTML report
5. Open the report in your browser

Subsequent runs will use the cached data unless you use `--force-refresh` or the cache is older than 1 hour.

## Output

Reports are saved in the `output/` directory with names like:
- `strength_report_2026-02-16.html`

These are self-contained HTML files that you can:
- Open in any web browser
- Share with others
- Archive for historical tracking

## Data Storage

- **cache/tokens.json**: OAuth tokens (auto-refreshed)
- **cache/workouts.json**: Cached workout data
- **output/**: Generated HTML reports

## Troubleshooting

**"Authentication failed"**
- Check your .env file has correct credentials
- Verify redirect URI matches in Whoop developer portal

**"No strength training workouts found"**
- Verify you have strength training activities in Whoop
- Try using `--force-refresh` to reload data

**Browser doesn't open for OAuth**
- Manually visit the URL printed in the console
- Check if port 3000 is already in use

## Security

- Never commit your `.env` file
- Token files are created with restricted permissions
- OAuth uses PKCE for enhanced security

## License

MIT
