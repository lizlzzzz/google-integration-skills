#!/usr/bin/env python3
"""
Upload files to Google Drive with OAuth2 authentication.
Supports single/batch uploads, folder creation, and sharing permissions.
"""

import os
import sys
import json
import pickle
import argparse
from pathlib import Path
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow

# Credentials directory
CREDS_DIR = Path.home() / ".claude" / "google-drive-credentials"
CREDENTIALS_FILE = CREDS_DIR / "credentials.json"
TOKEN_FILE = CREDS_DIR / "token.pickle"

# Scopes - only access files created by this app
SCOPES = ['https://www.googleapis.com/auth/drive.file']

class GoogleDriveUploader:
    """Handle Google Drive uploads with OAuth2 authentication."""

    def __init__(self):
        """Initialize the uploader with authentication."""
        self.service = None
        self.authenticate()

    def authenticate(self):
        """Authenticate with Google Drive API."""
        creds = None

        # Load existing token
        if TOKEN_FILE.exists():
            with open(TOKEN_FILE, 'rb') as token_file:
                creds = pickle.load(token_file)

        # Refresh or get new credentials
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not CREDENTIALS_FILE.exists():
                    raise FileNotFoundError(
                        f"credentials.json not found at {CREDENTIALS_FILE}. "
                        "Please run init_google_auth.py first."
                    )
                flow = InstalledAppFlow.from_client_secrets_file(
                    str(CREDENTIALS_FILE), SCOPES)
                # Try port 8080 first, fallback to random
                try:
                    creds = flow.run_local_server(port=8080)
                except OSError:
                    creds = flow.run_local_server(port=0)

            # Save credentials
            with open(TOKEN_FILE, 'wb') as token_file:
                pickle.dump(creds, token_file)

        # Build service
        self.service = build('drive', 'v3', credentials=creds)

    def find_folder(self, folder_path):
        """
        Find or create a folder by path (supports nested paths).

        Args:
            folder_path: Folder path like "Reports/2026/Q1"

        Returns:
            Folder ID
        """
        if not folder_path:
            return None

        # Split path into parts
        parts = folder_path.strip('/').split('/')
        parent_id = None

        # Navigate/create each folder level
        for folder_name in parts:
            # Search for folder
            query = f"name='{folder_name}' and mimeType='application/vnd.google-apps.folder'"
            if parent_id:
                query += f" and '{parent_id}' in parents"
            else:
                query += " and 'root' in parents"
            query += " and trashed=false"

            results = self.service.files().list(
                q=query,
                spaces='drive',
                fields='files(id, name)'
            ).execute()

            folders = results.get('files', [])

            if folders:
                # Folder exists, use it
                parent_id = folders[0]['id']
            else:
                # Create folder
                folder_metadata = {
                    'name': folder_name,
                    'mimeType': 'application/vnd.google-apps.folder'
                }
                if parent_id:
                    folder_metadata['parents'] = [parent_id]

                folder = self.service.files().create(
                    body=folder_metadata,
                    fields='id'
                ).execute()

                parent_id = folder['id']

        return parent_id

    def upload_file(self, file_path, folder_id=None, custom_name=None, share_mode='private'):
        """
        Upload a single file to Google Drive.

        Args:
            file_path: Local file path
            folder_id: Parent folder ID (None for root)
            custom_name: Custom name for uploaded file
            share_mode: Sharing permission (private/anyone_with_link/public)

        Returns:
            Dictionary with file info
        """
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        # Prepare file metadata
        file_name = custom_name if custom_name else file_path.name
        file_metadata = {'name': file_name}

        if folder_id:
            file_metadata['parents'] = [folder_id]

        # Detect MIME type
        mime_type = self.get_mime_type(file_path)

        # Upload file
        media = MediaFileUpload(str(file_path), mimetype=mime_type, resumable=True)

        file = self.service.files().create(
            body=file_metadata,
            media_body=media,
            fields='id, name, size, webViewLink, mimeType'
        ).execute()

        # Set sharing permissions
        if share_mode != 'private':
            self.set_permissions(file['id'], share_mode)

        # Format size
        size_bytes = int(file.get('size', 0))
        size_str = self.format_size(size_bytes)

        return {
            'id': file['id'],
            'name': file['name'],
            'size': size_str,
            'webViewLink': file['webViewLink']
        }

    def set_permissions(self, file_id, share_mode):
        """
        Set file sharing permissions.

        Args:
            file_id: Google Drive file ID
            share_mode: anyone_with_link or public
        """
        permission = {
            'type': 'anyone',
            'role': 'reader'
        }

        self.service.permissions().create(
            fileId=file_id,
            body=permission
        ).execute()

    def get_mime_type(self, file_path):
        """Detect MIME type based on file extension."""
        import mimetypes
        mime_type, _ = mimetypes.guess_type(str(file_path))
        return mime_type or 'application/octet-stream'

    def format_size(self, size_bytes):
        """Format file size in human-readable format."""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} PB"

    def upload_multiple(self, file_paths, folder_path=None, share_mode='private'):
        """
        Upload multiple files to Google Drive.

        Args:
            file_paths: List of file paths
            folder_path: Target folder path
            share_mode: Sharing permission

        Returns:
            Dictionary with results
        """
        # Find or create folder
        folder_id = self.find_folder(folder_path) if folder_path else None

        results = {
            'success': True,
            'files': [],
            'folder': folder_path,
            'errors': []
        }

        # Upload each file
        for file_path in file_paths:
            try:
                file_info = self.upload_file(file_path, folder_id, share_mode=share_mode)
                results['files'].append(file_info)
            except Exception as e:
                results['errors'].append({
                    'file': str(file_path),
                    'error': str(e)
                })

        # Mark as failed if any errors
        if results['errors']:
            results['success'] = len(results['files']) > 0

        return results

