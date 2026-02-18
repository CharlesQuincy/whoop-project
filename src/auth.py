"""OAuth2 authentication for Whoop API"""

import json
import os
import time
import webbrowser
import secrets
import hashlib
import base64
from threading import Thread
from pathlib import Path

import requests
from flask import Flask, request
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class AuthManager:
    """Manages OAuth2 authentication with Whoop API"""

    def __init__(self):
        self.client_id = os.getenv("WHOOP_CLIENT_ID")
        self.client_secret = os.getenv("WHOOP_CLIENT_SECRET")
        self.redirect_uri = os.getenv("WHOOP_REDIRECT_URI", "http://localhost:3000/callback")

        if not self.client_id or not self.client_secret:
            raise ValueError("WHOOP_CLIENT_ID and WHOOP_CLIENT_SECRET must be set in .env file")

        self.auth_url = "https://api.prod.whoop.com/oauth/oauth2/auth"
        self.token_url = "https://api.prod.whoop.com/oauth/oauth2/token"
        self.token_file = Path("cache/tokens.json")

        # Ensure cache directory exists
        self.token_file.parent.mkdir(parents=True, exist_ok=True)

        # OAuth state
        self.authorization_code = None
        self.flask_app = None
        self.server_thread = None

    def get_access_token(self):
        """Get a valid access token, refreshing or re-authenticating as needed"""
        # Check if we have a cached token
        if self.token_file.exists():
            try:
                with open(self.token_file, 'r') as f:
                    token_data = json.load(f)

                # Check if token is still valid (with 5-minute buffer)
                expires_at = token_data.get('expires_at', 0)
                if time.time() < expires_at - 300:
                    print("Using cached access token")
                    return token_data['access_token']

                # Token expired, try to refresh
                if 'refresh_token' in token_data:
                    print("Access token expired, refreshing...")
                    return self._refresh_token(token_data['refresh_token'])

            except (json.JSONDecodeError, KeyError) as e:
                print(f"Invalid token file: {e}")

        # No valid token, start OAuth flow
        print("No valid token found, starting OAuth flow...")
        return self._oauth_flow()

    def _refresh_token(self, refresh_token):
        """Refresh the access token using refresh token"""
        data = {
            'grant_type': 'refresh_token',
            'refresh_token': refresh_token,
            'client_id': self.client_id,
            'client_secret': self.client_secret
        }

        try:
            response = requests.post(self.token_url, data=data)
            response.raise_for_status()
            token_data = response.json()

            # Save new tokens
            self._save_tokens(token_data)
            print("Token refreshed successfully")
            return token_data['access_token']

        except requests.exceptions.RequestException as e:
            print(f"Token refresh failed: {e}")
            print("Starting new OAuth flow...")
            return self._oauth_flow()

    def _oauth_flow(self):
        """Complete OAuth2 authorization code flow with PKCE"""
        # Generate PKCE parameters
        code_verifier = self._generate_code_verifier()
        code_challenge = self._generate_code_challenge(code_verifier)
        state = secrets.token_urlsafe(32)

        # Build authorization URL
        auth_params = {
            'client_id': self.client_id,
            'redirect_uri': self.redirect_uri,
            'response_type': 'code',
            'scope': 'read:workout read:recovery read:cycles read:sleep read:profile read:body_measurement',
            'state': state,
            'code_challenge': code_challenge,
            'code_challenge_method': 'S256'
        }

        auth_url = f"{self.auth_url}?" + "&".join([f"{k}={v}" for k, v in auth_params.items()])

        # Start Flask callback server
        self._start_callback_server(state)

        # Open browser for authorization
        print("Opening browser for authorization...")
        print(f"If browser doesn't open, visit: {auth_url}")
        webbrowser.open(auth_url)

        # Wait for callback (with timeout)
        timeout = 120  # 2 minutes
        start_time = time.time()
        while self.authorization_code is None:
            if time.time() - start_time > timeout:
                raise TimeoutError("OAuth authorization timed out")
            time.sleep(0.5)

        # Stop the Flask server
        self._stop_callback_server()

        # Exchange authorization code for tokens
        return self._exchange_code_for_token(self.authorization_code, code_verifier)

    def _exchange_code_for_token(self, code, code_verifier):
        """Exchange authorization code for access token"""
        data = {
            'grant_type': 'authorization_code',
            'code': code,
            'redirect_uri': self.redirect_uri,
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'code_verifier': code_verifier
        }

        try:
            response = requests.post(self.token_url, data=data)
            response.raise_for_status()
            token_data = response.json()

            # Save tokens
            self._save_tokens(token_data)
            print("Authorization successful! Tokens saved.")
            return token_data['access_token']

        except requests.exceptions.RequestException as e:
            raise Exception(f"Token exchange failed: {e}")

    def _save_tokens(self, token_data):
        """Save tokens to file with expiry timestamp"""
        # Add expiry timestamp
        expires_in = token_data.get('expires_in', 3600)  # Default 1 hour
        token_data['expires_at'] = time.time() + expires_in

        # Save to file
        with open(self.token_file, 'w') as f:
            json.dump(token_data, f, indent=2)

        # Set restrictive permissions (owner read/write only)
        os.chmod(self.token_file, 0o600)

    def _start_callback_server(self, expected_state):
        """Start Flask server to handle OAuth callback"""
        app = Flask(__name__)
        app.logger.disabled = True  # Disable Flask logging

        @app.route('/callback')
        def callback():
            # Verify state parameter
            state = request.args.get('state')
            if state != expected_state:
                return "Invalid state parameter", 400

            # Get authorization code
            code = request.args.get('code')
            error = request.args.get('error')

            if error:
                return f"Authorization failed: {error}", 400

            if code:
                self.authorization_code = code
                return """
                <html>
                <head><title>Authorization Successful</title></head>
                <body>
                <h1>Authorization Successful!</h1>
                <p>You can close this window and return to the terminal.</p>
                <script>window.close();</script>
                </body>
                </html>
                """

            return "No authorization code received", 400

        self.flask_app = app

        # Run Flask in a separate thread
        def run_server():
            # Suppress werkzeug logs
            import logging
            log = logging.getLogger('werkzeug')
            log.disabled = True
            app.run(host='127.0.0.1', port=3000, debug=False, use_reloader=False)

        self.server_thread = Thread(target=run_server, daemon=True)
        self.server_thread.start()
        time.sleep(1)  # Give server time to start

    def _stop_callback_server(self):
        """Stop the Flask callback server"""
        # The server will stop when the authorization_code is received
        # and the daemon thread will exit when the main program exits
        pass

    @staticmethod
    def _generate_code_verifier():
        """Generate PKCE code verifier"""
        return base64.urlsafe_b64encode(secrets.token_bytes(32)).decode('utf-8').rstrip('=')

    @staticmethod
    def _generate_code_challenge(verifier):
        """Generate PKCE code challenge from verifier"""
        digest = hashlib.sha256(verifier.encode('utf-8')).digest()
        return base64.urlsafe_b64encode(digest).decode('utf-8').rstrip('=')
