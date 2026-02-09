#!/usr/bin/env python3
"""
Check Google Drive authentication status.
Returns status code for use in automated workflows.
"""

import os
import sys
import pickle
from pathlib import Path

# Credentials directory
CREDS_DIR = Path.home() / ".claude" / "google-drive-credentials"
CREDENTIALS_FILE = CREDS_DIR / "credentials.json"
TOKEN_FILE = CREDS_DIR / "token.pickle"

def check_auth_status():
    """Check authentication status and return appropriate code."""

    # Check if credentials.json exists
    if not CREDENTIALS_FILE.exists():
        print("NOT_CONFIGURED", file=sys.stderr)
        print("ERROR: credentials.json not found.", file=sys.stderr)
        print(f"Please download OAuth2 credentials from Google Cloud Console", file=sys.stderr)
        print(f"and save as: {CREDENTIALS_FILE}", file=sys.stderr)
        return 1

    # Check if token exists
    if not TOKEN_FILE.exists():
        print("NOT_AUTHENTICATED", file=sys.stderr)
        print("ERROR: No authentication token found.", file=sys.stderr)
        print("Please run init_google_auth.py to authenticate.", file=sys.stderr)
        return 2

    # Try to load token
    try:
        with open(TOKEN_FILE, 'rb') as token_file:
            creds = pickle.load(token_file)

        # Check if token is valid
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                print("TOKEN_EXPIRED_BUT_REFRESHABLE", file=sys.stderr)
                print("Token expired but can be refreshed automatically.", file=sys.stderr)
                return 0  # Still usable, will refresh on next upload
            else:
                print("NOT_AUTHENTICATED", file=sys.stderr)
                print("ERROR: Token invalid or cannot be refreshed.", file=sys.stderr)
                print("Please run init_google_auth.py to re-authenticate.", file=sys.stderr)
                return 2

        # Token is valid
        print("AUTHENTICATED")
        return 0

    except Exception as e:
        print("NOT_AUTHENTICATED", file=sys.stderr)
        print(f"ERROR: Failed to load token: {e}", file=sys.stderr)
        print("Please run init_google_auth.py to re-authenticate.", file=sys.stderr)
        return 3

if __name__ == "__main__":
    sys.exit(check_auth_status())