def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Upload files to Google Drive',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Upload single file
  %(prog)s --file report.pdf

  # Upload to specific folder
  %(prog)s --file presentation.pptx --folder "Presentations/2026"

  # Upload with sharing
  %(prog)s --file document.pdf --share anyone_with_link

  # Batch upload
  %(prog)s --file file1.pdf --file file2.pdf --file file3.pdf --folder "Reports"

  # Custom name
  %(prog)s --file local.txt --name "Remote Name.txt"
        """
    )

    parser.add_argument(
        '--file',
        action='append',
        required=True,
        help='File path to upload (can be specified multiple times)'
    )

    parser.add_argument(
        '--folder',
        help='Target folder path in Google Drive (e.g., "Reports/2026/Q1")'
    )

    parser.add_argument(
        '--name',
        help='Custom name for uploaded file (only for single file)'
    )

    parser.add_argument(
        '--share',
        choices=['private', 'anyone_with_link', 'public'],
        default='private',
        help='Sharing permission (default: private)'
    )

    args = parser.parse_args()

    # Validate arguments
    if args.name and len(args.file) > 1:
        print(json.dumps({
            'success': False,
            'error': '--name can only be used with a single file'
        }))
        sys.exit(1)

    try:
        # Initialize uploader
        uploader = GoogleDriveUploader()

        if len(args.file) == 1 and args.name:
            # Single file with custom name
            folder_id = uploader.find_folder(args.folder) if args.folder else None
            file_info = uploader.upload_file(
                args.file[0],
                folder_id,
                custom_name=args.name,
                share_mode=args.share
            )
            result = {
                'success': True,
                'files': [file_info],
                'folder': args.folder
            }
        else:
            # Multiple files or single file without custom name
            result = uploader.upload_multiple(
                args.file,
                args.folder,
                args.share
            )

        # Output JSON result
        print(json.dumps(result, indent=2, ensure_ascii=False))

        # Exit with appropriate code
        sys.exit(0 if result['success'] else 1)

    except FileNotFoundError as e:
        print(json.dumps({
            'success': False,
            'error': f'File or credentials not found: {e}'
        }))
        sys.exit(1)

    except Exception as e:
        print(json.dumps({
            'success': False,
            'error': f'Upload failed: {e}'
        }))
        sys.exit(1)

if __name__ == "__main__":
    main()
