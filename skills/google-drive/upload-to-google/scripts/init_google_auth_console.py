#!/usr/bin/env python3
"""
Initialize Google Drive OAuth2 authentication using console flow.
This method doesn't require a local web server.
"""

import os
import sys
import pickle
from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

# Credentials directory
CREDS_DIR = Path.home() / ".claude" / "google-drive-credentials"
CREDENTIALS_FILE = CREDS_DIR / "credentials.json"
TOKEN_FILE = CREDS_DIR / "token.pickle"

# Scopes - only request access to files created by this app
SCOPES = ['https://www.googleapis.com/auth/drive.file']

def initialize_auth():
    """Initialize OAuth2 authentication using console flow."""

    # Ensure credentials directory exists
    CREDS_DIR.mkdir(parents=True, exist_ok=True)

    # Check if credentials.json exists
    if not CREDENTIALS_FILE.exists():
        print(f"错误: 找不到 credentials.json")
        print(f"请将OAuth2凭证保存到: {CREDENTIALS_FILE}")
        return False

    print("\n正在启动OAuth2认证流程（控制台模式）...\n")

    creds = None

    # Check if token already exists
    if TOKEN_FILE.exists():
        print("检测到已存在的token，正在验证...")
        try:
            with open(TOKEN_FILE, 'rb') as token_file:
                creds = pickle.load(token_file)
        except Exception as e:
            print(f"警告: 无法加载已有token: {e}")
            creds = None

    # If credentials are invalid or don't exist, get new ones
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("Token已过期，正在刷新...")
            try:
                creds.refresh(Request())
                print("✅ Token刷新成功！")
            except Exception as e:
                print(f"刷新失败: {e}")
                print("将重新进行完整认证流程...")
                creds = None

        if not creds:
            print("\n" + "="*70)
            print("请按以下步骤完成授权:")
            print("="*70)
            print("\n1. 即将显示一个授权URL")
            print("2. 复制这个URL并在浏览器中打开")
            print("3. 登录你的Google账户并授权")
            print("4. 授权后，浏览器会显示授权码")
            print("5. 复制授权码并粘贴到下方\n")
            print("="*70 + "\n")

            try:
                flow = InstalledAppFlow.from_client_secrets_file(
                    str(CREDENTIALS_FILE), SCOPES)

                # Use console-based authentication
                auth_url, _ = flow.authorization_url(prompt='consent')

                print(f"请访问此URL进行授权:\n\n{auth_url}\n")

                code = input("请输入授权码: ").strip()

                flow.fetch_token(code=code)
                creds = flow.credentials

                print("\n✅ 授权成功！")
            except Exception as e:
                print(f"\n❌ 认证失败: {e}")
                return False

        # Save the credentials for future use
        try:
            with open(TOKEN_FILE, 'wb') as token_file:
                pickle.dump(creds, token_file)
            print(f"✅ Token已保存到: {TOKEN_FILE}")
        except Exception as e:
            print(f"❌ 保存token失败: {e}")
            return False
    else:
        print("✅ 已有有效的认证token！")

    print("\n" + "="*70)
    print("认证设置完成！")
    print("="*70)
    print("\n您现在可以使用 upload_to_drive.py 上传文件到Google Drive了。")
    print(f"\n授权信息存储在: {CREDS_DIR}")
    print("注意: 请勿分享该目录下的文件，其中包含您的访问凭证。\n")

    return True

if __name__ == "__main__":
    try:
        success = initialize_auth()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n用户取消操作。")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
