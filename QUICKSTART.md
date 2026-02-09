# Quick Start Guide

Get your Google Drive upload skill working in 3 steps!

## Step 1: Install Dependencies (1 minute)

```bash
pip3 install google-api-python-client google-auth-httplib2 google-auth-oauthlib
```

## Step 2: Get Google Cloud Credentials (5 minutes)

1. Go to: https://console.cloud.google.com/
2. Create a new project or select existing one
3. Enable Google Drive API:
   - Click "APIs & Services" > "Library"
   - Search "Google Drive API"
   - Click "Enable"
4. Create OAuth2 credentials:
   - Click "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "OAuth client ID"
   - Choose "Desktop app" as application type
   - Name it (e.g., "Claude Drive Upload")
   - Click "Create"
5. Download the JSON file
6. Save it as:
   ```bash
   ~/.claude/google-drive-credentials/credentials.json
   ```

## Step 3: Authenticate (1 minute)

Run the authentication script:

```bash
python3 ~/.claude/plugins/cache/local-plugins/google-drive-integration/1.0.0/skills/google-drive/upload-to-google/scripts/init_google_auth.py
```

This will:
- Open your browser
- Ask you to sign in to Google
- Request permission to access Google Drive
- Save the access token

## That's It! 🎉

Now you can use it naturally in Claude Code:

```
"Upload report.pdf to Google Drive"
"Generate a PPT and upload it to Drive"
"Upload these files to the Reports folder"
```

## Verification

Check everything is working:

```bash
# Check dependencies
python3 -c "import googleapiclient; print('✓ Dependencies OK')"

# Check authentication
python3 ~/.claude/plugins/cache/local-plugins/google-drive-integration/1.0.0/skills/google-drive/upload-to-google/scripts/check_auth.py

# Expected output: AUTHENTICATED
```

## Test Upload

```bash
# Create a test file
echo "Hello from Claude!" > /tmp/test.txt

# Upload it
python3 ~/.claude/plugins/cache/local-plugins/google-drive-integration/1.0.0/skills/google-drive/upload-to-google/scripts/upload_to_drive.py \
  --file "/tmp/test.txt" \
  --folder "Claude Test"

# You should see JSON output with a Google Drive link
```

## Need Help?

See the full [README.md](README.md) for:
- Detailed usage examples
- Troubleshooting guide
- Advanced features
- Security information
